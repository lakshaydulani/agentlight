"""Integration framework for coding agents.

An integration translates an agent's native hook payload into an
AgentLight status. Agents invoke

    agentlight hook <integration> [event-name]

and pipe their JSON hook payload to stdin. To add a new agent, subclass
`Integration`, decorate it with `@register`, and import the module in
`agentlight/integrations/__init__.py`.
"""
from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod

from agentlight.states import AgentEvent, Status

_REGISTRY: dict[str, "Integration"] = {}


def normalize(name: str | None) -> str:
    """'PreToolUse', 'preToolUse', 'pre_tool_use' -> 'pretooluse'."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def register(cls: type["Integration"]) -> type["Integration"]:
    inst = cls()
    for key in (inst.name, *inst.aliases):
        _REGISTRY[normalize(key)] = inst
    return cls


def get_integration(name: str) -> "Integration":
    try:
        return _REGISTRY[normalize(name)]
    except KeyError:
        raise KeyError(f"unknown integration '{name}'. Available: {', '.join(available())}") from None


def available() -> list[str]:
    return sorted({i.name for i in _REGISTRY.values()})


class Integration(ABC):
    name: str = ""
    aliases: tuple[str, ...] = ()
    display_name: str = ""
    config_location: str = ""

    @abstractmethod
    def map_status(self, event: str, payload: dict) -> Status | None:
        """Return the new status for this hook event, or None to ignore it."""

    def session_id(self, payload: dict) -> str:
        for key in ("session_id", "sessionId", "conversation_id", "conversationId"):
            if payload.get(key):
                return str(payload[key])
        return "default"

    def event_name(self, explicit: str | None, payload: dict) -> str:
        return normalize(explicit or payload.get("hook_event_name") or payload.get("hookEventName"))

    def to_event(self, explicit_event: str | None, payload: dict) -> AgentEvent | None:
        event = self.event_name(explicit_event, payload)
        status = self.map_status(event, payload)
        if status is None:
            return None
        return AgentEvent(agent=self.name, status=status, session=self.session_id(payload), detail=event)

    def hook_output(self, event: str, payload: dict) -> str | None:
        """Text the hook must print to stdout (some agents require a JSON reply)."""
        return None

    @abstractmethod
    def hook_config(self, command: str) -> dict:
        """Example hook configuration wiring this agent to `command`."""

    def hook_config_json(self, command: str) -> str:
        return json.dumps(self.hook_config(command), indent=2)
