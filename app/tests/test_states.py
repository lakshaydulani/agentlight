from agentlight.states import AgentEvent, Light, StateTracker, Status, Timeouts


def ev(status, agent="a", session="s"):
    return AgentEvent(agent, status, session)


def test_priority_across_agents():
    t = StateTracker()
    t.update(ev(Status.FINISHED, "claude-code"), now=0)
    t.update(ev(Status.WORKING, "copilot"), now=0)
    assert t.light(now=1) is Light.YELLOW
    t.update(ev(Status.ATTENTION, "cursor"), now=1)
    assert t.light(now=2) is Light.BLINK
    t.update(ev(Status.FAILED, "copilot"), now=2)
    assert t.light(now=3) is Light.RED


def test_same_session_replaces_status_and_idle_removes():
    t = StateTracker()
    t.update(ev(Status.FAILED), now=0)
    t.update(ev(Status.WORKING), now=1)
    assert t.overall(now=2) is Status.WORKING
    t.update(ev(Status.IDLE), now=3)
    assert t.light(now=3) is Light.OFF


def test_statuses_decay_after_timeout():
    t = StateTracker(Timeouts(working=10, attention=0, finished=5, failed=20))
    t.update(ev(Status.FINISHED, session="1"), now=0)
    t.update(ev(Status.ATTENTION, session="2"), now=0)
    assert t.overall(now=4) is Status.ATTENTION
    t.update(ev(Status.IDLE, session="2"), now=4)
    assert t.overall(now=4.9) is Status.FINISHED
    assert t.overall(now=5) is Status.IDLE  # finished expired
    t.update(ev(Status.WORKING), now=100)
    assert t.overall(now=109) is Status.WORKING
    assert t.overall(now=110) is Status.IDLE  # stale working session dropped


def test_light_parse_aliases():
    assert Light.parse("Blink") is Light.BLINK
    assert Light.parse("failed") is Light.RED
