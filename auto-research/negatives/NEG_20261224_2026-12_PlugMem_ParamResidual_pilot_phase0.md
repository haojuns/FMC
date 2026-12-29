# 负样本与失败路线沉淀：`NEG_20261224_2026-12_PlugMem_ParamResidual_pilot_phase0`

- **日期**：`2026-12-24`
- **关联 Idea / 路线**：`2026-12_PlugMem_ParamResidual` / `pilot/phase0`
- **源头论文与轨道**：`PlugMem: A Task-Agnostic Plugin Memory Module for LLM Agents (ICML 2026, arXiv:2603.03296, TIMAN-group/PlugMem)` ｜ `UbiComp`
- **失败阶段**：`pilot`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{"bfcl_v4": {"advantage_pp": {"M2_DeadliestTrivial_PlugMem_Budgeted": -2.5, "M3_SimpleAdaptation_ReadConfidenceGate": -7.5}, "iso_by_comparator": {"M2_DeadliestTrivial_PlugMem_Budgeted": true, "M3_SimpleAdaptation_ReadConfidenceGate": false}, "memory_lift_pp": 2.5}, "toolsandbox": {"advantage_pp": {"M2_DeadliestTrivial_PlugMem_Budgeted": 0.0, "M3_SimpleAdaptation_ReadConfidenceGate": 0.0}, "iso_by_comparator": {"M2_DeadliestTrivial_PlugMem_Budgeted": false, "M3_SimpleAdaptation_ReadConfidenceGate": true}, "memory_lift_pp": 3.4482758620689653}}`

## 2. 一句话死因与避坑教训
- Certified kill_check AUDIT_PASS (0 P0, 450 held-out episodes independently verified; ran on exclusive cityu A800 GPU 7 for 3708.7s across 1802 zero-foreign-PID checks, truncated_count=0). Both suites independently failed Gate 1 & Gate 2 (regardless of comparator budget drift on BFCL M3=0.741x M4 and ToolSandbox M2=1.170x M4): (1) BFCL v4 (N=40): retrieval-weighted redundancy=57.93% (<65%), max memory lift=+2.50 pp (<+5 pp; M0=25.0%, M1=27.5%, M2=25.0%, M3=30.0% at 0.741x budget, M4=22.5% WORSE than M0 by -2.5 pp and behind M2 by -2.5 pp & M3 by -7.5 pp); (2) ToolSandbox (N=50, Active_MT N=29): redundancy=9.90% (<65%), max lift=+3.45 pp (M0=0/29, M1=1/29, M2=0/29, M3=0/29, M4=0/29), AND M4 broke BOTH safety guardrails (Insufficient_Info refusal dropped to 11/15 vs M2=15/15 and M1=13/15, plus 2 new minefields each vs M1 and M2); (3) Quantization drift diagnostic showed high residual Jaccard (4B BF16 vs W4A16-INT4 = 0.763 BFCL / 0.955 ToolSandbox), falsifying strong quantization-induced residual shift.
