# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R4_P1_DiffMem_VDroid_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R4_P1_DiffMem_VDroid` / `pilot/phase0`
- **源头论文与轨道**：`V-Droid (MobiCom 2026, V-Droid/V-Droid-8B-0323)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0389771844170328}`
- `delta_summary`: `{"full_summary_latency_share": 0.6633726074571129, "raw_acc_mem_drop_vs_full_pp": -4.705882352941174, "e2e_speedup_vs_full": 3.060939466974972, "e2e_speedup_vs_concise12": 1.5391280962783733, "acc_mem_delta_vs_full_pp": 8.235294117647058, "acc_mem_delta_vs_concise12_pp": 12.941176470588232, "acc_mem_gain_vs_raw_pp": 3.529411764705884, "acc_mem_gain_vs_difflib_pp": 0.0, "peak_vram_delta_gb": -0.20314624000000236}`

## 2. 一句话死因与避坑教训
- Clean scientific kill on frozen V-Droid-8B-0323 across 18 official AndroidControl episodes (103 steps, 85 memory-conditioned t>=1 steps, kill_check AUDIT_PASS, 0 P0, 0 P1, route GUARD_PASS, provenance_status=OK): while full V-Droid summary genuinely consumes 66.34% of step latency (1397.8/2107.2 ms), local 8B summaries hallucinate negative outcomes (48.24%) so Raw_Action_Logs beat FullSummary (+4.71pp, 52.94%), and Deadliest Trivial #2 (10-line stdlib difflib.unified_diff, 0.194 ms CPU, 0 LLM calls) already hits 56.47% (+8.24pp above FullSummary) at 2.99x speedup, tying Ours_TypedDOMDiff_MilestoneGate identically (56.47%, 3.06x) with 0.00pp delta.
