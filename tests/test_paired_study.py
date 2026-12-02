from io import BytesIO
import json
import os
from pathlib import Path

import pytest

from tools import paired_study


@pytest.mark.skipif(os.environ.get("ANOTE_TEST_DOCKER") != "1", reason="requires pinned Docker images")
def test_paired_budget_and_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(paired_study, "POSITIONS", (8, 11))
    calls = []

    def transport(request, timeout):
        calls.append(request.data)
        return BytesIO(json.dumps({"choices": [{"message": {"content": '{"submit":true}'},
                                                "finish_reason": "stop"}],
                                   "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).encode())

    root = Path.cwd().resolve()
    cap = paired_study.TERMINAL_BOUND
    rows = paired_study.execute(root, cap, "terminal", transport, fixture_dir=tmp_path)
    assert len(rows) == len(calls) == 2
    assert {row["condition"] for row in rows} == {"raw", "structured"}
    assert all(row["completion"] is False for row in rows)
    report = json.loads((tmp_path / "interim.json").read_text())
    assert report["evidence"] == "fixture"
    assert report["comparisons"]["terminal-bench-2"]["ties"] == 1
    assert paired_study.execute(root, cap, "terminal", transport, fixture_dir=tmp_path) == rows
    assert len(calls) == 2
