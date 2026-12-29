# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R6_P1_AMEM_LatticeOverlay_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R6_P1_AMEM_LatticeOverlay` / `phase0`
- **源头论文与轨道**：`A-MEM (NeurIPS 2025, arXiv:2502.12110)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK): Both gates decisively falsified on Qwen3-4B BF16 + LoCoMo (243 notes, 52 QAs, 24 canaries). (1) Official A-MEM evolution took 30.0 min ingestion vs 0.54s FlatRAG+ACL while actively dropping authorized LoCoMo F1 by -10.96 F1 (29.98% vs 40.94% Hybrid FlatRAG / 44.68% Dense FlatRAG / 40.46% Analyzed-NoEvol Arm1b); (2) Transitive cross-app laundering never materialized (0/24=0.0% store/retrieval/QA leak; tainted_public_notes_frac=0.0 across 240 evolutions) so 2609.08258-style read-time soft-revoke ACL already achieved 0.0% leakage.
