# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P2_ZeroDecodeEmem_pilot_phase0`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P2_ZeroDecodeEmem` / `pilot/phase0`
- **源头论文与轨道**：`E-mem (ICML 2026, dog-last/E-mem)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.3486, "method": 0.3486}`
- `delta_summary`: `{"serial_vs_batched_speedup": 1.415, "batched_asst_decode_share_pct": 94.31, "batched_vs_prefill_lb_speedup": 20.816, "batched_vs_single_master_speedup_diag": 6.896, "trunc24_f1_drop_pp": -0.49, "single_master_f1_drop_pp": 22.84, "p205_state_update_trunc24_drop_pp": 2.61, "p205_hard_subset_trunc24_drop_pp": 0.05}`

## 2. 一句话死因与避坑教训
- Gate B1 falsified on Qwen3-4B BF16 across N=60 dev (40 LoCoMo + 20 LongMemEval knowledge-update): official E-mem's 94.3% decode bottleneck (12,981 ms, 786 tokens) is primarily an XML prompt verbosity artifact. Deadliest Trivial #1 (BatchedK_Truncated_24tok, concise prompt) cuts output to 38.2 tokens (7.6/block) and achieves 9.62x speedup vs BatchedK (13.62x vs Serial) down to 1,349 ms while OUTPERFORMING full decode overall (+0.49 F1: 38.47 vs 37.98; LoCoMo +2.04 F1, state-update -2.61 F1), collapsing remaining realistic speedup ceiling below 3x. Audited kill_check=AUDIT_PASS (0 P0, 0 P1), provenance_status=OK.
