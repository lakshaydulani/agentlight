# Software and agent integrations

The Windows application lives in [app/](../app). It needs Python 3.11+ and `pyserial`.

```
 Copilot / Claude Code / Cursor
        │  hook runs:  agentlight hook <agent> [event]   (JSON payload on stdin)
        ▼
 agentlight daemon  (127.0.0.1:47811, owns the COM port)
        │  aggregates all agents & sessions, applies time-outs
        ▼
 USB CDC  ──►  CH552G firmware  ──►  LEDs
```

## Install

```powershell
cd app
pip install .            # installs the `agentlight` command
agentlight ports         # lists COM ports, '*' marks the AgentLight VID:PID
agentlight test          # LED self-test
agentlight demo          # cycles off → yellow → blink → green → red → off
```

## The daemon

Only one process can own a COM port, so a small daemon holds it and every hook talks to the daemon
over localhost HTTP. **Hooks start the daemon automatically** (hidden, via `pythonw`) if it is not running.

```powershell
agentlight daemon            # foreground with logs (Ctrl+C to stop)
agentlight daemon --dry-run  # no hardware, logs the light changes
agentlight status            # JSON: light, overall status, sessions
agentlight set blink         # manual override (off/red/yellow/blink/green)
agentlight auto              # back to agent-driven
agentlight clear             # forget all sessions
agentlight event my-script working     # report status from any script
```

To start it at login: press `Win+R`, enter `shell:startup`, and create a shortcut to
`pythonw.exe -m agentlight daemon`. Logs: `%LOCALAPPDATA%\AgentLight\agentlight.log`.

### Aggregation rules

Each `(agent, session)` pair keeps its own status. The light shows the highest priority:

**failed (red) > attention (blinking) > working (yellow) > finished (green) > idle (off)**

Statuses decay to idle after a time-out so a crashed agent cannot leave the light stuck:

| Status    | Default time-out |
| --------- | ---------------- |
| working   | 15 min without any hook event |
| attention | 30 min           |
| finished  | 10 min           |
| failed    | 30 min           |

### Configuration

Optional `%APPDATA%\AgentLight\config.toml` (or set `AGENTLIGHT_CONFIG`):

```toml
port = 47811
serial_port = "COM5"      # omit for auto-detect (VID:PID 1209:C550 + handshake)
autostart_daemon = true
watchdog_s = 90           # firmware switches off if the daemon disappears

[timeouts]
working = 900
attention = 1800
finished = 600
failed = 1800
```

### Security

The daemon binds to `127.0.0.1` only, refuses requests carrying a browser `Origin` header and requires
`application/json` (forcing a CORS pre-flight it never answers), so web pages cannot drive the light.
Hooks never block, approve or modify agent actions.

## Agent setup

`agentlight hooks-config <agent>` prints a ready-to-merge configuration. Copies are in
[app/hooks/](../app/hooks). If `agentlight` is not on PATH for the agent, use
`--command "C:\Path\To\python.exe -m agentlight"`.

### GitHub Copilot (CLI and VS Code)

Save [copilot.agentlight.json](../app/hooks/copilot.agentlight.json) as
`%USERPROFILE%\.copilot\hooks\agentlight.json` (all repos) or `<repo>\.github\hooks\agentlight.json`.

| Hook                         | Light        |
| ---------------------------- | ------------ |
| `userPromptSubmitted`, `preToolUse`, `postToolUse` | working |
| `notification` (permission prompt / question)      | attention |
| `agentStop`                  | finished     |
| `errorOccurred` (non-recoverable) | failed  |
| `sessionEnd`                 | idle         |

Copilot's camelCase payloads do not contain the event name, so it is passed as an argument
(`agentlight hook copilot agentStop`). VS Code-style payloads with `hook_event_name` are also understood.

### Claude Code

Merge [claude-code.settings.json](../app/hooks/claude-code.settings.json) into
`%USERPROFILE%\.claude\settings.json` (or `<repo>\.claude\settings.json`).

| Hook                                     | Light     |
| ---------------------------------------- | --------- |
| `UserPromptSubmit`, `PreToolUse`, `PostToolUse` | working |
| `Notification` (permission / question; not `idle_prompt`) | attention |
| `Stop`                                   | finished  |
| `SessionEnd`                             | idle      |

### Cursor

Save [cursor.hooks.json](../app/hooks/cursor.hooks.json) as `%USERPROFILE%\.cursor\hooks.json`
(or `<repo>\.cursor\hooks.json`).

| Hook                                                          | Light     |
| ------------------------------------------------------------- | --------- |
| `beforeSubmitPrompt`, `afterAgentThought`, `postToolUse`, `afterFileEdit` | working |
| `stop` with `status: completed` / `error` / `aborted`         | finished / failed / idle |
| `sessionEnd`                                                  | idle      |

`beforeSubmitPrompt` is a gating hook; AgentLight always answers `{"continue": true}`. Cursor has no
"waiting for approval" hook, so blinking (attention) is not available for Cursor.

> Hook schemas evolve quickly. The mappings were checked against the Copilot hooks reference and
> Cursor hooks docs in December 2026; if an agent renames events, only its integration module needs updating.

## Adding a new agent

Create `app/agentlight/integrations/<agent>.py`:

```python
from agentlight.integrations.base import Integration, register
from agentlight.states import Status

@register
class MyAgent(Integration):
    name = "my-agent"
    display_name = "My Agent"
    config_location = "~/.myagent/hooks.json"

    def map_status(self, event: str, payload: dict) -> Status | None:
        # `event` is normalised: lower-case, alphanumerics only ("PreToolUse" -> "pretooluse")
        return {"start": Status.WORKING, "done": Status.FINISHED}.get(event)

    def hook_config(self, command: str) -> dict:
        return {"done": f"{command} hook my-agent done"}
```

then import it in `agentlight/integrations/__init__.py` and add cases to `tests/test_integrations.py`.
Agents without a hook system can simply call `agentlight event my-agent working|finished|failed`.

## Development

```powershell
cd app
pip install -e .[dev]
pytest
```
