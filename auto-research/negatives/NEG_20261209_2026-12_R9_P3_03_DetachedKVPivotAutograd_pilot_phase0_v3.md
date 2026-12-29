# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P3_03_DetachedKVPivotAutograd_pilot_phase0_v3`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P3_03_DetachedKVPivotAutograd` / `pilot/phase0_v3`
- **源头论文与轨道**：`TTRL (NeurIPS 2025, arXiv:2504.16084v3)` ｜ `MobiCom`
- **失败阶段**：`Stage 2A Pilot Phase-0 (v3 Full Stage A+B, kill_check r1 AUDIT_PASS)`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"method_minus_fullstd_pp": 2.0, "method_minus_gradckpt_pp": 0.5, "method_minus_lossmask_pp": 2.5, "method_minus_random10pct_pp": 1.5, "method_minus_base_zeroshot_pp": 1.0, "method_minus_random10pct_exact_count_diff": 3, "beats_stretch_4pp_vs_random": false, "b1_dynamic_act_vram_cut_vs_lossmask": 13.977561519593973, "b2_dynamic_act_vram_cut_vs_lossmask": 14.863939628168097, "b1_bwd_refkl_speedup_vs_lossmask": 2.0682583974182296, "b2_bwd_refkl_speedup_vs_lossmask": 4.621438583226644, "b2_bwd_refkl_speedup_vs_gradckpt": 8.706869677346525, "b2_bwd_refkl_speedup_vs_lossmask_ckpt": 7.800216450045036, "b1_matched_prod_e2e_speedup_vs_gradckpt": 1.9587197095277005, "b2_matched_prod_e2e_speedup_vs_gradckpt": 2.356294439724402, "b2_matched_prod_e2e_speedup_vs_lossmask_ckpt": 2.243325451524992, "b2_symmetric_unamort_e2e_speedup_vs_gradckpt": 2.5701707982788022, "b2_symmetric_unamort_e2e_speedup_vs_lossmask_ckpt": 2.4855173620486153, "b2_isolated_gradckpt_penalty_lossmask_ckpt_vs_lossmask": 1.343260214543556, "grad_cosine_detached_vs_fullbptt": 0.6571256872619671}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, route=GUARD_PASS, provenance_status=OK) on Qwen2.5-3B-Instruct BF16 L40 (N=80 unlabeled MATH-500 adapt x K=16, N=200 pristine Hendrycks dev_eval): 36/37 gates PASSED — Gate 0 18/18 (independent Stage A1 BF16 parity max_kl=0.00779 vs native HF 0.01238; grad_cos=0.6571 early=0.298/mid=0.596/deep=0.871; ckpt exact 0.99991/0.99994; 0 leaks; Base_ZeroShot=64.00% 128/200), Gate 1 15/15 (Method peak VRAM 6.909/7.760 GiB <8 GiB; 13.98x/14.86x dyn act VRAM cut vs LossMask 19.59/33.11 GiB; FullStd 22.00/39.05 GiB; B=2 bwd+head+refKL 129.36 ms = 4.62x vs LossMask, 8.71x vs GradCkpt, 7.80x vs LossMask_GradCkpt; matched mu=2 E2E 725.87 ms = 2.36x vs GradCkpt, 2.24x vs LossMask_GradCkpt, 1.71x faster than non-ckpt FullStd; unamortized E2E 604.43 ms = 2.57x/2.49x), and 3/3 Iso-Acc vs full-BPTT with #1 accuracy 65.00% (130/200) beating FullStd (63.00% 126/200, +2.00pp), LossMask_Only (62.50% 125/200, +2.50pp), Base (64.00% 128/200, +1.00pp), and GradCkpt (64.50% 129/200, +0.50pp). Sole miss was Gate 2 selector contrast: Method (130/200) vs Random_10Pct_DetachedKV (127/200, 63.50%) = +1.50pp (+3/200; 21 vs 18 discordant), 1 question short of +2.00pp (+4/200) on a low-lift (+0.5pp/+1.0pp) 80-prompt unlabeled slice where Random_10Pct_DetachedKV also got 104 vs 94 optimizer steps and outperformed full-BPTT. Pivoting Detached-KV Sparse-Subgraph Autograd into Flagship Adaptation Track on a high-lift verifiable RLVR regime.
