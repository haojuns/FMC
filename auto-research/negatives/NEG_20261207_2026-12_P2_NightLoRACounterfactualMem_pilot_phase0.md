# 负样本与失败路线沉淀：`NEG_20261207_2026-12_P2_NightLoRACounterfactualMem_pilot_phase0`

- **日期**：`2026-12-07`
- **关联 Idea / 路线**：`2026-12_P2_NightLoRACounterfactualMem` / `pilot/phase0`
- **源头论文与轨道**：`E-mem (ICML 2026, dog-last/E-mem)` ｜ `UbiComp`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 0.1525, "method": 0.1527}`
- `delta_summary`: `{"lora_vs_zeroshot_recurring_recall_delta": 0.074, "lora_recurring_minus_rare_recall_gap": 0.1172, "matched_uncapped_store_vs_best_trivial_combined_f1_headroom": 0.2618, "matched_uncapped_store_vs_freq_rare_f1_headroom": 0.2516, "freq_vs_lru_cap15_combined_f1_delta": -0.0058, "cap15_vs_uncapped_e2e_speedup": 4.208, "cap15_vs_uncapped_prefill_speedup": 7.582}`

## 2. 一句话死因与避坑教训
- Gate 1 falsified on clean dev-only rerun (locomo_dev3.json, kill_check AUDIT_PASS, 0 P0, 0 P1, provenance_status=OK): 1-pass Qwen3-4B nightly LoRA on raw multi-session LoCoMo transcripts yields only 24.86% retrieval-free recurring token recall (<30% gate, +7.40pp vs zero-shot <+10pp gate) and 19.54% F1 vs 56.38% BM25+LoRA retrieval, with severe speaker-attribute confusion and factual hallucination. Safe parametric eviction of recurring conversational episodes into 4B LoRA weights is falsified.
