# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P5_06_ContiguousPrefixLoRAMSpec_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P5_06_ContiguousPrefixLoRAMSpec` / `pilot/phase0`
- **源头论文与轨道**：`LoRAM: Train Small, Infer Large (ICLR 2025, arXiv:2502.13533v2, https://github.com/junzhang-zj/LoRAM)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"step_ratio_prefix50_vs_best_full": 0.65374, "e2e_speedup_wall_all": 1.1089, "e2e_speedup_tok_per_sec": 1.1029, "e2e_speedup_conservative_min": 1.1029, "e2e_speedup_vs_layerskip_swift": 1.1986, "tau_method": 4.8599, "tau_unadapted_widthslice": 4.8658, "tau_layerskip_swift": 3.8362, "em_delta_pp_vs_best_full_ar": -1.67, "persistent_extra_weight_bytes": 0, "pass2_vram_delta_gib": 0.0078}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, route=GUARD_PASS, provenance_status=OK) on Qwen2.5-7B-Instruct BF16 + 60 disjoint GSM8K dev (k=5, cityu_2 L40 GPU 0): Storage/VRAM/SWIFT wins worked cleanly (0 B persistent extra weight storage, 84/84 contiguous views, Pass-2 VRAM delta +0.0078 GiB [14.27 vs 14.26 GiB <=16 GiB cap], compact training saved 5.31 GiB resident weights & 6.36 GiB peak VRAM [14.34 vs 21.17 GB, 2.80x step speedup], tau=4.8599 crushed LayerSkip SWIFT 12/28 tau=3.8362 by +1.02 tok/step and 1.1986x E2E [248.8s vs 298.2s]), BUT 5 of 11 preregistered gates failed on genuine physics: (1) Gate 1 & Gate 5a Amdahl eager/non-MLP floor: 50%-MLP 1-step ratio T_small/T_full=0.65374 (14.36 vs 21.96 ms > 0.65; even 25%-MLP flatlined at 12.54 ms = 0.571x due to 28-layer Python/Attn/1.02 GiB lm_head + verify M=6 24.18 ms), capping real E2E speedup at 1.1029x tok/s / 1.1089x wall (1.105x all-60 prelocked) << 1.35x; (2) Gate 2b: unadapted 50%-MLP tied co-adapted acceptance (tau=4.8658 vs 4.8599, 2459 vs 2462 steps, though requiring +6.84 GiB extra VRAM); (3) Gate 4a & 4b: BF16 M=1 vs M=6 non-associativity yielded 33/60 exact parity across ALL 3 spec arms (0.0 KV crop diff, 100% FP32 CPU parity; all 3 spec arms matched Arm 1b Unified EM identically at 53/60=88.33% / 12,025 toks, -1.67pp vs Arm 1a Stock HF 54/60=90.00% which itself matched Arm 1b on only 31/60).
