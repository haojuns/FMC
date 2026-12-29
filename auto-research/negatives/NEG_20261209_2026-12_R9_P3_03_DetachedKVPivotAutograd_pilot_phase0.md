# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P3_03_DetachedKVPivotAutograd_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P3_03_DetachedKVPivotAutograd` / `pilot/phase0`
- **源头论文与轨道**：`TTRL (NeurIPS 2025, arXiv:2504.16084v3)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"b1_dynamic_act_vram_cut_vs_lossmask": 18.395675729192718, "b2_dynamic_act_vram_cut_vs_lossmask": 35.375483794888346, "b1_bwd_refkl_speedup_vs_lossmask": 2.133713062215229, "b2_bwd_refkl_speedup_vs_lossmask": 4.3399841243418305, "b2_bwd_refkl_speedup_vs_gradckpt": 7.8429554109385755, "b2_bwd_refkl_speedup_vs_lossmask_ckpt": 7.379155046159333, "b1_matched_prod_e2e_speedup_vs_gradckpt": 0.8473405419043399, "b2_matched_prod_e2e_speedup_vs_gradckpt": 1.3864985981336693, "b2_matched_prod_e2e_speedup_vs_lossmask_ckpt": 1.3004441017725519, "b2_symmetric_unamort_e2e_speedup_vs_gradckpt": 1.1441741787171302, "b2_symmetric_unamort_e2e_speedup_vs_lossmask_ckpt": 1.0641669088591055, "grad_cosine_detached_vs_fullbptt": 0.6616792521034492}`

## 2. 一句话死因与避坑教训
- Certified Stage A early-stop kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK) on Qwen2.5-3B-Instruct BF16 L40 (L=2048, B=1/2, LoRA r=8): Passed ALL VRAM & warm bwd+head+refKL gates strongly — Method peak VRAM 6.673/6.700 GiB (<8 GiB, 18.40x/35.38x dynamic activation cut vs LossMask_Only 19.575/33.110 GiB; FullStd 21.211/35.510 GiB; GradCkpt 6.727/7.520 GiB; LossMask_GradCkpt 6.723/7.514 GiB), warm ep1 B=2 bwd+head+refKL 135.27 ms = 4.34x vs LossMask_Only (587.09 ms), 7.84x vs GradCkpt (1060.95 ms), 7.38x vs LossMask_GradCkpt (998.21 ms), grad_cos=0.6617 (early 0.331/mid 0.595/deep 0.840; ckpt exact 0.99992/1.00000) — BUT early-stopped on 6 preregistered Stage A predicates (Stage B skipped, 200 pristine dev_eval untouched): (1) detached_forward_parity_ok failed solely on single-token BF16 max_kl=0.02367 > 0.01 (all_finite=true, max_rel_l2=0.01393<<0.05, mean_max_kl=0.00814; FP32 CPU diff=6.02e-7); (2) 5 E2E latency gates failed (gradckpt_latency_penalty=0.913x <1.10x; B=2 mu=2 amortized vs GradCkpt 1.386x / LossMask_GradCkpt 1.300x; B=2 unamortized 1.144x / 1.064x, all <2.0x). CRITICAL HARNESS CAVEAT (potential future revoked=true warm-allocator rerun): per-iteration torch.cuda.empty_cache() before ep0/online timers (detached_kv_grpo_core.py L1466/L1681) caused a 1.3x-7.1x allocator-reclaim stall across ALL 5 arms on shared cityu_2 (identical-code FullStd B=1: 497.2 ms warm ep1 vs 2607.1 ms post-empty_cache; Method B=2 pass2+bwd: 135.3 ms warm ep1 vs 1152.2 ms post-empty_cache); on warm ep1 (B=2), GradCkpt/FullStd=1.415x and Method (535.0 ms cached / ~564.4 ms w/ online entropy+select) projects 2.79x cached / 2.64x unamortized / 2.30x warm mu=2 vs GradCkpt (1492.6 ms) and 2.67x/2.59x/2.20x vs LossMask_GradCkpt (1430.1 ms).
