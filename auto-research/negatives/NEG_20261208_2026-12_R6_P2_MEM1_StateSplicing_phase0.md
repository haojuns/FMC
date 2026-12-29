# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R6_P2_MEM1_StateSplicing_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R6_P2_MEM1_StateSplicing` / `phase0`
- **源头论文与轨道**：`MEM1 (ICLR 2026, arXiv:2506.15841) + ACON (ICML 2026)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified postcheck r3 (AUDIT_PASS, p0=0, provenance_status=OK, route=GUARD_PASS): Self-teacher H(0) on constant-memory RL checkpoint Mem-Lab/Qwen2.5-7B-RL-RAG-Q2-EM-Release triggered severe OOD format collapse (h0_5ans_valid=67.2% vs daytime 95.3%, full_em=13.75% vs 15% floor, INVALID_RUN) AND every downstream scientific gate failed even on paired valid episodes: forgetting gap only +1.25pp overall (+6.15pp paired < 8.0pp, F1 -0.32pp); Gate 1 kl_term AUROC=0.5385 (random chance, losing -15.5pp to zero-prefill answer_disagreement 0.6937); Gate 2 bisect vs t*_em on T>=4 (72.7% +/-1, 36.4% exact) beaten by zero-probe midpoint_low (90.9% +/-1, 63.6% exact) and nonadaptive uniform_grid_kl (90.9% +/-1, 45.5% exact).
