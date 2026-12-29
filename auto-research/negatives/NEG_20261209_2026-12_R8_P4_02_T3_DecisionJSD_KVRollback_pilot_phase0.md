# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R8_P4_02_T3_DecisionJSD_KVRollback_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R8_P4_02_T3_DecisionJSD_KVRollback` / `pilot/phase0`
- **源头论文与轨道**：`T3: Reducing Belief Deviation in Reinforcement Learning for Active Reasoning (ICLR 2026 Oral, arXiv:2510.12264)` ｜ `MobiCom`
- **失败阶段**：`pilot/phase0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 0.3213199932487721}`
- `delta_summary`: `{"f1_pp_vs_fullkv": -28.275613275613274, "em_pp_vs_fullkv": -20.0, "f1_pp_vs_strip_cot": -8.333333333333332, "f1_pp_vs_obs_ent": 0.0, "f1_pp_vs_slide_win": -17.222222222222225, "f1_pp_vs_doc_novelty": 0.0, "f1_pp_vs_title_match": 0.0, "peak_live_kv_bytes_cut_pct_vs_fullkv": 54.18227462337334, "final_live_kv_bytes_cut_pct_vs_fullkv": 80.5163191972048, "auroc_jsd_vs_obs_ent_margin": -0.2407834101382489}`

## 2. 一句话死因与避坑教训
- Verified Phase-0 falsification across all 3 gates on Qwen3-4B BF16 multi-turn active Wikipedia QA (30 dev episodes, 118 FullKV turns: 62 dead / 56 informative, 210 Pass-2 replays, 100% parity, kill_check AUDIT_PASS): (1) Gate 1 FAILED — Matched pre/post-obs Decision-Probe JSD achieved only 0.6599 AUROC (floor >=0.78), losing by -24.08 pp to zero-extra-forward Observation Entropy (0.9006), -19.87 pp to Obs NLL (0.8586), -22.78 pp to zero-GPU DocOverlapNovelty (0.8877), -31.91 pp to zero-GPU PublicTitleMatch (0.9790), and -8.21 pp to RepeatQuery (0.7419), because next-answer-token JSD is structurally blind to intermediate bridge hops on 4-hop comparisons (0.5825 AUROC vs 0.9424 obs_entropy); (2) Gate 2 FAILED — Method cut measured Pass-2 peak live KV storage by 54.18% (137.90 MB vs 300.97 MB FullKV) but collapsed F1 from 31.61% to 3.33% (-28.28 pp vs <=1.5 pp; beaten by SlidingWindow_KV 20.56% F1 @ 183.24 MB and StripAllPriorCoT 11.67% F1) while post-prefill probing incurred 1.90x-2.07x higher peak KV than pre-prefill zero-GPU controls (72.75 MB / 66.65 MB); (3) Gate 3 FAILED — On 12 stratified paired trajectories (4/4/4, 2,307 identical decode steps), 47.41% peak live KV cut yielded 0 decode speedup on L40 (weight-bandwidth-bound at 1-2K ctx: 44.56s vs 44.49s) while 8-tok pre/post probes + 36-layer clone compaction added 6.24% overhead and 1.0618x E2E slowdown (ceiling <=1.05x); Sanity floor also missed (FullKV 31.61% F1 / 23.33% EM vs >=35%/25%).
