"""Command-line interface: `agentlight <command>` (or `python -m agentlight`)."""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

from agentlight import __version__
from agentlight.client import DaemonUnavailable, request, request_with_autostart
from agentlight.config import Config, default_config_path
from agentlight.device import LightDevice, NullDevice, all_ports, candidate_ports
from agentlight.integrations import available, get_integration
from agentlight.states import Light, parse_status

MAX_HOOK_INPUT = 1024 * 1024


def _device(cfg: Config, dry_run: bool = False):
    if dry_run:
        return NullDevice()
    return LightDevice(cfg.serial_port, cfg.usb_vid, cfg.usb_pid, watchdog_s=cfg.watchdog_s)


def _log_file() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".local" / "state")
    path = Path(base) / "AgentLight" / "agentlight.log"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


# -- commands ---------------------------------------------------------
def cmd_daemon(cfg: Config, args) -> int:
    from agentlight.daemon import serve

    handlers = [logging.StreamHandler()] if sys.stderr else []
    handlers.append(logging.FileHandler(_log_file(), encoding="utf-8"))
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", handlers=handlers, force=True)
    if args.port:
        cfg.serial_port = args.port
    try:
        serve(cfg, _device(cfg, args.dry_run))
    except OSError as exc:
        logging.error("cannot listen on %s (%s) - is the daemon already running?", cfg.base_url, exc)
        return 1
    return 0


def cmd_set(cfg: Config, args) -> int:
    light = Light.parse(args.light)
    try:
        request(cfg, "POST", "/override", {"light": light.name.lower()})
        print(f"override -> {light.name.lower()} (run 'agentlight auto' to resume agent status)")
    except DaemonUnavailable:
        dev = _device(cfg)
        if not dev.set_light(light):
            print("AgentLight device not found", file=sys.stderr)
            return 1
        dev.close()
        print(f"light -> {light.name.lower()} (direct, daemon not running)")
    return 0


def cmd_auto(cfg: Config, args) -> int:
    request(cfg, "POST", "/override", {"light": None})
    print("following agent status")
    return 0


def cmd_clear(cfg: Config, args) -> int:
    request(cfg, "POST", "/clear", {})
    print("all agent sessions cleared")
    return 0


def cmd_status(cfg: Config, args) -> int:
    try:
        print(json.dumps(request(cfg, "GET", "/status"), indent=2))
    except DaemonUnavailable:
        print("daemon not running")
        return 1
    return 0


def cmd_event(cfg: Config, args) -> int:
    body = {"agent": args.agent, "status": parse_status(args.status).value, "session": args.session}
    print(json.dumps(request_with_autostart(cfg, "POST", "/event", body)["light"]))
    return 0


