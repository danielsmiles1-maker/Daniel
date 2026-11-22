# CFO Report Review — headless runner

The same checker as the `cfo-report-review` plugin agent, runnable without Cowork: from a
terminal, a scheduler, or a Power Automate step. It loads `../agents/cfo-report-review.md`
as its rulebook at run time, so there is one review standard and no second copy to drift.

It reviews the CFO Report and nothing else. Hand it a Board pack and it exits 3.

## Setup

```bash
cd maziv-finance/runner
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # or `ant auth login`
```

## Use

```bash
# Pass 1 — full review, before Daniel's judgment gate
python cfo_review.py review \
  --report ../outputs/FY27-P08/CFO_Report_Nov26_v1.pdf \
  --pack   ../outputs/FY27-P08/Management_Pack_Nov26_v2.pdf \
  --memory ../memory/FY27-P08 --memory ../memory/FY27-P07 \
  --cycle  FY27-P08 --out ../findings

# Daniel accepts open findings at his gate (recorded with his reason; verdict recomputed)
python cfo_review.py accept --record ../findings/FY27-P08/cfo-report-review_<run>.json \
  --ids F04,F07 --reason "Timing claim confirmed with DFA FD; reversal in P10"

# Pass 2 — release check on the version that will actually issue
python cfo_review.py release-check --report ../outputs/FY27-P08/CFO_Report_Nov26_v1.pdf \
  --cycle FY27-P08 --out ../findings

# Deterministic layer only — no API call, no cost (the plugin agent calls this as its pre-check)
python cfo_review.py review --report R --pack P --period 2026-11 --precheck-only
```

Outputs land in `findings/{cycle}/` as `cfo-report-review_{run_id}.json` (orchestrator §11
finding shape, extended) and `.md` (the review memo).

| Exit | Meaning |
|---|---|
| 0 | PASS · cleared · precheck completed |
| 1 | PASS WITH FIXES |
| 2 | BLOCK · not cleared for release |
| 3 | Out of scope (not the CFO Report), or halted because the management pack is not a sound reference |
| 4 | Error — bad input, API failure, model declined, output cut off |

## What is checked in code, and what is judgment

| In code — deterministic, repeatable | In the model — against the rulebook |
|---|---|
| SHA-256 stamp of report and pack; review round | Scope lock (is this the CFO Report?) |
| Banned phrases (N5); required tags (C2) | Tie-out to the right metric, period and basis (T1–T6) |
| Cycle stamp matches the run (A6) | Artefact and basis sweep (A1–A5) |
| POPIA patterns — SA ID checksum, email, phone (C1) | Materiality, narrative, RAG, spin (M, N) |
| Figure inventory; values found nowhere in the pack | Recommendations, confidence, closed loop (R, L) |
| Every finding's quote located in the report | Cold-read challenge questions (Q1) |
| **The verdict** — computed from findings by §11 | |
| Release clearance by hash | |

The verdict is never the model's opinion. Any open material finding blocks; the model
cannot return a clean result over one, and cannot fail a report without an evidenced
finding.

## Known limitations

- **The figure inventory proves absence, not correctness.** "Found in pack" means the
  value exists somewhere in the pack at some scale — a coincidental match is possible.
  "Not found" is the strong signal: no such value anywhere, so the figure is derived or
  unsupported. Tying each figure to the right line is the reviewer's job (T1).
- **Charts and images are only seen in PDFs.** PPTX, DOCX and HTML go in as extracted
  text; a number that exists only inside a chart image is invisible. Export to PDF for a
  full-fidelity review.
- **Scanned PDFs** have no text layer; the runner stops rather than review a blank.
- **Inventory covers** ZAR amounts, percentages / pp / bps, unit-labelled counts
  (subscribers, homes, sites, km) and table-style numbers of three or more significant
  digits. Other quantities rely on the reviewer.
- **Model judgment is not deterministic.** Two runs on the same file can word findings
  differently or differ at the margin on operational items. Deterministic checks, hashes
  and the verdict rule do not vary.
- **No silent truncation.** A PDF over 30 MB or a memory read over 300k characters stops
  the run with an instruction to split or scope it.
- **Review rounds are counted from the files in `findings/{cycle}/`.** Delete a record
  and the count resets.

## Data handling

The report, the pack and the memory excerpt are sent to the Claude API. That is
unpublished group financial information: run this on the API arrangement IT has cleared
for it (retention, residency, audit logging) — the same conversation as the plugin's
Cowork deployment tier. The runner sends no subscriber-level data of its own and does
not copy personal identifiers it detects into its findings.

## Configuration

`--model` (default `claude-opus-5-5`) and `--effort` (default `high`). The request opts
in to server-side fallback, so a safety-classifier decline re-runs on the recommended
fallback model inside the same call; the model that actually served the review is
recorded in the stamp.

## Tests

```bash
python -m pytest -q        # 30 tests, no API key needed
```

Fixtures in `tests/fixtures/` are synthetic and say so; they contain no Maziv figures.
