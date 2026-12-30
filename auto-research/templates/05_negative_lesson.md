# 负样本与失败路线沉淀：`{{NEGATIVE_ID}}`

- **日期**：`{{DATE}}`
- **关联 Idea / 路线**：`{{IDEA_ID}}` / `{{ROUTE_ID}}`
- **源头论文与轨道**：`{{SOURCE_PAPER}}` ｜ `{{TRACK}}`
- **失败阶段**：`Stage 1D` / `Pilot Phase-0` / `Pilot Gate` / `Round 1` / `Round 2` / `Final Triage`
- **metrics_sha256**：`{{METRICS_SHA256}}`
- **revoked**：`false` *(若事后查出为 P0 工程 Bug 误杀，用 `advance_stage.py revoke-negative {{NEGATIVE_ID}} --reason ...` 原地标为 `true`)*

## 1. 关键实测数字（仅放经 `kill_check` / `postcheck` `AUDIT_PASS` 的有效机器产物；工程崩溃与 `decision_valid=false` 禁止入库）
- `bottleneck_exists`:
- `kill_condition_triggered`:
- `latency_source`:
- `delta_summary`:

## 2. 一句话死因与根因归类（多选）
- **一句话死因**：
- [ ] 移动端瓶颈实测幅度过小 / 不成立
- [ ] 被极简启发式（`deadliest_trivial_baseline`）或近邻简单适配（`simple_adaptation_baseline`）拿到 90%+ 收益
- [ ] 辅助模块自身开销（计算/内存/冷启动）抵消收益
- [ ] 精度或长程任务成功率塌陷 / 尾延迟严重恶化
- [ ] 强依赖不现实的移动端假设（闭世界、脱离 OS 现状）
- [ ] 双机制拼盘（违背两模块 5 条标准）或单模块对主指标无净收益
- [ ] Stage 1D 被已有顶会工作正面撞车（`SCOOPED_KILL`）

## 3. 给未来 Agent 的避坑规则（写入 Carbon 下一轮输入）
- 未来遇到哪类场景时，**不要再尝试**哪种做法：
- 如果未来要绕开这个死胡同，**应该朝哪个正交方向转**：
- 是否需要新增一条静态 tripwire 到 `prompts/ENGINEERING_PITFALLS.md` / `check_run_guards.py --mode code_lint`？`[是/否]`
