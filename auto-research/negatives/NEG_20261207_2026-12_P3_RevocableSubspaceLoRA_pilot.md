# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P3_RevocableSubspaceLoRA_pilot`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P3_RevocableSubspaceLoRA` / `pilot`
- **源头论文与轨道**：`UDS (ICML 2026, gfyddha/UDS)` ｜ `MobiCom`
- **失败阶段**：`pilot`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"axis": "adapted_state_bytes_frac", "baseline": 1.009017, "method": 1.009017, "noproj": 1.009043, "naive": 1.0, "dev_8pct_fit_all_ok": true}`
- `delta_summary`: `{"bf16_noproj_minus_p306_post_leak": 0.0, "bf16_p306_minus_noproj_retained_exact": -0.0229, "bf16_p306_minus_freq_retained_exact": 0.0057, "int4_noproj_minus_p306_post_leak": 0.2, "int4_p306_minus_freq_retained_exact": -0.0343, "gate_components": {"geometric_separation_ok": true, "leakage_bottleneck_ok": false, "bottleneck_exists": false, "projection_unit_test_passed": true, "dev_8pct_fit_all_ok": true, "iso_budget_matched": true, "p306_bf16_revocation_valid": false, "freq_bf16_revocation_valid": true, "bf16_projection_isolates_revocation": false, "bf16_beats_trivial_freq_rule": false, "int4_task_and_kv_ok": false}}`

## 2. 一句话死因与避坑教训
- Certified by independent codex-auditor kill_check r1 (AUDIT_PASS, P0=0): Under unconfounded identical raw dev_with_canary data, orthogonal hidden-state subspace gradient projection failed to prevent canary memorization in BF16 (post_leak=6/30=0.200, identical to Naive_NoOp 6/30 and NoProj 6/30), shared subspace variance gain (0.3784) fell below permuted-label control (0.5167), and trivial frequency routing rule Freq_K_Rule (20.3s training vs 179.4s+85.3s SVD) achieved 0/30=0.000 leakage in BOTH BF16 & INT4 while beating P3-06 on INT4 retained exact match (151/175=86.29% vs 145/175=82.86%, +3.43pp).
