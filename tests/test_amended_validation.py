from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path

import pytest

from research.ledger import BudgetExceeded, Ledger
from research.main_runner import FIXTURE
from tools import amended_validation as validation


def test_truncated_grade_remains_unscored(tmp_path):
    from types import SimpleNamespace

    task = SimpleNamespace(prompt="example", benchmark="job-bench")
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    path = artifacts / "memo.txt"
    path.write_text("native evidence")
    gen = {"artifacts": {path.name: validation.file_hash(path)}, "files": {path.name: "pass"}}
    criteria = [{"id": "criterion", "criterion": "Uses evidence"}]
    outcomes = validation.grade(task, criteria, gen, tmp_path, "raw",
                                lambda *args: {"choices": [{"finish_reason": "length"}]})
    assert outcomes == [{"id": "criterion", "pass": None, "evidence": "Incomplete judge response"}]


@pytest.mark.skipif(os.environ.get("ANOTE_TEST_DOCKER") != "1", reason="requires pinned Docker image")
@pytest.mark.parametrize("interrupt", (False, True))
def test_amended_block_offline(tmp_path, interrupt):
    calls = Counter()
    script = f"names = {validation.ENTRY[2]!r}\n" + FIXTURE
    command = ("test ! -e /tests && test ! -e /solution && test -z \"${OPENAI_API_KEY+x}\" && "
               "test -r Incoming_Donations_Q4_2024.csv && "
               "cmp Incoming_Donations_Q4_2024.csv /inputs/Incoming_Donations_Q4_2024.csv && "
               "test ! -w Incoming_Donations_Q4_2024.csv && cat > build.py <<'PY'\n"
               "assert False, 'repair marker'\n" + script + "\nPY\npython build.py")

    def transport(req, timeout):
        body = json.loads(req.data)
        system, prompt, *context = [m["content"] for m in body["messages"]]
        calls[prompt] += 1
        finish = "stop"
        if body["model"] == validation.JUDGE:
            payload = json.loads(prompt)
            assert len(payload["artifacts"]) == 3
            assert any("pages" in artifact for artifact in payload["artifacts"].values())
            content = json.dumps({"outcomes": [{"id": key, "pass": True, "evidence": "fixture"}
                                               for key in payload["criteria"]]})
        else:
            assert "rubric" not in system.lower()
            data = json.loads(context[0])
            turn = data["turn"]
            assert data["inputs"]["files"]
            if interrupt and sum(calls.values()) == 1:
                raise ConnectionResetError("fixture connection reset")
            if turn == 1:
                content = json.dumps({"command": command})
            elif turn == 2:
                assert "repair marker" in data["feedback"]["stderr"]
                content = json.dumps({"command": "sed -i '1d' build.py && python build.py"})
            elif turn == 3:
                assert set(data["feedback"]["present_files"]) == set(validation.ENTRY[2])
                content, finish = '{"command":"i', "length"
            elif turn < validation.TRIAL_TURNS:
                content = json.dumps({"command": "test -s build.py"})
            else:
                assert data["actions_remaining_including_this"] == 1
                content = json.dumps({"submit": True})
        return BytesIO(json.dumps({"usage": {"prompt_tokens": 100, "completion_tokens": 100},
                                   "choices": [{"message": {"content": content}, "finish_reason": finish}]}).encode())

    root = Path.cwd().resolve()
    if interrupt:
        with pytest.raises(ConnectionResetError):
            validation.run(root, transport, fixture=True, destination=tmp_path)
        with pytest.raises(ValueError, match="acknowledgement"):
            validation.run(root, transport, fixture=True, destination=tmp_path)
        assert sum(calls.values()) == 1
    condition = next(iter(validation.schedule([validation.ENTRY[1]], 1)))[1]
    results = validation.run(root, transport, fixture=True, destination=tmp_path,
                             acknowledge=condition if interrupt else None)
    assert len(results) == 4
    assert sum(result["completion"] is True for result in results) == (3 if interrupt else 4)
    assert all(result["outcomes"] for result in results if result["completion"])
    for result in results:
        if result["completion"]:
            trace = json.loads((tmp_path / result["condition"] / "trace.json").read_text(encoding="utf8"))
            assert len(trace) == validation.TRIAL_TURNS
            assert [step["status"] for step in trace[:3]] == ["command", "command", "output_truncated"]
            assert trace[-1]["status"] == "submitted"
    count = sum(calls.values())
    assert validation.run(root, transport, fixture=True, destination=tmp_path) == results
    assert sum(calls.values()) == count
    ledger = Ledger(tmp_path / "ledger.sqlite", validation.BOUND, 0)
    with pytest.raises(BudgetExceeded):
        ledger.reserve("over-budget", validation.BOUND + 1)
