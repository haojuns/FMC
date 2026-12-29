# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R8_P1_06_KVzip_DeltaNLLRescue_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R8_P1_06_KVzip_DeltaNLLRescue` / `phase0`
- **源头论文与轨道**：`KVzip (NeurIPS 2025 Oral, arXiv:2505.23416)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, provenance_status=OK, route=GUARD_PASS): On Meta-Llama-3.1-8B-Instruct + N=60 8K SCBench-KV/SQuAD queries at exact 15.0% retained KV (154.3 MiB), all 3 gates failed: (1) Official KVzip 15% already retained 86.67% vs FullKV 93.33% (only 6.67pp gap < 10pp; only 4/56 queries erased); (2) within-context delta-NLL erasure AUROC=0.4688 (pooled 0.6298, insufficient support 4<5); (3) while PostEvict DeltaNLL Rescue hit 95.00% (+8.33pp vs Official KVzip), Deadliest_Trivial_3 FullReconNLL_15pct (zero post-eviction pass, reusing existing repeat-pass lm_head NLL at 10.10s vs 13.98s) ALREADY achieved 93.33% (matching 100% FullKV), leaving only +1.67pp (1/60) for the +3.88s post-eviction audit pass.
