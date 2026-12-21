"""Agent status model and multi-agent aggregation.

Several agents (and several sessions per agent) can report at the same time.
The physical light shows the most important status across all of them:

    FAILED > ATTENTION > WORKING > FINISHED > IDLE
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    IDLE = "idle"
    WORKING = "working"
    ATTENTION = "attention"
    FINISHED = "finished"
    FAILED = "failed"


class Light(str, Enum):
    """Values are the single-character firmware commands."""

    OFF = "O"
    RED = "R"
    YELLOW = "Y"
    BLINK = "B"
    GREEN = "G"

    @classmethod
    def parse(cls, text: str) -> "Light":
        key = text.strip().lower()
        aliases = {
            "off": cls.OFF, "o": cls.OFF, "idle": cls.OFF,
            "red": cls.RED, "r": cls.RED, "failed": cls.RED,
            "yellow": cls.YELLOW, "y": cls.YELLOW, "working": cls.YELLOW,
            "blink": cls.BLINK, "b": cls.BLINK, "attention": cls.BLINK,
            "green": cls.GREEN, "g": cls.GREEN, "finished": cls.GREEN,
        }
        if key not in aliases:
            raise ValueError(f"unknown light '{text}' (use off/red/yellow/blink/green)")
        return aliases[key]


PRIORITY = {
    Status.IDLE: 0,
    Status.FINISHED: 1,
    Status.WORKING: 2,
    Status.ATTENTION: 3,
    Status.FAILED: 4,
}

STATUS_TO_LIGHT = {
    Status.IDLE: Light.OFF,
    Status.WORKING: Light.YELLOW,
    Status.ATTENTION: Light.BLINK,
    Status.FINISHED: Light.GREEN,
    Status.FAILED: Light.RED,
}


def parse_status(text: str) -> Status:
    try:
        return Status(text.strip().lower())
    except ValueError:
        raise ValueError(f"unknown status '{text}' (use {', '.join(s.value for s in Status)})") from None


@dataclass(frozen=True)
class AgentEvent:
    agent: str
    status: Status
    session: str = "default"
    detail: str = ""


@dataclass
class SessionState:
    agent: str
    session: str
    status: Status
    detail: str
    updated: float

    def to_dict(self) -> dict:
        return {
            "agent": self.agent,
            "session": self.session,
            "status": self.status.value,
            "detail": self.detail,
            "age_s": round(time.time() - self.updated, 1),
        }


@dataclass
class Timeouts:
    """Seconds after the last update before a status decays to idle (0 = never)."""

    working: float = 900       # agent crashed / closed without a stop event
    attention: float = 1800
    finished: float = 600
    failed: float = 1800


@dataclass
class StateTracker:
    timeouts: Timeouts = field(default_factory=Timeouts)
    _sessions: dict = field(default_factory=dict, init=False, repr=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)

    def update(self, event: AgentEvent, now: float | None = None) -> None:
        now = time.time() if now is None else now
        key = (event.agent, event.session)
        with self._lock:
            if event.status is Status.IDLE:
                self._sessions.pop(key, None)
            else:
                self._sessions[key] = SessionState(event.agent, event.session, event.status, event.detail, now)

    def clear(self) -> None:
        with self._lock:
            self._sessions.clear()

    def expire(self, now: float | None = None) -> None:
        now = time.time() if now is None else now
        limits = {
            Status.WORKING: self.timeouts.working,
            Status.ATTENTION: self.timeouts.attention,
            Status.FINISHED: self.timeouts.finished,
            Status.FAILED: self.timeouts.failed,
        }
        with self._lock:
            for key, st in list(self._sessions.items()):
                limit = limits.get(st.status, 0)
                if limit and now - st.updated >= limit:
                    del self._sessions[key]

    def overall(self, now: float | None = None) -> Status:
        self.expire(now)
        with self._lock:
            if not self._sessions:
                return Status.IDLE
            return max((s.status for s in self._sessions.values()), key=PRIORITY.__getitem__)

    def light(self, now: float | None = None) -> Light:
        return STATUS_TO_LIGHT[self.overall(now)]

    def snapshot(self) -> list[dict]:
        with self._lock:
            return [s.to_dict() for s in self._sessions.values()]
