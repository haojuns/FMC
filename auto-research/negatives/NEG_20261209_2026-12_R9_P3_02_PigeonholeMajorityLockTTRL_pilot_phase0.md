# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R9_P3_02_PigeonholeMajorityLockTTRL_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R9_P3_02_PigeonholeMajorityLockTTRL` / `pilot/phase0`
- **源头论文与轨道**：`TTRL (NeurIPS 2025, PRIME-RL/TTRL)` ｜ `MobiCom`
- **失败阶段**：`Stage 2A Pilot Phase-0 (Stage A Early-Stop)`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.9333480148872534, "method": 0.9699755082952591}`
- `delta_summary`: `{"a2_rollout_speedup_vs_full": 1.1076681379612836, "a2_kv_mib_sec_cut_vs_full": 0.02823260769258429, "probe_natural_eos_auroc": 0.8159950015620119, "probe_w4a16_g128_auroc": 0.8122461730709153}`

## 2. 一句话死因与避坑教训
- Stage A 实测证伪瓶颈与系统前提（Qwen2.5-3B-Instruct, MATH-500 dev_adapt N=48/16, K=16, T=0.7, 1x L40, kill_check AUDIT_PASS）：尽管 89.6% (43/48) prompt 触发鸽巢多数锁且精确类键一致率 100%，但锁定发生极晚——锁后 straggler token 仅占 3.63%（17,130/471,677，远低于 >=50%），锁后 makespan 步数仅占 16.67%（6,679/40,070，远低于 >=40%，理论零开销上限仅 1.20x）；Stage A2 孤立单题实测加速比仅 1.108x（需 >=1.50x；盲停也仅 1.157x）、物理 KV 驻留仅降 2.82%（需 >=35%），且 natural-EOS forced-answer probe AUROC 仅 0.8160（W4A16-G128 为 0.8122，需 >=0.85；30.4% 最终答对的 straggler 在锁定时强答失败）。按预注册止损规则正确跳过 Stage B。
