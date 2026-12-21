"""Cursor agent hooks (`.cursor/hooks.json` or `~/.cursor/hooks.json`).

Payloads include `hook_event_name` and `conversation_id`. Only
observe-only events are used, plus `beforeSubmitPrompt`, which always
answers `{"continue": true}`: AgentLight never blocks or approves actions.
Cursor exposes no "waiting for approval" hook, so ATTENTION is not reported.
"""
from __future__ import annotations

import json

from agentlight.integrations.base import Integration, register
from agentlight.states import Status

WORKING_EVENTS = {"beforesubmitprompt", "posttooluse", "posttoolusefailure", "afterfileedit",
                  "aftershellexecution", "aftermcpexecution", "afteragentthought",
                  "afteragentresponse", "subagentstart", "subagentstop", "precompact"}
HOOKED_EVENTS = ["beforeSubmitPrompt", "afterAgentThought", "postToolUse", "afterFileEdit", "stop", "sessionEnd"]


@register
class Cursor(Integration):
    name = "cursor"
    display_name = "Cursor"
    config_location = "%USERPROFILE%\\.cursor\\hooks.json (user) or <repo>/.cursor/hooks.json"

    def map_status(self, event: str, payload: dict) -> Status | None:
        if event in WORKING_EVENTS:
            return Status.WORKING
        if event == "stop":
            status = str(payload.get("status", "completed")).lower()
            return {"completed": Status.FINISHED, "error": Status.FAILED}.get(status, Status.IDLE)
        if event == "sessionend":
            return Status.IDLE
        return None

    def hook_output(self, event: str, payload: dict) -> str | None:
        if event == "beforesubmitprompt":
            return json.dumps({"continue": True})
        return json.dumps({})

    def hook_config(self, command: str) -> dict:
        return {"version": 1,
                "hooks": {ev: [{"command": f"{command} hook cursor {ev}", "timeout": 10}] for ev in HOOKED_EVENTS}}
