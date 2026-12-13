"""Regression tests for the two revisions in a recovery dispatch."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github" / "validation"))
from verify_coverage import PRIMARY, RECOVERY, artifact_revision, scan_settings
from verify_run import analysis_event

BASE, HEAD, MERGE = "a" * 40, "b" * 40, "c" * 40
PROOF = (BASE, HEAD, "codex/repair", MERGE)


def test_repair_artifacts_follow_controller_but_scan_follows_pr():
    event = {"inputs": {"reason": "repair", "controller": BASE, "number": "4"}}
    assert artifact_revision(RECOVERY, event, HEAD, PROOF) == BASE
    settings = scan_settings(analysis_event(event, PROOF), HEAD, PROOF)
    assert settings["sonar.scm.revision"] == HEAD
    assert settings["sonar.pullrequest.key"] == "4"


@pytest.mark.parametrize("controller,target", [(HEAD, HEAD), (BASE, MERGE)])
def test_reject_wrong_repair_revision(controller, target):
    event = {"inputs": {"reason": "repair", "controller": controller}}
    with pytest.raises(ValueError, match="repair controller or checkout mismatch"):
        artifact_revision(RECOVERY, event, target, PROOF)


@pytest.mark.parametrize("reason", ["failure", "cancelled", "unusable", "suppressed"])
def test_master_recovery_uses_merged_revision(reason):
    event = {"inputs": {"reason": reason, "controller": MERGE}}
    assert artifact_revision(RECOVERY, event, MERGE, PROOF) == MERGE
    settings = scan_settings(analysis_event(event, PROOF), MERGE, PROOF)
    assert settings["sonar.scm.revision"] == MERGE
    assert "sonar.pullrequest.key" not in settings


def test_normal_runs_use_the_checked_out_revision():
    assert artifact_revision(PRIMARY, {"pull_request": {}}, HEAD, PROOF) == HEAD
    assert artifact_revision(PRIMARY, {"after": MERGE}, MERGE, PROOF) == MERGE
