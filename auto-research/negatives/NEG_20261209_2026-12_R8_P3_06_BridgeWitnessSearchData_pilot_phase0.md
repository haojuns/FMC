# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R8_P3_06_BridgeWitnessSearchData_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R8_P3_06_BridgeWitnessSearchData` / `pilot/phase0`
- **源头论文与轨道**：`ReSearch: Learning to Reason with Search for LLMs via Reinforcement Learning (NeurIPS 2025, arXiv:2503.19470)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.1522725257023612}`
- `delta_summary`: `{"em_vs_zeroshot_pp": 18.333333333333336, "f1_vs_zeroshot_pp": 22.074074074074073, "em_vs_best_3shot_pp": 1.6666666666666679, "f1_vs_best_3shot_pp": 1.462962962962962, "em_vs_7b_unfiltered_pp": -1.6666666666666643, "em_vs_7b_certified_pp": -1.6666666666666643, "f1_vs_7b_certified_pp": -4.774410774410775, "matched_neff_speedup_x": 7.904822947233484, "full_pool_per_cert_speedup_x": 11.524263589537032, "collection_gpu_vram_saved_bytes": 16828237824}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS) on Qwen2.5-3B-Instruct + N=60 held-out natural MuSiQue 2-hop dev queries (69,910 strictly dev-disjoint corpus chunks, equal N_eff=34 trajectories / 15 LoRA steps): (1) Gate 1 PASSED strongly — 7B unfiltered synthetic QA leaked 76.09% (140/184) under shared k=5 1-hop reformulation probe (77.17% wider k=10), yielding only 34/256 certified tasks in 126.76s at 15.67 GiB peak GPU VRAM, whereas Zero-GPU CPU bridge-witness compilation yielded 50 certified tasks (31 unique bridges, 10.00% wider k=10 leak) at 0 B GPU VRAM and 7.90x matched-N_eff speedup (16.04s vs 126.76s; 11.52x per certified task); (2) Gate 2 & Gate 3 FAILED independently — while Method_CPU_BridgeWitness_Certified_LoRA (21.67% EM / 26.24% F1, 80.0% fmt) transferred strongly over ZeroShot_Base (3.33% EM / 4.17% F1, +18.33pp EM / +22.07pp F1), it missed the HotFold 3-shot RAG kill bar vs ThreeShot_RAG_NoTrain_Synth7B (20.00% EM / 24.78% F1, +1.67pp EM < +2.0pp and +1.46pp F1 < +3.0pp; 8W/7L/45T) and trailed BOTH Synth7B_Plus_Same1HopProbe_LoRA (23.33% EM / 31.02% F1, -1.67pp EM / -4.77pp F1, 90.0% fmt) and Synth7B_Unfiltered_LoRA (23.33% EM / 26.83% F1, -1.67pp EM / -0.59pp F1). Decoupling takeaway: M2 live 1-hop unsolvability certification genuinely improves 7B data (+4.19pp F1, 81.7%->90.0% fmt, 2.17->1.67 hops), whereas M1 rigid Sentence-0 CPU template compilation lacks natural linguistic/relational diversity needed to preserve downstream natural-question accuracy (Cartridges-Cloze-style transfer gap).
