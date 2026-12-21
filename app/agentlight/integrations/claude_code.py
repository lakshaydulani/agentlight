"""Claude Code hooks (settings.json -> "hooks").

Payloads are JSON on stdin and include `hook_event_name` and `session_id`.
"""
from __future__ import annotations

from agentlight.integrations.base import Integration, register
from agentlight.states import Status

WORKING_EVENTS = {"userpromptsubmit", "pretooluse", "posttooluse", "posttoolusefailure",
                  "subagentstart", "subagentstop", "precompact"}
# Notification types that do NOT need the user (Claude is simply idle after finishing).
QUIET_NOTIFICATIONS = {"idleprompt", "authsuccess"}


@register
class ClaudeCode(Integration):
    name = "claude-code"
    aliases = ("claude", "claudecode")
    display_name = "Claude Code"
    config_location = "~/.claude/settings.json (user) or <repo>/.claude/settings.json (project)"

    def map_status(self, event: str, payload: dict) -> Status | None:
        if event in WORKING_EVENTS:
            return Status.WORKING
        if event == "notification":
            kind = "".join(c for c in str(payload.get("notification_type", "")).lower() if c.isalnum())
            return None if kind in QUIET_NOTIFICATIONS else Status.ATTENTION
        if event == "stop":
            return Status.FINISHED
        if event == "stopfailure":
            return Status.FAILED
        if event == "sessionend":
            return Status.IDLE
        return None

    def hook_config(self, command: str) -> dict:
        cmd = f"{command} hook claude-code"
        entry = [{"hooks": [{"type": "command", "command": cmd, "timeout": 10}]}]
        tool_entry = [{"matcher": "*", "hooks": [{"type": "command", "command": cmd, "timeout": 10}]}]
        return {
            "hooks": {
                "UserPromptSubmit": entry,
                "PreToolUse": tool_entry,
                "PostToolUse": tool_entry,
                "Notification": entry,
                "Stop": entry,
                "SessionEnd": entry,
            }
        }
