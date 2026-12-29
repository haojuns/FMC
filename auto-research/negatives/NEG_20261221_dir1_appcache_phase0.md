# Negative Record: `NEG_20261221_dir1_appcache_phase0`

- **Date**: 2026-12-21
- **Idea / Route**: Reframed Direction 1 — Live App World Cache Coherence & Opportunistic Cross-Task Reacquisition Maintenance (`dir1_phase0`)
- **Track**: MobiCom
- **Stage**: Phase-0 Empirical Kill Gate (`G0–G4`)
- **Artifacts**: `auto-research/ideas/longterm_mem_2026/dir1_phase0/results/metrics.json`, `PHASE0_REPORT.md`
- **Verdict**: `KILL_DIRECTION` (`G0 PASS | G1 FAIL | G2 FAIL | G3 Partial | G4 Blocked on 1 MiB idle driver floor`)

## Quantified Root Cause (Real AppWorld Execution + MobileMem-Struct Cross-Check)
1. **G1 Bottleneck Falsified (Domain-Only, 64 non-cold tasks across 34 multi-task AppWorld chains, excluding auth boilerplate)**:
   - `B0_AlwaysRecheck` vs `B1_AlwaysRecall`: BOTH achieved `64/64` (`100%`) real `evaluation.py` TGC (`0.00pp` drop!). Only `2/64` (`3.125%`) tasks encountered stale domain reads (`7/2,544` reads), and neither altered downstream writes.
   - Avoidable domain API call headroom is only `8.92%` (`B0=3,218` vs `B5_Oracle=2,931`, `1.098x << 1.35x` gate; cold app launches `94 -> 92`).
   - `268/269` exact-query hits came from Spotify pagination (`1,107/1,408` paginated calls returned empty pages); across the other 8 apps, exact-query cross-task reuse was virtually zero because heterogeneous tasks query different filtered slices (`query="coworker"` vs `query="roommate"`).
2. **G2 Crushed by Simple Alternative & Zero M2 Headroom**:
   - 3-line static app rule `B2a_Balanced_AppRule` closed `96.86%` of the domain-call gap to Oracle (`2,940` vs `2,931` calls, `64/64` TGC).
   - Cross-task opportunistic maintenance Oracle `B6` achieved **`0.00%` additional savings** over single-task `B5` (`2,931` vs `2,931` calls, `92` vs `92` cold launches; `0/7` stale reads had an intermediate authenticated visit).
   - Blind whole-app refresh (`B3b`) spent `1,646` extra maintenance calls (`+42%` worse than no cache) with `88.15%` wasted refreshes never recalled.
3. **MobileMem-Struct Secondary Cross-Check (`persona01..03`, 694 records across 6 real mobile apps)**:
   - While `45%–65%` of cases shared linked evidence across queries (`59/96`, `26/40`, `18/40`), **`same_id_update == 0` across all 6 apps** — real mobile personal app records are overwhelmingly append-only cross-app event streams, not mutable in-place web caches.

## Reusable Positive Structural Observations Preserved
- Domain entity reuse (`19.54%`) is `3.45x` higher than adjacent action-macro Jaccard (`5.67%`), with `48.94%` domain app revisit rate and `44.26%` screen-group revisit rate.
- `1,107 / 1,408` (`78.6%`) of AppWorld paginated read calls return empty pages.
- On `MobileMem-Struct`, `45%–65%` of user queries link across 6 personal apps (`bill`, `calendar`, `document`, `note`, `todo`, `voice`).
