# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R7_P5_03_FutureTurnSurprisalCRUD_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R7_P5_03_FutureTurnSurprisalCRUD` / `phase0`
- **源头论文与轨道**：`Memory-R1 (ACL 2026, arXiv:2508.19828)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS): On 20 QA-blind time-gap-matched real LongMemEval episodes (10 KU superseded vs 10 compatible valid, ElapsedTime_Age AUROC=0.490), token-level Cluster-LOO future-turn surprisal completely failed stale detection with AUROC=0.4400 (all variants 0.25-0.49, below random 0.50; 2.93x slower at 2228.8ms/sess than NLI 761.3ms), crushed by off-the-shelf NLI_Contradiction (0.6800, -0.2400) and CosineRecency_LRU (0.5800, -0.1400). Mechanistic root cause: conditioning on valid prior turns causes lexical continuation competition spikes on novel valid words rather than measuring semantic contradiction. W4A16-G128 flipped 30% of eviction decisions (0.5500 AUROC).
