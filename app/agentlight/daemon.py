"""Background service that owns the USB light.

Hooks from any number of agents POST events to http://127.0.0.1:47811.
The daemon aggregates them and keeps the hardware in sync.

API (JSON, localhost only):
    GET  /status                         -> {"light", "status", "override", "device", "sessions"}
    POST /event    {"agent","status","session"?,"detail"?}
    POST /override {"light": "red"|"yellow"|"blink"|"green"|"off"|null}
    POST /clear
"""
from __future__ import annotations

import json
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agentlight.config import Config
from agentlight.states import AgentEvent, Light, StateTracker, parse_status

log = logging.getLogger(__name__)
MAX_BODY = 64 * 1024


class LightService:
    def __init__(self, cfg: Config, device):
        self.cfg = cfg
        self.device = device
        self.tracker = StateTracker(cfg.timeouts)
        self.override: Light | None = None
        self._sent: Light | None = None
        self._last_send = 0.0
        self._wake = threading.Event()
        self._stop = threading.Event()

    def current_light(self) -> Light:
        return self.override or self.tracker.light()

    def handle_event(self, event: AgentEvent) -> None:
        self.tracker.update(event)
        log.info("%s/%s -> %s", event.agent, event.session, event.status.value)
        self._wake.set()

    def set_override(self, light: Light | None) -> None:
        self.override = light
        self._wake.set()

    def clear(self) -> None:
        self.tracker.clear()
        self.override = None
        self._wake.set()

    def status(self) -> dict:
        return {
            "light": self.current_light().name.lower(),
            "status": self.tracker.overall().value,
            "override": self.override.name.lower() if self.override else None,
            "device": getattr(self.device, "version", None) if self.device.connected else None,
            "sessions": self.tracker.snapshot(),
        }

    def sync_once(self) -> None:
        light = self.current_light()
        now = time.monotonic()
        if light != self._sent or now - self._last_send >= self.cfg.refresh_s:
            if self.device.set_light(light):
                if light != self._sent:
                    log.info("light: %s", light.name)
                self._sent = light
                self._last_send = now
            else:
                self._sent = None  # retry on the next tick

    def run_sync_loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.sync_once()
            except Exception:  # noqa: BLE001 - never let the loop die
                log.exception("sync failed")
            self._wake.wait(1.0)
            self._wake.clear()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()


def make_handler(service: LightService):
    class Handler(BaseHTTPRequestHandler):
        server_version = "AgentLight"

        def log_message(self, fmt, *args):  # route to logging
            log.debug("http: " + fmt, *args)

        def _reply(self, code: int, body: dict) -> None:
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _reject_browser(self) -> bool:
            # Block cross-site requests from web pages: browsers always send Origin
            # on cross-origin POSTs, and JSON content-type forces a CORS preflight
            # that this server never answers.
            if self.headers.get("Origin"):
                self._reply(403, {"error": "cross-origin requests are not allowed"})
                return True
            return False

        def _json_body(self) -> dict | None:
            if "application/json" not in (self.headers.get("Content-Type") or ""):
                self._reply(415, {"error": "Content-Type must be application/json"})
                return None
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                self._reply(413, {"error": "body too large"})
                return None
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                self._reply(400, {"error": "invalid JSON"})
                return None
            if not isinstance(body, dict):
                self._reply(400, {"error": "expected a JSON object"})
                return None
            return body

        def do_GET(self):
            if self._reject_browser():
                return
            if self.path == "/status":
                self._reply(200, service.status())
            else:
                self._reply(404, {"error": "not found"})

        def do_POST(self):
            if self._reject_browser():
                return
            body = self._json_body()
            if body is None:
                return
            try:
                if self.path == "/event":
                    event = AgentEvent(
                        agent=str(body["agent"])[:64],
                        status=parse_status(str(body["status"])),
                        session=str(body.get("session") or "default")[:128],
                        detail=str(body.get("detail") or "")[:128],
                    )
                    service.handle_event(event)
                elif self.path == "/override":
                    value = body.get("light")
                    service.set_override(Light.parse(value) if value else None)
                elif self.path == "/clear":
                    service.clear()
                else:
                    self._reply(404, {"error": "not found"})
                    return
            except (KeyError, ValueError) as exc:
                self._reply(400, {"error": str(exc)})
                return
            self._reply(200, service.status())

    return Handler


def serve(cfg: Config, device) -> None:
    service = LightService(cfg, device)
    httpd = ThreadingHTTPServer((cfg.host, cfg.port), make_handler(service))
    httpd.daemon_threads = True
    sync = threading.Thread(target=service.run_sync_loop, name="agentlight-sync", daemon=True)
    sync.start()
    log.info("AgentLight daemon listening on %s", cfg.base_url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        service.stop()
        httpd.server_close()
        try:
            device.set_light(Light.OFF)
        finally:
            device.close()
