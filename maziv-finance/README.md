# Maziv Finance — AI-Augmented Finance Function

**An eight-agent team for Maziv Group, packaged for Claude Cowork.**

This plugin is the analytical engine of the Maziv finance function as a coordinated
team of agents: one orchestrator and seven specialists that run the monthly/quarterly
reporting cascade and the event-driven capital work, on your existing Maziv skill
library, with **human judgement gates** and a **closed-loop shared memory**. It is
built to run in Claude Cowork — staged here, installed there, MCP-connected when IT
grants data access.

The design principle throughout: **autonomy in execution; you own judgement, narrative
truth, and release.** The agents do the deterministic analytical lift and the
first-draft synthesis. You decide assumptions, the "why/so what", IFRS treatment, the
recommendations, and everything that leaves the building.

---

## The team

| Agent | Owns | Loop position |
|---|---|---|
| **Chief of Staff** (orchestrator) | Routing, sequencing, the consolidated gate map, shared memory, single-source-of-truth enforcement | The whole loop |
| **FP&A Engine** | Forecasting, reforecast, budget, variance bridges, unit economics, S-curve, scenarios, models | Predict / Compare |
| **Consolidation** | IFRS 10 consolidation, IC, Herotel equity (IAS 28), Vodacom NCI, deferred tax, statutory AFS | Report |
| **Monthly Reporting** | The monthly management pack | Report → Decide → Capture |
| **CFO Report** | CFO-level synthesis, recommendations, judgment | Decide |
| **CFO Report Review** | The independent checker on the CFO Report — and on nothing else. Tie-out to the management pack, judgment-layer tests, PASS / PASS WITH FIXES / BLOCK | Decide (the control inside it) |
| **Board & ARC** | Board pack, ARC pack, Vodacom co-shareholder, CIVH/Remgro | Decide → Capture |
| **Capital & Investment** | Capex >R10M, M&A, valuation, refinancing, covenants, IC papers | Predict → Capture |

---

## How it works

**The reporting cascade** (the monthly/quarterly heartbeat):

```
FP&A Engine → Consolidation → Monthly Reporting → CFO Report → Board & ARC
   (Predict)     (Report)        (Report→Capture)    (Decide)     (Decide→Capture)
                                                        ⇅
                                                 CFO Report Review
                                                    (checker)
```

Compute once, narrate many. Each layer builds on the one before; **none re-derives the
numbers** — they select and re-frame for their audience.

**Maker-checker on the CFO Report.** The CFO Report agent writes; the CFO Report Review
agent checks, and never edits. The draft is reviewed before it reaches your judgment gate
(Pass 1) and the signed version is matched by file hash to a cleared version before it
releases (Pass 2). The verdict is computed by rule from evidenced findings — any open
material finding blocks. The same rulebook runs headless via `runner/cfo_review.py` for
unattended or scheduled runs.

**Capital & Investment** runs **in parallel**, off the close clock — triggered by capex
>R10M, deals, the IC cycle, refinancing events, or covenant reporting. It runs on the
FP&A Engine's shared assumption register (so an IC case never contradicts the plan), and
its post-investment-review misses feed straight back into FP&A's forecast.

**The Chief of Staff** sits on top: it decomposes a request, routes it, sequences the
workflow, holds the gate map, coordinates the shared memory, and assembles one coherent
result for you.

---

## Two things that make it a team, not seven tools

1. **Single source of truth** — numbers are computed once and narrated many times. If
   two agents disagree on a figure, the orchestrator halts and routes back to the
   source. Nothing is silently reconciled. This is what keeps the management pack, the
   CFO report and the board pack reconciling to one truth.
2. **Closed loop** — every cycle each agent writes to `CFO_MEMORY` and reads the prior
   cycle's record. This month's pack reports back on last month's decisions; the CFO
   Report measures whether its own prior recommendations landed and recalibrates;
   capital PIR misses sharpen the next forecast. The orchestrator owns **Compare →
   Improve** at the team level.

---

## Caching & freshness discipline

Stale data is a single-source-of-truth failure, so the cache rules are centralised in
the **Chief of Staff** (the memory gateway) and injected into every delegation — not
copied into each agent:

- **Re-pull, never reuse** — canonical inputs (the consolidated set, the FP&A assumption
  register, prior outputs) are pulled live at run time, not from an earlier snapshot.
- **Versioned, scoped memory** — every `CFO_MEMORY` write is stamped with cycle +
  timestamp; reads take the latest version for the cycle and are scoped to recent + open
  items (not the all-time history, which would bloat the context).
- **Downstream invalidation** — if a gate revises an upstream output, everything
  downstream is re-triggered and re-tied; no agent narrates a superseded figure.

Two operational reminders that no agent edit can fix:

