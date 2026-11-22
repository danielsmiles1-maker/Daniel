"""Tests for the CFO Report Review runner. No API key needed — the model is mocked.

Run from maziv-finance/runner:  python -m pytest -q
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cfo_review as cr  # noqa: E402

FIX = Path(__file__).parent / "fixtures"
REPORT = FIX / "cfo_report_SYNTHETIC_defective.md"
PACK = FIX / "mgmt_pack_SYNTHETIC.md"


def _doc(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return cr.extract(p)


# ---------------------------------------------------------------- cycle-ID

@pytest.mark.parametrize("period,cycle", [
    ("2026-05", "FY27-P02"),      # the plugin's reference example
    ("2026-11", "FY27-P08"),
    ("2027-03", "FY27-P12"),      # year-end
    ("2027-04", "FY28-P01"),      # first period of the new year
])
def test_cycle_from_period(period, cycle):
    assert cr.cycle_from_period(period) == cycle


# ---------------------------------------------------------------- figure tie-out

def _found(tmp_path, report_text, pack_text):
    report, pack = _doc(tmp_path, "r.md", report_text), _doc(tmp_path, "p.md", pack_text)
    figs = cr.figures_in(report)
    cr.mark_found(figs, cr.pack_pool(pack))
    return {f.raw: f.found_in_pack for f in figs}


def test_rounding_across_units_ties(tmp_path):
    # R6.76bn in the report vs 6 760.4 (Rm) in a pack table: same number, different scale.
    assert _found(tmp_path, "Revenue of R6.76bn.", "Revenue (Rm) | 6 760.4")["R6.76bn"]


def test_transposed_figure_is_not_found(tmp_path):
    found = _found(tmp_path, "EBITDA of R412.3m at a 68.8% margin.", "EBITDA (Rm) | 421.3 | margin 68.8%")
    assert found["R412.3m"] is False
    assert found["68.8%"] is True


def test_more_precision_than_the_pack_is_not_a_tie(tmp_path):
    # The report may not claim precision the pack does not carry.
    assert _found(tmp_path, "Revenue of R6,760.9m.", "Revenue R6.76bn")["R6,760.9m"] is False


def test_spreadsheet_fraction_matches_percentage(tmp_path):
    assert _found(tmp_path, "Churn of 6.3%.", "churn | 0.063")["6.3%"]


def test_pdf_table_columns_run_together(tmp_path):
    # "6 450 310" is 6 450 and 310 once the column rule is lost; neither may read as missing.
    found = _found(tmp_path, "Revenue R6 450m and capex R310m.", "Revenue capex 6 450 310")
    assert found["R6 450m"] and found["R310m"]


def test_years_and_cycle_ids_are_not_figures(tmp_path):
    report = _doc(tmp_path, "r.md", "FY27-P08, refreshed 2026-12-04, in 2026.")
    assert cr.figures_in(report) == []


# ---------------------------------------------------------------- deterministic checks

def test_fixture_prechecks():
    report = cr.extract(REPORT)
    found = {(f["check_id"], f["severity"]) for f in cr.deterministic_checks(report, "FY27-P08")}
    assert ("N5", "operational") in found          # "going forward"
    assert ("C2", "operational") in found          # no feeds tag, no confidentiality footer
    assert not any(c == "A6" for c, _ in found)    # stamped for the right cycle


def test_wrong_cycle_stamp_is_material():
    report = cr.extract(REPORT)
    a6 = [f for f in cr.deterministic_checks(report, "FY27-P09") if f["check_id"] == "A6"]
    assert a6 and a6[0]["severity"] == "material" and a6[0]["category"] == "stale_input"


def test_popia_patterns_are_flagged_without_reproducing_the_data(tmp_path):
    base = "800101500908"                                      # synthetic: date-valid, checksum computed below
    sa_id = next(base + str(d) for d in range(10) if cr._luhn_ok(base + str(d)))
    report = _doc(tmp_path, "r.md", f"Subscriber {sa_id} at someone@example.com, FY27-P08.")
    c1 = [f for f in cr.deterministic_checks(report, "FY27-P08") if f["check_id"] == "C1"]
    assert {f["severity"] for f in c1} == {"material", "operational"}
    assert sa_id not in json.dumps(c1) and "someone@example.com" not in json.dumps(c1)


def test_thirteen_digits_that_are_not_an_id_do_not_fire(tmp_path):
    report = _doc(tmp_path, "r.md", "Reference 1234567890123, FY27-P08.")
    assert not [f for f in cr.deterministic_checks(report, "FY27-P08") if f["severity"] == "material"]


# ---------------------------------------------------------------- verdict rule (rulebook §11)

def _f(severity, status="open"):
    return {"severity": severity, "status": status}


@pytest.mark.parametrize("findings,not_run,verdict", [
    ([], [], "PASS"),
    ([_f("note")], [], "PASS"),
    ([_f("operational")], [], "PASS WITH FIXES"),
    ([_f("operational"), _f("material")], [], "BLOCK"),
    ([_f("material", "acknowledged")], [], "PASS"),            # Daniel accepted it
    ([_f("material", "resolved")], [], "PASS"),
    ([_f("material", "disputed")], [], "BLOCK"),               # a dispute does not close a finding
    ([], ["L1 — no CFO_MEMORY"], "PASS WITH FIXES"),           # a partial review never returns a clean PASS
])
def test_verdict_rule(findings, not_run, verdict):
    assert cr.verdict_of(findings, not_run) == verdict


# ---------------------------------------------------------------- end to end (model mocked)

def _model_out(**over):
    out = {
        "scope": {"is_cfo_report": True, "reason": "Verdict-first synthesis with recommendations."},
        "pack_reference": {"consistent": True, "detail": ""},
        "findings": [
            {"check_id": "T1", "severity": "material", "category": "reconciliation",
             "item": "Group EBITDA misstated in headline call", "location": "§ Headline call",
             "report_quote": "EBITDA of R412.3m", "observed": "R412.3m", "expected": "R421.3m",
             "pack_ref": "Mgmt pack §A, Group EBITDA (Rm, IFRS)", "fix": "Correct to the pack figure.",
             "route_to": "maker"},
            {"check_id": "T6", "severity": "material", "category": "reconciliation",
             "item": "DFA revenue shortfall omitted", "location": "document-wide", "report_quote": "",
             "observed": "No mention of DFA", "expected": "DFA −5.4% / −R12.3m, 🔴, third month",
             "pack_ref": "Mgmt pack §B", "fix": "Feature it or dismiss it with a reason.", "route_to": "maker"},
            {"check_id": "R5", "severity": "operational", "category": "judgement",
             "item": "Recommendation 1 has no 'How we'd know'", "location": "§ Recommendation 1",
             "report_quote": "this sentence is not in the report at all", "observed": "Four of five parts",
             "expected": "Leading indicator, threshold, 90-day window", "pack_ref": "",
             "fix": "Add the indicator.", "route_to": "maker"},
        ],
        "tie_out": [{"figure": "R612.4m", "location": "§ Headline call", "pack_ref": "§A Group revenue",
                     "status": "tied", "note": ""},
                    {"figure": "R412.3m", "location": "§ Headline call", "pack_ref": "§A Group EBITDA",
                     "status": "mismatch", "note": "pack shows 421.3"}],
        "challenge_questions": [{"question": "Why is DFA not in this report?", "asked_by": "Group CFO",
                                 "exposure": "Third month below forecast."}],
        "coverage": {"recommendations_reviewed": 1, "checks_not_run": []},
        "summary": "Headline EBITDA does not tie and the DFA shortfall is missing.",
    }
    out.update(over)
    return out


def _run(tmp_path, monkeypatch, model_out, report=REPORT, extra=()):
    captured = {}

    def fake_call(request, model, effort):
        captured.update(request=request, model=model, effort=effort)
        return model_out, {"served_by": model, "input_tokens": 1, "output_tokens": 1,
                           "cache_read_input_tokens": 0, "request_id": "req_test"}

    monkeypatch.setattr(cr, "call_model", fake_call)
    code = cr.main(["review", "--report", str(report), "--pack", str(PACK), "--cycle", "FY27-P08",
                    "--out", str(tmp_path), *extra])
    out_dir = tmp_path / "FY27-P08"
    records = sorted(out_dir.glob("cfo-report-review_*.json")) if out_dir.exists() else []
    return code, (json.loads(records[-1].read_text()) if records else None), records, captured


def test_full_review_blocks_and_writes_the_contract(tmp_path, monkeypatch):
    memory = tmp_path / "mem.json"
    memory.write_text(json.dumps([{"cycle_id": "FY27-P08", "version": 3, "key": "k", "value": 1},
                                  {"cycle_id": "FY27-P07", "version": 9, "key": "k", "value": 1}]))
    code, rec, files, captured = _run(tmp_path / "f", monkeypatch, _model_out(), extra=("--memory", str(memory)))
    assert code == cr.EXIT_BLOCK
    rv = rec["review"]
    assert rv["verdict"] == "BLOCK" and rv["counts_open"]["material"] == 2
    # Orchestrator §11 roll-up shape at the top level.
    for key in ("cycle_id", "run_id", "timestamp", "agent", "severity", "category", "item",
                "observed", "expected", "status", "resolution", "owner"):
        assert key in rec
    assert rec["agent"] == "CFO Report Review" and rec["severity"] == "material"
    assert rv["stamp"]["memory_version_read"] == 3                 # highest version for THIS cycle
    assert rv["stamp"]["report_sha256"] == cr.extract(REPORT).sha256
    # Quote verification: real quote located, fabricated quote flagged, absence left as n/a.
    by_check = {f["check_id"]: f for f in rv["findings"] if f["source"] == "reviewer"}
    assert by_check["T1"]["evidence_verified"] is True
    assert by_check["R5"]["evidence_verified"] is False
    assert by_check["T6"]["evidence_verified"] is None
    # Deterministic and reviewer findings are merged; material sorts first.
    assert {f["source"] for f in rv["findings"]} == {"deterministic", "reviewer"}
    assert rv["findings"][0]["severity"] == "material" and rv["findings"][0]["id"] == "F01"
    memo = files[-1].with_suffix(".md").read_text()
    assert "BLOCK 🔴" in memo and "quote not located" in memo and "## Tie-out" in memo
    # The rulebook is the system prompt; the candidate reaches the model; pack+memory are cached.
    req = captured["request"]
    assert "§10 — The rulebook" in req["system"] and "tools:" not in req["system"][:200]
    assert captured["model"] == cr.MODEL and captured["effort"] == "high"
    blocks = req["messages"][0]["content"]
    assert sum("cache_control" in b for b in blocks) == 1
    assert "R412.3m" in blocks[-1]["text"]


def test_no_memory_caps_the_verdict(tmp_path, monkeypatch):
    clean = _model_out(findings=[], tie_out=[], challenge_questions=[])
    clean_report = tmp_path / "clean.md"
    clean_report.write_text(
        "# CFO Report FY27-P08\nVersion: v1 · Source: management pack v2 · Refresh date: 2026-12-04 · "
        "feeds: Board & ARC · Confidential\nGroup revenue of R612.4m.\n", encoding="utf-8")
    code, rec, _, _ = _run(tmp_path / "f", monkeypatch, clean, report=clean_report)
    assert code == cr.EXIT_FIXES and rec["review"]["verdict"] == "PASS WITH FIXES"
    assert any("CFO_MEMORY" in c for c in rec["review"]["coverage"]["checks_not_run"])


def test_scope_lock_refuses_other_documents(tmp_path, monkeypatch):
    other = _model_out(scope={"is_cfo_report": False, "reason": "This is a Board pack."}, findings=[])
    code, rec, files, _ = _run(tmp_path, monkeypatch, other)
    assert code == cr.EXIT_SCOPE and not files                      # refused: no review record written


def test_inconsistent_pack_halts(tmp_path, monkeypatch):
    bad = _model_out(pack_reference={"consistent": False, "detail": "§A and §B disagree on revenue."})
    code, _, files, _ = _run(tmp_path, monkeypatch, bad)
    assert code == cr.EXIT_SCOPE and not files


def test_accept_then_release_check(tmp_path, monkeypatch):
    memory = tmp_path / "mem.json"
    memory.write_text(json.dumps({"cycle_id": "FY27-P08", "version": 1}))
    out = tmp_path / "f"
    _, rec, files, _ = _run(out, monkeypatch, _model_out(), extra=("--memory", str(memory)))
    ids = ",".join(f["id"] for f in rec["review"]["findings"])

    # Not cleared while findings are open.
    assert cr.main(["release-check", "--report", str(REPORT), "--cycle", "FY27-P08", "--out", str(out)]) == cr.EXIT_BLOCK
    # Daniel accepts everything -> verdict recomputed, decision on the record.
    assert cr.main(["accept", "--record", str(files[-1]), "--ids", ids, "--reason", "test"]) == cr.EXIT_PASS
    after = json.loads(files[-1].read_text())["review"]
    assert after["verdict"] == "PASS" and after["acceptance_log"][0]["by"] == "Daniel Smiles"
    assert all(f["status"] == "acknowledged" for f in after["findings"])
    # Same bytes -> cleared. One changed character -> not cleared.
    assert cr.main(["release-check", "--report", str(REPORT), "--cycle", "FY27-P08", "--out", str(out)]) == cr.EXIT_PASS
    edited = tmp_path / "edited.md"
    edited.write_text(REPORT.read_text().replace("R612.4m", "R612.5m"))
    assert cr.main(["release-check", "--report", str(edited), "--cycle", "FY27-P08", "--out", str(out)]) == cr.EXIT_BLOCK


def test_precheck_only_makes_no_api_call_and_no_verdict(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "call_model", lambda *a, **k: pytest.fail("precheck-only must not call the model"))
    code = cr.main(["review", "--report", str(REPORT), "--pack", str(PACK), "--period", "2026-11",
                    "--out", str(tmp_path), "--precheck-only"])
    assert code == cr.EXIT_PASS
    rec = json.loads(next((tmp_path / "FY27-P08").glob("*.precheck.json")).read_text())
    assert rec["review"]["verdict"] == "PRECHECK ONLY"
    assert [c["figure"] for c in rec["review"]["not_found_in_pack"]] == ["R412.3m"]
    # A precheck is never a clearance.
    assert cr.main(["release-check", "--report", str(REPORT), "--cycle", "FY27-P08", "--out", str(tmp_path)]) == cr.EXIT_BLOCK


def test_bad_inputs_exit_with_error(tmp_path, capsys):
    assert cr.main(["review", "--report", str(tmp_path / "nope.pdf"), "--pack", str(PACK), "--cycle", "FY27-P08"]) == cr.EXIT_ERROR
    assert cr.main(["review", "--report", str(REPORT), "--pack", str(REPORT), "--cycle", "FY27-P08"]) == cr.EXIT_ERROR
    assert cr.main(["review", "--report", str(REPORT), "--pack", str(PACK), "--cycle", "FY27-P13"]) == cr.EXIT_ERROR


# ---------------------------------------------------------------- wire shape (SDK, HTTP mocked)

def test_request_wire_shape(monkeypatch):
    """Drive the real SDK call against a fake HTTP transport and inspect what would be sent."""
    anthropic = pytest.importorskip("anthropic")
    httpx2 = pytest.importorskip("httpx2")
    sent = {}
    answer = json.dumps(_model_out(findings=[]))
    events = [
        ("message_start", {"type": "message_start", "message": {
            "id": "msg_1", "type": "message", "role": "assistant", "model": cr.MODEL, "content": [],
            "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 0}}}),
        ("content_block_start", {"type": "content_block_start", "index": 0,
                                 "content_block": {"type": "text", "text": ""}}),
        ("content_block_delta", {"type": "content_block_delta", "index": 0,
                                 "delta": {"type": "text_delta", "text": answer}}),
        ("content_block_stop", {"type": "content_block_stop", "index": 0}),
        ("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                           "usage": {"output_tokens": 20}}),
        ("message_stop", {"type": "message_stop"}),
    ]
    body = "".join(f"event: {name}\ndata: {json.dumps(data)}\n\n" for name, data in events)

    def handler(request):
        sent["headers"], sent["body"] = request.headers, json.loads(request.content)
        return httpx2.Response(200, headers={"content-type": "text/event-stream"}, content=body.encode())

    real = anthropic.Anthropic
    monkeypatch.setattr(anthropic, "Anthropic", lambda: real(
        api_key="test", max_retries=0,
        http_client=anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(handler))))

    report, pack = cr.extract(REPORT), cr.extract(PACK)
    rulebook, _ = cr.load_rulebook(cr.DEFAULT_RULEBOOK)
    data, usage = cr.call_model(cr.build_request(rulebook, report, pack, "", {"cycle_id": "FY27-P08"}), cr.MODEL, cr.EFFORT)

    b = sent["body"]
    assert data["scope"]["is_cfo_report"] is True and usage["served_by"] == cr.MODEL
    assert b["model"] == "claude-opus-5-5" and b["stream"] is True and b["max_tokens"] == 64000
    assert b["fallbacks"] == "default" and cr.FALLBACK_BETA in sent["headers"]["anthropic-beta"]
    assert b["thinking"] == {"type": "adaptive"}
    assert b["output_config"]["effort"] == "high"
    assert b["output_config"]["format"]["type"] == "json_schema"
    assert b["output_config"]["format"]["schema"]["additionalProperties"] is False
