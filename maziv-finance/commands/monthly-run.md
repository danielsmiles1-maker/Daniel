---
description: Run the monthly Maziv close orchestration from a Finnivo drop — the Chief of Staff pulls the live register and current-cycle memory, runs the agents' checks alongside regenerating the deck + dashboard, writes versioned findings, and holds your sign-off gate before closing the cycle.
argument-hint: "[period] [finnivo-file]  (optional — I'll ask if you omit them)"
---

Act as the Chief of Staff and run the monthly close orchestration (§10).

Inputs: $ARGUMENTS

If a reporting period and a Finnivo export are given above, use them and resolve the
cycle-ID (§11 — e.g. May 2026 = `FY27-P02`, period `2026-05`). If either is missing, ask
me for the period and which file in `inputs/{period}/` to use before you start. First
confirm you are the current plugin version — if it wasn't reloaded after an update, say so
before running (O1).

Run it per §10, and surface every gate to me:

1. **Pull the LIVE FP&A assumption register** and **read `CFO_MEMORY` at the latest
   version for this cycle** (§4 Freshness discipline). Stamp the register version used.

2. **In the same run, run validation *alongside* generation — don't make validation wait
   for the deck:**
   - **FP&A · Consolidation · Monthly Reporting · CFO Report · Capital & Investment**
     (add **Board & ARC** on the quarterly cycle) run their checks; **CFO Report Review**
     then checks the regenerated CFO Report against the management pack. Each writes a
     **versioned finding** to `findings/{cycle}/` in the audit-finding shape, recording
     the memory version it read.
   - **Regenerate the deck + dashboard by invoking the existing generators by reference**
     (the `_LIGHT` builders / `vumatel-fpa-model`) from the dropped source → outputs to
     `outputs/{cycle}/`. Do not rebuild the generators.

3. **Surface every flag and the gate queue to me** (e.g. a capex variance). You may flag
   before the deck is final.

4. **Hold at my sign-off gate:**
   - On **sign-off** → finalise → **close the cycle** (write the team retrospective to
     `CFO_MEMORY` at this cycle's version).
   - On a **change request** → change at source → **invalidate and re-trigger everything
     downstream** → **regenerate the deck + dashboard from the re-tied figures** → come
     back to me.

Nothing is saved as final and no cycle is closed without my sign-off — **T-5, zero
post-issuance corrections.**
