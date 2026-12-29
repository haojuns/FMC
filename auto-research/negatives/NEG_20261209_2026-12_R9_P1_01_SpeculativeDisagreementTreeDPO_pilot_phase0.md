# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P1_01_SpeculativeDisagreementTreeDPO_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P1_01_SpeculativeDisagreementTreeDPO` / `pilot/phase0`
- **源头论文与轨道**：`Speculative Actions (ICLR 2026 Oral, arXiv:2510.04371v2)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `True`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"g4_vs_single_physical_kv_ratio": 4.0085, "method_physical_kv_ratio_vs_g4": 0.3736, "method_whole_process_vram_ratio_vs_g4": 1.0019, "yield_ratio_incl_startup_vs_random": 1.9985, "yield_ratio_steady_state_vs_random": 2.0087, "yield_ratio_incl_startup_vs_entropy_bpo": 1.4899, "dev_em_delta_method_vs_base": -0.0625, "dev_em_delta_method_vs_3shot_rag": 0.0, "dev_em_delta_method_vs_random_dpo": -0.05}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, route=GUARD_PASS, provenance_status=OK) on Qwen2.5-7B-Instruct + Qwen2.5-1.5B-Instruct across strictly disjoint N=80 train_collect / N=80 dev_eval HotpotQA hard (12,515/12,476 Wiki passages, 0 truncations, 112/112 LoRA target tensors SHA-256 preserved): 7/11 gates passed including physical KV cut to 37.36% of G=4 (231.22 vs 618.84 MiB), hardware-enforced <=24 GiB partition fit (20,042.25 MiB net inside 24,575.56 MiB partition), and 1.49x pair yield/GPU-min vs Entropy BPO (3.7622 vs 2.5252), BUT 4/11 gates failed decisively: (1) Phase-0A yield vs RandomTurn hit 1.9985x incl. startup (2.0087x steady-state: 33 pairs/526.29s vs 16/509.96s), missing >=2.2x, while batched Baseline_Independent_G4 crushed Method on throughput (41 pairs/369.21s = 6.6628 vs 3.7622 pairs/GPU-min, 1.77x faster) at equal whole-process VRAM (20,004.25 vs 20,042.25 MiB because 2,944 MiB resident 1.5B weights cancel the 387.6 MiB KV savings); (2) Phase-0B equal-budget 24-step/96-presentation LoRA DPO on off-policy 1.5B-vs-7B disagreement pairs degraded dev accuracy to 42.50% EM / 52.05% F1 (34/80), losing -6.25pp EM / -4.79pp F1 vs ZeroShot_Actor_Base (48.75% / 56.84%), -5.00pp EM vs DPO_From_RandomTree (47.50% / 53.87%), -3.75pp EM vs DPO_From_Independent_G4 (46.25% / 56.85%), and tying Deadliest_2_ThreeShot_RAG_NoTrain (42.50% / 52.44%, 17.78x prompt KV).
