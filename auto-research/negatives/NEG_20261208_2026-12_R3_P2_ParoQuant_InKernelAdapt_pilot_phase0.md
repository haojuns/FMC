# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R3_P2_ParoQuant_InKernelAdapt_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R3_P2_ParoQuant_InKernelAdapt` / `pilot/phase0`
- **源头论文与轨道**：`ParoQuant (ICLR 2026, z-lab/paroquant, z-lab/Qwen3-4B-PARO)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"lora_r8_decode_overhead_pct": 33.55, "inkernel_decode_overhead_pct": 0.174, "angles_vs_peqa_acc_pp": -8.333, "angles_vs_qlora_acc_pp": -8.333, "layerdrop25_repaired_vs_full_acc_pp": -11.667, "layerdrop25_decode_speedup_x": 1.3354}`

## 2. 一句话死因与避坑教训
- Both P2-02 and P2-05 passed latency/speedup gates (+33.55% unfused LoRA overhead vs +0.174% folded in-kernel; 1.3354x 25% layer-drop speedup) but honestly failed accuracy gates on z-lab/Qwen3-4B-PARO (kill_check AUDIT_PASS, 0 P0, route GUARD_PASS, provenance_status=OK): (1) P2-02 Givens_Angles_Scales (76.67%, 4.79M params) lost -8.33pp to iso-param Deadliest Trivial PEQA_Matched_Scales (85.00%, 4.81M params, 0% decode overhead), which already matched 16.5M QLoRA_Rank8 (85.00%); (2) P2-05 LayerDrop25_Repaired_GivensScales (65.00%) left an 11.67pp gap to full_ref (76.67%, >3.0pp gate; -20pp vs PEQA/QLoRA).
