# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P4_02_WoodburyGaussNewtonTTL_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P4_02_WoodburyGaussNewtonTTL` / `pilot/phase0`
- **源头论文与轨道**：`Test-Time Learning for Large Language Models (TLM, ICML 2025, arXiv:2505.20633v1)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"gain_full36l_vs_base": -5.311162965448979e-05, "gain_woodbury_vs_base": -0.0041155775863544325, "retained_gain_ratio": 0.0, "woodbury_vs_3shot_kv": 0.010221626405366488, "woodbury_vs_unigram": 0.009164882638685617, "woodbury_vs_lastlayer_lora": -0.004615204771131101, "adapt_speedup_vs_full36l": 0.772393288262834, "adapt_vram_delta_cut_pct": 73.45959868431981, "adapt_vram_delta_cut_max_pct": 87.41928913140478, "paired_decode_step_ratio": 1.0110844496317994}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=1, provenance_status=OK, route=GUARD_PASS) on Qwen2.5-3B-Instruct BF16 + 4 AdaptEval domains (N_adapt=200/dom, N_eval=40/dom=160 dev, L40): 7/13 gates failed across 4 independent axes: (1) VRAM cut 73.46% mean (216.49 vs 815.69 MiB Full36L; max-domain 87.42% 229.50 vs 1824.23 MiB < 90%; required 76.50 MiB GPU FP64 ledger + 9.00 MiB BF16 hook = 85.50 MiB alone exceeds the 81.57 MiB 90%-cut budget); (2) Adapt speed 0.772x (171.95s incl 0.117s setup vs 132.81s Full36L << 20x; bs=1 48.03s/dom), bottlenecked by 2-pass vocab-chunked exact Fisher curvature over V=151,936; (3) Quality & bottleneck_exists=false: Full36L 0.10050 vs Base 0.10055 (-0.005pp), Woodbury 0.09644 (-0.41pp vs Base, -0.46pp vs LastLayer_LMHead_LoRA 0.10105), though beating 3-Shot KV (0.08621, +1.02pp) and Unigram (0.08727, +0.92pp) [P1-01 note: all arms hit max_new_tokens=32 on 40/40 LogiQA questions yielding 0/40 for Base/Full36L/Woodbury/LMHead/3-Shot and 0.125 for Unigram; on the 3 uncapped-format open-ended domains alone, Full36L 0.13400 vs Base 0.13407 (-0.007pp) and Woodbury 0.12858 (-0.55pp vs Base, -0.62pp vs LMHead 0.13474) confirm the same failure]; (4) Warmed live GPU revocation latency 4.460 ms E2E (4.436 ms solve-only > 2.0 ms on L40 for 2304x2304 FP32 Cholesky). Passing physics preserved: 1.0111x paired iso-KV decode (16.163 vs 15.986 ms at exact 966,131,712 B KV reads; prefill 1.0053x) and 0.0 exact weight/logit revocation error from nontrivial merge (merged_weight_diff=0.4141).
