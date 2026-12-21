"""Tiny HTTP client used by hooks and the CLI to reach the daemon."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

from agentlight.config import Config


class DaemonUnavailable(Exception):
    pass


def request(cfg: Config, method: str, path: str, body: dict | None = None, timeout: float = 2.0) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(cfg.base_url + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise ValueError(f"daemon rejected request: {detail}") from None
    except (urllib.error.URLError, OSError) as exc:
        raise DaemonUnavailable(str(exc)) from None


def start_daemon_detached() -> None:
    """Launch `python -m agentlight daemon` without a console window."""
    exe = sys.executable
    if os.name == "nt":
        pythonw = os.path.join(os.path.dirname(exe), "pythonw.exe")
        if os.path.exists(pythonw):
            exe = pythonw
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
        subprocess.Popen([exe, "-m", "agentlight", "daemon"], creationflags=flags, close_fds=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.Popen([exe, "-m", "agentlight", "daemon"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def request_with_autostart(cfg: Config, method: str, path: str, body: dict | None = None) -> dict:
    try:
        return request(cfg, method, path, body)
    except DaemonUnavailable:
        if not cfg.autostart_daemon:
            raise
    start_daemon_detached()
    deadline = time.monotonic() + 5
    while True:
        time.sleep(0.4)
        try:
            return request(cfg, method, path, body)
        except DaemonUnavailable:
            if time.monotonic() > deadline:
                raise
