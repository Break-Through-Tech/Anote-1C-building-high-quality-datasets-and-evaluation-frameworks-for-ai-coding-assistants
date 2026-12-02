import io
import json
import os
from urllib.error import HTTPError

import pytest

from research.analyze import mcnemar, summarize
from research.api import GENERATOR, JUDGE, blind_job_messages, briefcase_binary_messages, request, usage_cost, verify_model_access
from research.evidence import artifact_evidence
from research.ledger import BudgetExceeded, Ledger
from research.prompts import CONDITIONS, STRUCTURE, render, schedule
from research.scoring import job_scores, verify
from research.sandbox import execute


def test_prompt_preservation_and_schedule():
    prompt = "Original task.\r\nKeep exact whitespace.  "
    encode = str.split
    assert render(prompt, "raw") == prompt
    for condition in CONDITIONS:
        assert render(prompt, condition, encode).endswith(prompt)
    assert len(encode(render(prompt, "length_matched", encode))) == len(encode(STRUCTURE + prompt))
    ids = ["a", "b", "c"]
    plan = schedule(ids)
    assert plan == schedule(ids[::-1])
    assert len(set(plan)) == 36


def test_ledger_resume_and_uncertainty(tmp_path):
    path = tmp_path / "ledger.sqlite"
    ledger = Ledger(path, limit=100, reserve=10)
    assert ledger.reserve("first", 70) is None
    with pytest.raises(BudgetExceeded):
        ledger.reserve("other", 21)
    with pytest.raises(RuntimeError):
        Ledger(path, 100, 10).reserve("first", 70)
    ledger.settle("first", 25, {"response": True})
    assert Ledger(path, 100, 10).reserve("first", 70) == {"response": True}
    ledger.checkpoint("trial", {"completion": False})
    assert Ledger(path, 100, 10).load("trial") == {"completion": False}


def test_completion_uses_actual_files(tmp_path):
    (tmp_path / "good.csv").write_text("name,score\nA,3\n", encoding="utf-8")
    (tmp_path / "empty.csv").touch()
    (tmp_path / "bad.docx").write_text("not a document", encoding="utf-8")
    complete, outcomes = verify(tmp_path, ["good.csv", "empty.csv", "gone.csv", "bad.docx"])
    assert not complete
    assert outcomes == {"good.csv": "pass", "empty.csv": "empty",
                        "gone.csv": "missing", "bad.docx": "invalid_format"}
    with pytest.raises(ValueError):
        verify(tmp_path, ["../outside.txt"])


def test_blind_job_criterion_and_weights():
    criteria = [{"id": "1.1", "item": 1, "weight": 3}, {"id": "1.2", "item": 1, "weight": 3},
                {"id": "2.1", "item": 2, "weight": 1}]
    outcomes = [{"id": "1.1", "pass": True}, {"id": "1.2", "pass": True}, {"id": "2.1", "pass": False}]
    assert job_scores(criteria, outcomes) == (2 / 3, 0.75)
    with pytest.raises(ValueError):
        job_scores(criteria, outcomes + [outcomes[0]])
    message = json.loads(blind_job_messages("raw task", criteria, {"file.csv": "evidence"})[1]["content"])
    assert set(message) == {"original_task", "criteria", "deliverables"}


