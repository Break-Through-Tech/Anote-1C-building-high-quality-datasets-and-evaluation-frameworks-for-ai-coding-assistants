"""Run the complete pilot against pinned assets and injected API fixtures."""
from collections import Counter
import io
import json
import os
from pathlib import Path

import pytest

from research.api import GENERATOR
from research.grading import CONTROLS, compare_order
from research.run_pilot import JOB_FILES, estimate, run

CACHE = Path(".benchmark-cache")


def test_seeded_pair_positions():
    positions = {compare_order("w1_t2", 1, check, control)["A"]
                 for check in ("W1-T2-AQ-01", "W1-T2-P-01") for control in CONTROLS}
    assert "structured" in positions and len(positions) > 1
    for control in CONTROLS:
        a = compare_order("w1_t2", 1, "W1-T2-AQ-01", control)
        b = compare_order("w1_t2", 1, "W1-T2-P-01", control)
        assert a["A"] == b["B"] and a["B"] == b["A"]
    assert compare_order("w1_t2", 1, "W1-T2-AQ-01", "raw") == compare_order(
        "w1_t2", 1, "W1-T2-AQ-01", "raw")


def terminal_fixture():
    octet = r"(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])"
    ip = rf"(?<![A-Za-z0-9])(?:{octet}\.){{3}}{octet}(?![A-Za-z0-9])"
    year = r"[0-9]{4}-"
    day = r"(?:(?:0[13578]|1[02])-(?:0[1-9]|[12][0-9]|3[01])|(?:0[469]|11)-(?:0[1-9]|[12][0-9]|30)|02-(?:0[1-9]|[12][0-9]))"
    date = rf"(?<![A-Za-z0-9]){year}{day}(?![A-Za-z0-9])"
    return rf"^(?=[^\n]*{ip})[^\n]*?({date})(?![^\n]*{date})"


