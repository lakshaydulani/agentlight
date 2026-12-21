import json

import pytest

from agentlight.integrations import get_integration
from agentlight.states import Status


@pytest.mark.parametrize("event,payload,expected", [
    (None, {"hook_event_name": "UserPromptSubmit"}, Status.WORKING),
    (None, {"hook_event_name": "PreToolUse", "tool_name": "Bash"}, Status.WORKING),
    (None, {"hook_event_name": "Notification", "notification_type": "permission_prompt"}, Status.ATTENTION),
    (None, {"hook_event_name": "Notification", "notification_type": "idle_prompt"}, None),
    (None, {"hook_event_name": "Stop"}, Status.FINISHED),
    (None, {"hook_event_name": "SessionEnd"}, Status.IDLE),
    (None, {"hook_event_name": "SessionStart"}, None),
])
def test_claude_code(event, payload, expected):
    ev = get_integration("claude-code").to_event(event, {"session_id": "abc", **payload})
    assert (ev.status if ev else None) == expected
    if ev:
        assert ev.session == "abc" and ev.agent == "claude-code"


@pytest.mark.parametrize("event,payload,expected", [
    ("userPromptSubmitted", {}, Status.WORKING),
    ("preToolUse", {"toolName": "bash"}, Status.WORKING),
    ("agentStop", {"stopReason": "end_turn"}, Status.FINISHED),
    ("errorOccurred", {"recoverable": True}, None),
    ("errorOccurred", {"recoverable": False}, Status.FAILED),
    ("notification", {"notification_type": "permission_prompt"}, Status.ATTENTION),
    ("notification", {"notification_type": "shell_completed"}, None),
    (None, {"hook_event_name": "Stop"}, Status.FINISHED),  # VS Code-compatible payload
])
def test_copilot(event, payload, expected):
    ev = get_integration("copilot").to_event(event, {"sessionId": "s1", **payload})
    assert (ev.status if ev else None) == expected
    if ev:
        assert ev.session == "s1"


@pytest.mark.parametrize("payload,expected", [
    ({"hook_event_name": "beforeSubmitPrompt"}, Status.WORKING),
    ({"hook_event_name": "afterFileEdit"}, Status.WORKING),
    ({"hook_event_name": "stop", "status": "completed"}, Status.FINISHED),
    ({"hook_event_name": "stop", "status": "error"}, Status.FAILED),
    ({"hook_event_name": "stop", "status": "aborted"}, Status.IDLE),
])
def test_cursor(payload, expected):
    cur = get_integration("cursor")
    ev = cur.to_event(None, {"conversation_id": "c1", **payload})
    assert ev.status == expected and ev.session == "c1"


def test_cursor_never_blocks_prompt():
    out = get_integration("cursor").hook_output("beforesubmitprompt", {})
    assert json.loads(out) == {"continue": True}


@pytest.mark.parametrize("name", ["claude-code", "copilot", "cursor"])
def test_hook_configs_reference_integration(name):
    text = get_integration(name).hook_config_json("agentlight")
    assert f"agentlight hook {name}" in text


def test_unknown_integration():
    with pytest.raises(KeyError):
        get_integration("nope")