def test_mock_api_requires_approval_and_reuses_response(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    ledger = Ledger(tmp_path / "ledger.sqlite", 1_000_000, 10_000)
    calls = []
    def send(call, timeout):
        calls.append(json.loads(call.data))
        return io.BytesIO(b'{"usage":{"prompt_tokens":20,"completion_tokens":10},"choices":[]}')
    messages = [{"role": "user", "content": "test"}]
    with pytest.raises(PermissionError):
        request(ledger, "call", GENERATOR, messages, 64, send=send)
    for _ in range(2):
        assert request(ledger, "call", GENERATOR, messages, 64, approved=True, send=send)["choices"] == []
    assert len(calls) == 1


def test_actual_usage_applies_reported_cached_input_rate():
    usage = {"prompt_tokens": 1000, "completion_tokens": 100,
             "prompt_tokens_details": {"cached_tokens": 400}}
    assert usage_cost(GENERATOR, usage) == 930


def test_pinned_model_access_is_metadata_only(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    checks = []

    def send(call, timeout):
        assert call.get_method() == "GET"
        assert call.get_header("Authorization") == "Bearer fixture"
        model = call.full_url.rsplit("/", 1)[-1]
        checks.append(model)
        return io.BytesIO(json.dumps({"id": model}).encode())

    verify_model_access(send)
    assert checks == [GENERATOR, JUDGE]

    def denied(call, timeout):
        raise HTTPError(call.full_url, 403, "private error body", {}, None)

    with pytest.raises(RuntimeError, match=r"HTTP 403") as error:
        verify_model_access(denied)
    assert "private error body" not in str(error.value)


def test_aa_binary_prompt_uses_artifact_and_rejects_pairwise(tmp_path):
    prompts = tmp_path / "prompts"
    prompts.mkdir()
    (prompts / "judge_system.txt").write_text("Judge evidence", encoding="utf-8")
    (prompts / "judge_user.txt").write_text(
        "{task_markdown} {check_description} {score_1_criteria} {score_0_criteria} "
        "<<<SUBMISSION CONTENT MESSAGES>>>", encoding="utf-8"
    )
    check = {"scoring_type": "binary", "check_description": "net amount",
             "score_1_criteria": "amount shown", "score_0_criteria": "amount absent"}
    messages = briefcase_binary_messages(tmp_path, "original", check, {"workbook": [10]})
    assert messages[1]["content"] == 'original net amount amount shown amount absent {"workbook": [10]}'
    with pytest.raises(ValueError):
        briefcase_binary_messages(tmp_path, "original", {**check, "scoring_type": "pairwise"}, {})


def test_analysis_filters_mock_stage_and_incomplete_pairs():
    rows = [{"benchmark": "job-bench", "task_id": "a", "condition": condition, "trial": 1,
             "completion": condition == "structured", "evidence": "paid", "stage": "pilot"}
            for condition in CONDITIONS]
    assert summarize([{**row, "evidence": "mock"} for row in rows], "pilot", 1) == {}
    assert summarize(rows[:-1], "pilot", 1)["job-bench"]["metrics"] == {}
    assert summarize(rows, "pilot", 1)["job-bench"]["metrics"]["completion"]["comparisons"]["raw"] == {
        "difference": 1
    }
    assert mcnemar([(True, False)] * 5)["p"] == 0.0625


@pytest.mark.skipif(os.environ.get("ANOTE_TEST_DOCKER") != "1", reason="requires the local Docker image")
def test_offline_deliverable_round_trip(tmp_path):
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    (inputs / "fixture.txt").write_text("synthetic evidence", encoding="utf-8")
    script = tmp_path / "candidate.py"
    script.write_text(
        "import os\n"
        "from pathlib import Path\n"
        "from openpyxl import Workbook\n"
        "from docx import Document\n"
        "assert not os.environ.get('OPENAI_API_KEY')\n"
        "assert os.listdir('/inputs') == ['fixture.txt']\n"
        "value = Path('/inputs/fixture.txt').read_text()\n"
        "book = Workbook()\n"
        "book.active.append([value])\n"
        "book.save('/work/sample.xlsx')\n"
        "doc = Document()\n"
        "doc.add_paragraph(value)\n"
        "doc.save('/work/sample.docx')\n",
        encoding="utf-8",
    )
    outputs = tmp_path / "outputs"
    assert execute(script, inputs, outputs, ("sample.xlsx", "sample.docx"))["status"] == "ok"
    assert verify(outputs, ["sample.xlsx", "sample.docx"])[0]
    assert artifact_evidence(outputs / "sample.xlsx")["sheets"]["Sheet"]["cells"]["A1"]["value"] == "synthetic evidence"
    assert artifact_evidence(outputs / "sample.docx")["paragraphs_including_table_cells"] == ["synthetic evidence"]

def test_conditional_deliverable_requires_exactly_one_pdf(tmp_path, monkeypatch):
    from research import scoring

    monkeypatch.setattr(scoring, "inspect_file", lambda path: True)
    names = ("report.xlsx", "notice.pdf", "memo.pdf")
    alternatives = names[1:]
    (tmp_path / names[0]).write_text("fixture")
    assert not scoring.verify(tmp_path, names, alternatives=alternatives)[0]
    for choice in alternatives:
        (tmp_path / choice).write_text("fixture")
        assert scoring.verify(tmp_path, names, alternatives=alternatives)[0]
        (tmp_path / choice).unlink()
    for choice in alternatives:
        (tmp_path / choice).write_text("fixture")
    assert not scoring.verify(tmp_path, names, alternatives=alternatives)[0]