@pytest.mark.skipif(os.environ.get("ANOTE_TEST_PILOT") != "1", reason="requires pinned assets and Docker")
@pytest.mark.parametrize("calibration", [False, True])
def test_full_pilot_without_paid_requests(tmp_path, calibration):
    import tiktoken

    encode = tiktoken.get_encoding("o200k_base").encode_ordinary
    calls = Counter()
    pair_attempts = []

    def send(request, timeout):
        data = json.loads(request.data)
        assert data["service_tier"] == "default"
        messages = data["messages"]
        system, user = (message["content"] for message in messages)
        if data["model"] == GENERATOR:
            assert "RUBRICS.json" not in system
            assert "submissions/" not in system
            assert "solution/" not in system
            assert "tests/" not in system
            assert "score_1_criteria" not in system + user
            if "inspection pass" in system:
                calls["inspect"] += 1
                output = (
                    "from pathlib import Path\nimport os\n"
                    "assert not os.getenv('OPENAI_API_KEY')\n"
                    "assert not Path('/tests').exists()\n"
                    "assert not Path('/solution').exists()\n"
                    "paths = list(Path('/inputs').rglob('*'))\n"
                    "assert all('submissions' not in p.parts and 'grader' not in p.parts for p in paths)\n"
                    "assert not any(p.name == 'RUBRICS.json' for p in paths)\n"
                    "print('inputs visible', len(paths))\n"
                )
            else:
                correction = "one allowed corrective turn" in system
                calls["correct" if correction else "produce"] += 1
                assert data["max_completion_tokens"] == (8000 if calibration else 5500)
                if correction:
                    assert "fixture_runtime_error" in system
                    assert "official pytest" not in system
                if "/app " in system:
                    assert "skipped_no_inputs" in system
                    output = f"from pathlib import Path\nPath('/app/regex.txt').write_text({terminal_fixture()!r})\n"
                else:
                    assert "inputs visible" in system
                    names = JOB_FILES if "inventory_analysis.xlsx" in system else ("market_model.xlsx",)
                    output = (
                        "from openpyxl import Workbook\nfrom docx import Document\n"
                        f"for name in {names!r}:\n"
                        "    if name.endswith('.xlsx'):\n"
                        "        book = Workbook()\n"
                        "        book.active.title = 'Evidence'\n"
                        "        book.active.append(['MOCK evidence', '=1+1'])\n"
                        "        book.active['B1'].number_format = '0.00'\n"
                        "        book.save('/work/' + name)\n"
                        "    else:\n"
                        "        doc = Document()\n"
                        "        doc.add_paragraph('MOCK evidence')\n"
                        "        doc.save('/work/' + name)\n"
                    )
                if calibration and not correction and calls["produce"] in {1, 3, 4}:
                    output = "raise NameError('fixture_runtime_error')"
        elif "anonymous submissions" in system:
            calls["pair"] += 1
            pair = json.loads(user)
            assert set(pair) == {"task", "comparison", "A_preferred_if", "B_preferred_if", "A", "B"}
            assert "MOCK evidence" in str(pair["A"]) and "MOCK evidence" in str(pair["B"])
            pair_attempts.append(pair)
            output = "invalid JSON" if len(pair_attempts) == 1 else json.dumps(
                {"winner": "A", "evidence": "Mock comparison"}
            )
        elif "Score" in system or "criterion independently" in system:
            calls["job"] += 1
            judge = json.loads(user)
            assert set(judge) == {"original_task", "criteria", "deliverables"}
            assert "MOCK evidence" in str(judge["deliverables"])
            output = json.dumps({"outcomes": [{"id": item["id"], "pass": True,
                                               "evidence": "Mock grade"} for item in judge["criteria"]]})
        else:
            calls["aa"] += 1
            data_for_judge = json.loads(user)
            assert len(data_for_judge["binary_checks"]) == 12
            assert "MOCK evidence" in str(data_for_judge["deliverable"])
            output = json.dumps({"outcomes": [{"id": item["check_id"], "pass": True,
                                               "evidence": "Mock binary judgment"}
                                              for item in data_for_judge["binary_checks"]]})
        envelope = {"model": data["model"], "id": "mock-response",
                    "usage": {"prompt_tokens": len(encode(system + user)),
                              "completion_tokens": len(encode(output))},
                    "choices": [{"finish_reason": "stop", "message": {"content": output}}]}
        return io.BytesIO(json.dumps(envelope).encode())

    cap = round(estimate(calibration)["worst_case_usd"] * 1_000_000)
    records, pairs = run(CACHE, tmp_path, cap, encode, send=send, credential="fixture",
                         mocked=True, calibration=calibration)
    expected = {"inspect": 8, "produce": 12, "job": 4, "aa": 4, "pair": 6}
    if calibration:
        expected["correct"] = 3
        changed = [row for row in records if row["initial"]["corrective_turn"]]
        assert len(changed) == 3
        assert all(not row["initial"]["completion"] and row["completion"] for row in changed)
        assert all(len(row["corrective_model_calls"]) == 1 for row in changed)
    assert calls == expected
    assert len(records) == 12 and len(pairs) == 6
    assert all(row["completion"] for row in records), [
        row["completion_details"] for row in records if not row["completion"]
    ]
    assert sum(len(row["artifacts"]) for row in records) == 20
    assert sum(len(row["outcomes"]) for row in records) == 172
    assert all(row["evidence"] == "mock" for row in records)
    assert {row["structured_outcome"] for row in pairs} == {"win", "loss", "unscored"}
    assert sum(row["structured_outcome"] == "unscored" for row in pairs) == 1
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["actual_api_spend_usd"] == 0
    review = json.loads((tmp_path / "human-review" / "review.json").read_text(encoding="utf-8"))
    assert len(review["sample"]) == (8 if calibration else 5)
    assert all("condition" not in entry for entry in review["sample"])
    before = calls.copy()
    replay, replay_pairs = run(CACHE, tmp_path, cap, encode, send=send, credential="fixture",
                               mocked=True, calibration=calibration)
    assert (replay, replay_pairs) == (records, pairs)
    assert calls == before
