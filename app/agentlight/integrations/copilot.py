"""GitHub Copilot hooks (Copilot CLI and VS Code agent mode).

Copilot CLI loads `{"version": 1, "hooks": {...}}` files from
`~/.copilot/hooks/*.json` or `<repo>/.github/hooks/*.json`. Its camelCase
payloads do not contain the event name, so the event is passed on the
command line (`agentlight hook copilot agentStop`). VS Code-compatible
payloads carry `hook_event_name`, which is used when no argument is given.
"""
from __future__ import annotations

from agentlight.integrations.base import Integration, register
from agentlight.states import Status

WORKING_EVENTS = {"userpromptsubmitted", "userpromptsubmit", "pretooluse", "posttooluse",
                  "posttoolusefailure", "subagentstart", "subagentstop", "precompact"}
ATTENTION_NOTIFICATIONS = {"permissionprompt", "elicitationdialog"}

HOOKED_EVENTS = ["userPromptSubmitted", "preToolUse", "postToolUse", "agentStop",
                 "errorOccurred", "notification", "sessionEnd"]


@register
class Copilot(Integration):
    name = "copilot"
    aliases = ("github-copilot", "copilot-cli", "vscode", "vscode-copilot")
    display_name = "GitHub Copilot"
    config_location = "%USERPROFILE%\\.copilot\\hooks\\agentlight.json (user) or <repo>/.github/hooks/agentlight.json"

    def map_status(self, event: str, payload: dict) -> Status | None:
        if event in WORKING_EVENTS:
            return Status.WORKING
        if event in ("agentstop", "stop"):
            return Status.FINISHED
        if event == "erroroccurred":
            return None if payload.get("recoverable", False) else Status.FAILED
        if event == "notification":
            kind = "".join(c for c in str(payload.get("notification_type", "")).lower() if c.isalnum())
            return Status.ATTENTION if kind in ATTENTION_NOTIFICATIONS else None
        if event == "sessionend":
            return Status.IDLE
        return None

    def hook_config(self, command: str) -> dict:
        hooks = {}
        for ev in HOOKED_EVENTS:
            entry = {"type": "command", "command": f"{command} hook copilot {ev}", "timeoutSec": 10}
            if ev == "notification":
                entry["matcher"] = "permission_prompt|elicitation_dialog"
            hooks[ev] = [entry]
        return {"version": 1, "hooks": hooks}
