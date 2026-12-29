# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R8_P3_05_ReSearch_RetrievalHeadKVPrune_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R8_P3_05_ReSearch_RetrievalHeadKVPrune` / `phase0`
- **源头论文与轨道**：`ReSearch (NeurIPS 2025, arXiv:2503.19470)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS) — HIGH-SIGNAL 13/14 NEAR-MISS: Passed sanity, Gate 1 (zero-label Top-32 retrieval-head AUROC=0.9597, macro-hop 0.9688 vs BM25 0.8786 and AllHead SnapKV 0.7956), Gate 3 (51.48% paired physical KV cut / -61.8% worst-case final KV 408->156 MB, 1.011x paired L40 decode speedup, 0.382% online overhead), and ALL 5 Gate-2 control comparisons (+2pp EM/+4.77pp F1 vs SnapKV; +10pp EM/+12.55pp F1 vs AllHead_Passage proving retrieval-head selection drives the win; +10pp/+8.76pp vs BM25_Pre; +4pp/+3.76pp vs BM25_Post; +16pp/+17.73pp vs Random). Sole failed predicate was 1/50 discrete EM quantization (68.0% vs FullKV 70.0%, -2.0pp > 1.5pp bar) despite Method BEATING FullKV on F1 (+1.96pp: 79.97% vs 78.01%). Note L40 decode speedup at ~3.5k seq is weight-bandwidth limited (1.011x); memory cut is >51%.
