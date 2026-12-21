"""Configuration: defaults, optionally overridden by a TOML file.

Location (first match wins):
  1. $AGENTLIGHT_CONFIG
  2. %APPDATA%\\AgentLight\\config.toml   (Windows)
  3. ~/.config/agentlight/config.toml      (other OSes)

Example config.toml:

    host = "127.0.0.1"
    port = 47811
    serial_port = "COM5"        # omit for auto-detection
    autostart_daemon = true
    watchdog_s = 90

    [timeouts]
    working = 900
    attention = 1800
    finished = 600
    failed = 1800
"""
from __future__ import annotations

import os
import sys
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path

from agentlight.states import Timeouts


def default_config_path() -> Path:
    env = os.environ.get("AGENTLIGHT_CONFIG")
    if env:
        return Path(env)
    if sys.platform == "win32" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "AgentLight" / "config.toml"
    return Path.home() / ".config" / "agentlight" / "config.toml"


@dataclass
class Config:
    host: str = "127.0.0.1"
    port: int = 47811
    serial_port: str | None = None
    usb_vid: int = 0x1209      # ch55xduino default CDC
    usb_pid: int = 0xC550
    autostart_daemon: bool = True
    watchdog_s: int = 90       # firmware turns LEDs off if the daemon disappears
    refresh_s: float = 30      # re-send the current state this often
    timeouts: Timeouts = field(default_factory=Timeouts)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @classmethod
    def load(cls, path: Path | None = None) -> "Config":
        path = path or default_config_path()
        cfg = cls()
        if not path.exists():
            return cfg
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        names = {f.name for f in fields(cls)} - {"timeouts"}
        for key, value in data.items():
            if key in names:
                setattr(cfg, key, value)
        for key, value in data.get("timeouts", {}).items():
            if hasattr(cfg.timeouts, key):
                setattr(cfg.timeouts, key, float(value))
        if cfg.host not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("AgentLight only binds to localhost; refusing host=" + cfg.host)
        return cfg
