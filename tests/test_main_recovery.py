import json
import sys
from types import SimpleNamespace

import pytest

from research.analysis import sequential_main as study
from research.ledger import Ledger


def test_connection_reset_resume_retains_hold_and_does_not_resend(tmp_path, monkeypatch):
    tasks = {tid: (SimpleNamespace(task_id=tid, prompt=tid, benchmark=benchmark), None, None, None)
             for benchmark, tid, _ in study.ORDER}
    snapshot = {"workplace_image": "fixture", "tasks": dict.fromkeys(tasks, {})}
    qualification = tmp_path / "qualification.json"
    qualification.write_text(json.dumps({
        "snapshot": snapshot,
        "controls": dict.fromkeys(tasks, {"positive": True, "no_submission_passed": False}),
    }), encoding="utf-8")
    aa = study.ORDER[1][1]
    condition = next(iter(study.schedule([aa], trials=1)))[1]
    request_id = f"main/aa-briefcase-lite/{aa}/{condition}/1/none/produce/1"
    calls = []

    def trial(task, _prompt, _effort, _inputs, _terminal, folder, ledger, *args, **kwargs):
        folder.mkdir(parents=True, exist_ok=True)
        key = task.task_id, kwargs["condition"]
        calls.append(key)
        if key == (aa, condition):
            ledger.reserve(request_id, 199121)
            raise ConnectionResetError(10054, "fixture reset")
        return {"artifacts": {}}

    monkeypatch.setitem(sys.modules, "tiktoken", SimpleNamespace(
        get_encoding=lambda _: SimpleNamespace(encode_ordinary=None)))
    monkeypatch.setattr(study, "QUALIFIED", qualification)
    monkeypatch.setattr(study, "EXTRA_CONTROLS", qualification)
    monkeypatch.setattr(study, "OUTPUT", tmp_path / "legacy")
    monkeypatch.setattr(study, "setup", lambda *args, **kwargs: tasks)
    monkeypatch.setattr(study, "snapshot", lambda _: snapshot)
    monkeypatch.setattr(study, "public_search", dict)
    monkeypatch.setattr(study, "check_project_budget", lambda _: 0)
    monkeypatch.setattr(study, "verify_model_access", lambda **kwargs: None)
    monkeypatch.setattr(study, "render", lambda prompt, *args: prompt)
    monkeypatch.setattr(study, "run_trial", trial)
    monkeypatch.setattr(study, "grade", lambda *args, **kwargs: ([], []))

    output = tmp_path / "run"
    with pytest.raises(RuntimeError, match="API interruption"):
        study.run(output, False, True, block_limit=3)
    with pytest.raises(ValueError, match="sole unresolved request"):
        study.run(output, False, True, block_limit=3, resume=True)
    assert len(calls) == 5

    assert study.run(output, False, True, block_limit=3, resume=True,
                     acknowledge_interruption=request_id) == list(tasks)[:3]
    assert len(calls) == 12 and calls.count((aa, condition)) == 1
    ledger = Ledger(output / "ledger.sqlite", study.CAP, study.RESERVE)
    row = ledger.load(f"{aa}/{condition}/1")
    assert row["completion"] is None and row["interrupted_request"] == request_id
    assert study.committed(ledger) == 199121
