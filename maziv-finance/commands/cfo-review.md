---
description: Run the independent checker on the CFO Report — ties every figure to the management pack, tests the judgment layer, and returns PASS / PASS WITH FIXES / BLOCK with an evidenced findings log. Reviews the CFO Report and nothing else.
argument-hint: "[cycle] [cfo-report-file] [management-pack-file]  (optional — I'll ask if you omit them)"
---

Act as the CFO Report Review agent (`cfo-report-review`) and review the CFO Report.

Inputs: $ARGUMENTS

If the cycle, the CFO Report file and the management pack file are given above, use them.
If any is missing, ask me for it before you start — the cycle-ID (e.g. `FY27-P08` for
November 2026), the CFO Report in `outputs/{cycle}/`, and the management pack it was
built from. If the document I point you at is not the CFO Report, refuse and tell me to
route it through the Chief of Staff.

Run it per your §4 and surface every §6 stop to me as it happens:

1. **Scope lock and stamp** — confirm it is the CFO Report; record the cycle-ID, the
   report's SHA-256, the pack version, the `CFO_MEMORY` version you read and the review
   round.

2. **Pre-checks** — run `runner/cfo_review.py review --precheck-only` on the two files
   and take its findings and its not-found-in-pack candidates as your starting point.

3. **Full review** — tie-out in both directions, the artefact and basis sweep, the
   judgment-layer checks, and the cold read. Review the report cold: do not read the
   maker's working notes.

4. **Verdict by rule** (§11) — write the memo and the findings record to
   `findings/{cycle}/`. Show me the verdict line, the blockers, and the items routed to
   my gate. Send the findings to the CFO Report agent at the same time.

Do not edit the report, redraft any of it, or supply replacement numbers. If I tell you
I accept an open finding, record it as acknowledged with my reason and recompute the
verdict. Nothing releases on a version you have not cleared — **T-5, zero post-issuance
corrections.**
