# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R5_P2_MemAgent_CopyBypass_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R5_P2_MemAgent_CopyBypass` / `phase0`
- **源头论文与轨道**：`MemAgent (ICLR 2026 Oral, arXiv:2507.02259)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=1, provenance_status=OK): On RL-MemoryAgent-7B BF16 + 28x~56K HotpotQA eval_400 (333 chunks), Gate A decode share crushed threshold (91.68%, 106.5s/116.2s; Full EM=50.0%, F1=75.99%), BUT verbatim copy-bypass premise falsified: only 47/333=14.11% chunks are exact copies (27.93% including near-copies) because RL-MemoryAgent writes verbose ~380-tok paraphrased rewrites/negative commentary on ~86% of chunks. Fixed-mask exact-copy Oracle achieved only 1.27x speedup (91.2s) and zero-decode Ridge probe OOF AUROC=0.6574 (<0.78), while trivial 2-sentence Prompted_NONE beat the exact-copy oracle on BOTH speed and accuracy (1.70x speedup to 68.4s, +7.14pp EM to 57.14%, +3.77pp F1 to 79.75%) while still leaving 58.8s (86% of E2E) in distractor-chunk verbose rewrites! BM25 top-30% collapsed -21.43pp EM / -24.76pp F1.
