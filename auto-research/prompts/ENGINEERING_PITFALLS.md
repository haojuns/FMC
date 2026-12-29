# 工程踩坑可机检护栏清单（Engineering Pitfalls Registry，上限 15 条）

> **维护规则**：本清单仅收录**已真实发生且可机检/可复核的硬工程坑**，严格控制在 **≤ 15 条**，每条固定使用 `症状 | 根因 | tripwire` 三栏格式。新增条目须同步在 `guardrails/check_run_guards.py --mode code_lint` 注册静态检查或在 `codex-auditor` 审计快照 `_whitelist/` 中挂载核验。

| ID | 症状 | 根因 | tripwire |
| :--- | :--- | :--- | :--- |
| `PIT-01` | INT4 / 空骨架冷加载后模型输出乱码或单字（如 `'I'`），且 `load_state_dict(strict=True)` 零报错 | PyTorch `torch.device("meta")` + `to_empty()` 不会初始化非持久化缓冲区（`persistent=False`，如 `Qwen3RotaryEmbedding.inv_freq`），导致 RoPE 频率矩阵残留未初始化显存垃圾 | `code_lint` 规则 `meta_to_empty_missing_rotary_emb`：脚本同时出现 `.to_empty(` 与 `.load_state_dict(` 且缺失 `rotary_emb` 重建逻辑时直接阻断；并要求冷加载后跑 1 条可读英语短句自测 |
| `PIT-02` | 启用内存跟踪后被测臂端到端延迟虚高 `+200%–+400%`，触发假性延迟超标止损 | `tracemalloc` 会拦截全部 Python/NumPy 分配与高频逐层回调；与 `time.perf_counter()` / `time.monotonic()` 混在同一计时区间内直接污染延迟口径 | `code_lint` 规则 `tracemalloc_in_latency_timing`：同一函数或重叠区间内 `tracemalloc.start()` 活跃期间（或调用 `get_traced_memory` / `reset_peak` 与 `perf_counter` 交错）直接报错；必须将延迟测速与内存峰值跟踪拆为独立两趟 |
| `PIT-03` | 无上限或长历史基线准确率异常塌陷（如 78/80 题丢失最新事实），制造虚假 `+10pp` 领先假象 | 调用 `tokenizer(..., truncation=True)` 隐式截断，或对输入 token / 对话正文做硬编码前缀切片（如 `[:2048]`、`[:240]`），将按时间排序位于尾部的最新记忆或问题截掉 | `code_lint` 规则 `implicit_truncation_or_fixed_slice`：命中 `truncation=True`、`encode(...)[...]` 硬切片或对输入正文/token 列表做无保护定长切片时直接阻断；必须按模型原生 `max_position_embeddings` 校验并断言 `truncated_count == 0` |
