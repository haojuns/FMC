# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P5_02_ZeroRetrainTaskSliceLoRAM_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P5_02_ZeroRetrainTaskSliceLoRAM` / `pilot/phase0`
- **源头论文与轨道**：`LoRAM: Train Small, Infer Large (ICLR 2025, arXiv:2502.13533v2, https://github.com/junzhang-zj/LoRAM)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"base_strict_em": 0.333333, "full_std_strict_em": 0.883333, "headroom_full_minus_base_pp": 55.0, "method_minus_full_std_pp": -25.0, "method_minus_random_ridge_pp": 4.17, "method_minus_zeropad_pp": 0.0, "method_vram_cut_vs_full_std_pct": 34.16, "method_vram_saved_vs_gradckpt_gib": 3.466, "method_peak_vram_gib": 12.4, "full_std_peak_vram_gib": 18.833, "full_gradckpt_peak_vram_gib": 15.866, "step_speedup_vs_gradckpt_x": 2.403, "e2e_adapt_speedup_vs_gradckpt_x": 0.835, "step_speedup_vs_full_std_x": 1.615, "e2e_adapt_speedup_vs_full_std_x": 0.583, "paired_serving_prefill_ratio_vs_base": 1.0008, "paired_serving_decode_ratio_vs_base": 0.9998, "persistent_extra_weight_bytes": 0}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, route=GUARD_PASS, provenance_status=OK) on Meta-Llama-3.1-8B-Instruct BF16 + strictly deduplicated, 50/50 position-balanced Glaive-5k (N_train=320x2=80 opt steps, N_dev=120 [90 call / 30 abstention], cityu_2 L40 GPU 2): Passed 6/9 gates strongly — non-saturated +55.00pp headroom (Base 33.33% [40/120] -> FullWidth_Std & FullWidth_GradCkpt 88.33% [106/120]), compact .clone() 50%-MLP training cut peak VRAM -34.16% vs Full_Std (12.400 vs 18.833 GiB; -3.466 GiB vs Full_GradCkpt 15.866 GiB; 12.3955 GiB 551-tok 8-microbatch preflight; 10.402 GiB w/ TaskSlice50+GradCkpt diag), steady-state step speedup 1.615x vs Full_Std (902.9 vs 1458.2 ms) & 2.403x vs Full_GradCkpt (2169.7 ms), TaskSlice50+Ridge (63.33%, 76/120; 78.6% MLP energy, init loss 0.657) beat RandomWidth50+SameRidge (59.17%, 71/120; 51.9% energy, init loss 9.304) by +4.17pp (>=+3.0pp), 0 B extra storage with 1.0008x prefill / 0.9998x decode paired serving latency, and 0/224 nonfinite BF16 weights — BUT failed 3/9 preregistered gates decisively: (1) Gate 4 accuracy collapse: Method (63.33%, 76/120) dropped -25.00pp below FullWidth LoRA (88.33%, 106/120, >1.5pp bar) because restoring unadapted complement 50% MLP weights without continual pretraining completely erased learned abstention (none_only_strict_em 0.00% [0/30] across ALL three 50% zero-retrain arms vs 86.67% [26/30] in Full_Std/GradCkpt, while call_only also trailed -4.44pp: 84.44% vs 88.89%); (2) Gate 6 Ridge ablation: Closed-Form Ridge recovery (63.33%, 76/120, arg_kv_f1 0.7142, mean complement Fro=0.0756, down c1/c2=0.531/0.466) produced exact +0.00pp gain over ZeroPad on the identical trained adapter (63.33%, 76/120, arg_kv_f1 0.7142); (3) Gate 2 standalone E2E speed: Method standalone E2E took 212.97s (0.835x vs 177.88s Full_GradCkpt; 0.583x vs 124.07s Full_Std) due to 127.58s per-example GPU->CPU covariance transfer during calibration (train_wall=75.00s, ridge+reload=8.20s).
