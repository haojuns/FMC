# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P1_CounterfactualToolGuard_pilot`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P1_CounterfactualToolGuard` / `pilot`
- **源头论文与轨道**：`Tool-Guard (ICML 2026, stars=7)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot (kill_check r3 AUDIT_PASS, P0=0)`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.533148, "method": 0.449073, "dev_baseline": 0.564819, "dev_method": 0.538888}`
- `delta_summary`: `{"auroc_vs_lexical": 0.0, "auroc_vs_llm_judge": 0.0, "latency_ratio_vs_base": 0.2785, "iso_budget_matched": false, "gate_components": {"bottleneck_exists": false, "dev_iso_budget_matched": true, "test_iso_budget_matched": false, "auroc_beats_both": false, "iia_and_signal_fail": true, "latency_fail": false}}`

## 2. 一句话死因与避坑教训
- 完整不截断AgentDojo目录上单未选工具投毒对Qwen3-4B有效ASR=0/24(bottleneck_exists=false)；零样本块对角KV导致良性准确率从58.3%暴跌至37.5%且良性IIA误翻率达83.3%(20/24)、峰值显存15.17GiB超12GB画像