def _read_stdin_json() -> dict:
    if sys.stdin is None or sys.stdin.isatty():
        return {}
    raw = sys.stdin.buffer.read(MAX_HOOK_INPUT)
    try:
        data = json.loads(raw.decode("utf-8-sig") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def cmd_hook(cfg: Config, args) -> int:
    """Entry point for agent hooks. Must be fast and must never fail the agent."""
    integration = get_integration(args.integration)
    payload = _read_stdin_json()
    event_name = integration.event_name(args.event, payload)
    try:
        event = integration.to_event(args.event, payload)
        if event is not None:
            request_with_autostart(cfg, "POST", "/event",
                                   {"agent": event.agent, "status": event.status.value,
                                    "session": event.session, "detail": event.detail})
    except Exception as exc:  # noqa: BLE001 - report but never break the agent
        print(f"agentlight: {exc}", file=sys.stderr)
    finally:
        out = integration.hook_output(event_name, payload)
        if out is not None:
            print(out)
    return 0


def cmd_ports(cfg: Config, args) -> int:
    matches = set(candidate_ports(cfg.usb_vid, cfg.usb_pid))
    for dev, desc in all_ports():
        print(f"{'*' if dev in matches else ' '} {dev:8} {desc}")
    print(f"\n* = VID:PID {cfg.usb_vid:04X}:{cfg.usb_pid:04X} (ch55xduino CDC)")
    dev = _device(cfg)
    if dev.connect():
        print(f"AgentLight found: {dev.version}")
        dev.close()
    else:
        print("No AgentLight firmware responded.")
    return 0


def cmd_test(cfg: Config, args) -> int:
    dev = _device(cfg, args.dry_run)
    if not dev.self_test():
        print("AgentLight device not found (is the daemon holding the port? stop it first)", file=sys.stderr)
        return 1
    print(f"self-test OK ({dev.version})")
    dev.close()
    return 0


def cmd_demo(cfg: Config, args) -> int:
    dev = _device(cfg, args.dry_run)
    for light in (Light.OFF, Light.YELLOW, Light.BLINK, Light.GREEN, Light.RED, Light.OFF):
        print(f"{light.name.lower():7} ", end="", flush=True)
        if not dev.set_light(light):
            print("\nAgentLight device not found", file=sys.stderr)
            return 1
        time.sleep(args.delay)
    print()
    dev.close()
    return 0


def cmd_hooks_config(cfg: Config, args) -> int:
    integration = get_integration(args.integration)
    command = args.command or "agentlight"
    print(f"// {integration.display_name}: merge into {integration.config_location}")
    print(integration.hook_config_json(command))
    return 0


# -- parser -----------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="agentlight", description="USB traffic light for AI coding agents")
    p.add_argument("--version", action="version", version=f"agentlight {__version__}")
    p.add_argument("--config", type=Path, help=f"config file (default: {default_config_path()})")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("daemon", help="run the background service that owns the light")
    s.add_argument("--port", help="serial port, e.g. COM5 (default: auto-detect)")
    s.add_argument("--dry-run", action="store_true", help="no hardware; log light changes")
    s.add_argument("-v", "--verbose", action="store_true")
    s.set_defaults(func=cmd_daemon)

    s = sub.add_parser("set", help="force a light (manual override)")
    s.add_argument("light", help="off | red | yellow | blink | green")
    s.set_defaults(func=cmd_set)

    sub.add_parser("auto", help="remove manual override").set_defaults(func=cmd_auto)
    sub.add_parser("clear", help="forget all agent sessions").set_defaults(func=cmd_clear)
    sub.add_parser("status", help="show daemon state").set_defaults(func=cmd_status)

    s = sub.add_parser("event", help="report a status for any agent / script")
    s.add_argument("agent")
    s.add_argument("status", help="idle | working | attention | finished | failed")
    s.add_argument("--session", default="default")
    s.set_defaults(func=cmd_event)

    s = sub.add_parser("hook", help="called by agent hooks; reads the hook JSON from stdin")
    s.add_argument("integration", help=f"one of: {', '.join(available())}")
    s.add_argument("event", nargs="?", help="hook event name (if not in the payload)")
    s.set_defaults(func=cmd_hook)

    s = sub.add_parser("hooks-config", help="print hook configuration for an agent")
    s.add_argument("integration", help=f"one of: {', '.join(available())}")
    s.add_argument("--command", help="command used to invoke agentlight (default: agentlight)")
    s.set_defaults(func=cmd_hooks_config)

    sub.add_parser("ports", help="list serial ports and detect the device").set_defaults(func=cmd_ports)

    for name, func, helptext in (("test", cmd_test, "run the LED self-test"),
                                 ("demo", cmd_demo, "cycle through all states")):
        s = sub.add_parser(name, help=helptext)
        s.add_argument("--dry-run", action="store_true")
        if name == "demo":
            s.add_argument("--delay", type=float, default=2.0)
        s.set_defaults(func=func)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = Config.load(args.config)
    try:
        return args.func(cfg, args)
    except DaemonUnavailable:
        print("AgentLight daemon is not running. Start it with: agentlight daemon", file=sys.stderr)
        return 1
    except (KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