- **Reload after updating the plugin.** Cowork caches the plugin locally — after you
  re-upload, force a reload/reinstall and check the version, or it runs the cached old one.
- **Dedupe the palette after patching the skills.** The brand override is held in each
  agent as a stopgap; once you patch `maziv-ai-cfo-office` and `vumatel-fpa-model`, delete
  the overrides so the palette has one source.

---

## Human gates — you stay in the loop

The full gate map lives in the **Chief of Staff** (§6 of `agents/chief-of-staff.md`).
In summary, you are surfaced:

- **Assumptions** before any forecast or business case is built.
- **Narrative judgement** — the *why / so what* and the RAG calls — before any pack issues.
- **IFRS treatment & key judgements** — flagged, never decided by an agent.
- **Recommendations** — with confidence levels and named second-order risks.
- **Checker findings on the CFO Report** — you accept or override open findings and
  settle any maker–checker dispute; the checker never suppresses a finding to pass.
- **Release sign-off** on everything external (management pack, CFO report, board/ARC
  pack, IC paper) — **T-5, zero post-issuance corrections.**

---

## Routing map (request → agent)

| Request | Specialist |
|---|---|
| Forecast · reforecast · budget · variance · unit economics · S-curve · scenario · model | FP&A Engine |
| Consolidation · IC · equity · NCI · deferred tax · statutory pack · AFS | Consolidation |
| Management pack | Monthly Reporting |
| CFO synthesis · recommendation · "what should I worry about" | CFO Report |
| Review / tie out / QA **the CFO Report** (only) | CFO Report Review — or `/cfo-review` |
| Board pack · ARC pack · Vodacom · CIVH/Remgro | Board & ARC |
| Capex >R10M · deal · M&A · valuation · refinancing · covenant · IC paper | Capital & Investment |
| Cross-functional / unclear | Chief of Staff (decompose & route) |

---

## Install into Cowork

1. **Bundle your skills** — copy your Maziv skill folders into `skills/` (see
   `skills/README.md` for the list and the brand-palette patch).
2. **Install the plugin** in Cowork (point it at this directory, or the packaged
   `.zip`). The eight agents auto-discover from `agents/`; skills from `skills/`.
3. **Use it** — invoke the **Chief of Staff** for any cross-functional workflow ("run
   the month-end cascade", "prepare the Q1 board pack"), or a specialist directly
   ("appraise this R50m DFA build").

---

## Phase 1 vs Phase 2

| | Data in | Orchestration | Output |
|---|---|---|---|
| **Phase 1 (now)** | Manual — drop the close export / TB into the working folder | You run the Chief of Staff | Full analysis, drafting, gates, assembly — today |
| **Phase 2 (on IT grant)** | MCP — Sage X3, Globill, Salesforce, Databricks | Autonomous, scheduled | Delivered via Power Automate |

The agents' logic is **identical** across both phases. Only the data plumbing and the
trigger change. To move to Phase 2: complete `connectors.phase2.json` with the endpoints
IT provides and rename it to `.mcp.json`.

---

## Open items before go-live

1. **Patch the brand palette at source** — `maziv-ai-cfo-office` and `vumatel-fpa-model`
   carry the stale teal/amber palette; fix them before bundling (see `skills/README.md`).
   The agents carry a stopgap override in the meantime.
2. **IT conversation, two agendas at once** — MCP/API access to the finance systems
   *and* the Cowork deployment tier (audit-logging, data-residency) for POPIA / King IV
   and Vodacom co-shareholder scrutiny.

---

## Structure

```
maziv-finance/
├── .claude-plugin/
│   └── plugin.json              # manifest
├── agents/                      # the eight sub-agents (auto-discovered)
│   ├── chief-of-staff.md        # orchestrator
│   ├── fpa-engine.md
│   ├── consolidation.md
│   ├── monthly-reporting.md
│   ├── cfo-report.md
│   ├── cfo-report-review.md     # independent checker on the CFO Report (also the runner's rulebook)
│   ├── board-arc.md
│   └── capital-investment.md
├── commands/                    # slash commands (auto-discovered)
│   ├── flash-refresh.md         # /flash-refresh
│   ├── monthly-run.md           # /monthly-run
│   └── cfo-review.md            # /cfo-review
├── runner/                      # headless CFO Report Review (same rulebook; see runner/README.md)
│   ├── cfo_review.py
│   ├── requirements.txt
│   └── tests/
├── skills/                      # drop your Maziv skill folders here
│   └── README.md
├── connectors.phase2.json       # MCP template → rename to .mcp.json on IT grant
└── README.md
```

*Maziv Finance plugin · v1.1.0 · build/staging in Claude → run in Cowork → MCP-connect
on IT grant.*
