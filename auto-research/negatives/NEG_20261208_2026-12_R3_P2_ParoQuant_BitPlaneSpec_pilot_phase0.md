# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R3_P2_ParoQuant_BitPlaneSpec_pilot_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R3_P2_ParoQuant_BitPlaneSpec` / `pilot/phase0`
- **源头论文与轨道**：`ParoQuant (ICLR 2026, z-lab/paroquant, z-lab/Qwen3-4B-PARO)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"tau_paro": 4.2301, "tau_awq": 3.8603, "tau_paro_minus_awq": 0.3699, "gemv_2bit_to_matched4bit_ratio": 0.9668, "model_2bit_to_best4bit_ratio": 1.002061, "e2e_speedup_vs_best_4bit": 0.853802, "e2e_speedup_vs_upstream_4bit": 0.986963, "task_acc_delta_vs_matched_pp": 1.667, "task_acc_delta_vs_upstream_pp": 1.667}`

## 2. 一句话死因与避坑教训
- All 3 gates failed independently on L40 (kill_check AUDIT_PASS, 0 P0, route GUARD_PASS, provenance_status=OK): (1) Gate 1: live k=4 2-bit MSB tau_paro=4.2301 passed >=2.5, but shared 4-bit KV rescued unrotated Qwen3-4B-AWQ to tau_awq=3.8603 (margin +0.3699 < 1.0, despite +37.3pp teacher-forced gap); (2) Gate 2: real 36-layer model-step ratio T_2bit/T_4bit=1.0021 (>0.65 fail; ~61% latency is bit-width invariant eager/norm/RoPE/rotation/SDPA/778MB FP16 lm_head); (3) Gate 3: real E2E speedup=0.8538x (<1.25x fail), peak VRAM delta +0.3405 GiB (>0.10 GiB), 59/60 parity on PARO (60/60 AWQ).
