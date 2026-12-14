"""Only a queued status may delay validation of the current attempt."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github" / "validation"))
import verify_run as host


@pytest.fixture
def probe(monkeypatch):
    delays = []
    monkeypatch.setattr(host.time, "sleep", delays.append)
    repo = dict(id=host.RID, full_name=host.REPO)
    path = ".github/workflows/ci.yml"
    run = dict(id=7, workflow_id=8, run_attempt=1, path=path, event="pull_request",
               actor=host.OWNER, triggering_actor=host.OWNER, repository=repo, head_repository=repo)
    env = dict(GITHUB_ACTOR=host.OWNER["login"], GITHUB_TRIGGERING_ACTOR=host.OWNER["login"],
               GITHUB_ACTOR_ID=str(host.OWNER["id"]))

    def check(*responses, state="active"):
        replies = iter(responses)

        def get(path_requested):
            if path_requested == "actions/runs/7":
                return {**run, **next(replies)}
            assert path_requested == "actions/workflows/ci.yml"
            return dict(id=8, state=state, path=path)

        return host.active_run(get, env, host.CI, "pull_request", 7, 1)

    return check, delays, env


QUEUED = dict(status="queued")
RUNNING = dict(status="in_progress")


def test_wait_for_running(probe):
    check, delays, _ = probe
    assert check(QUEUED, QUEUED, RUNNING)["status"] == "in_progress"
    assert delays == [2, 4]


def test_stop_waiting(probe):
    check, delays, _ = probe
    with pytest.raises(ValueError, match="remained queued"):
        check(*[QUEUED] * 4)
    assert delays == [2, 4, 8]


def test_recheck_identity(probe):
    check, delays, _ = probe
    with pytest.raises(ValueError, match="identity mismatch"):
        check(QUEUED, dict(RUNNING, run_attempt=2))
    assert delays == [2]


def test_fail_immediately(probe):
    check, delays, env = probe
    with pytest.raises(ValueError, match="unexpected workflow run status"):
        check(dict(status="completed"))
    with pytest.raises(ValueError, match="inactive"):
        check(QUEUED, state="disabled_manually")
    with pytest.raises(ValueError, match="identity mismatch"):
        check(dict(QUEUED, id=99))
    env["GITHUB_TRIGGERING_ACTOR"] = "other"
    with pytest.raises(ValueError, match="runner actor"):
        check(QUEUED)
    assert not delays
