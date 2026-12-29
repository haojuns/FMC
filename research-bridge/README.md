# FMC（Fucking MobiCom）v1.0 Multi-Model Research Bridge（全自动四桥通信底座）

统一跨平台、零手动切模型的 **FMC v1.0**（定版：`2026-12-30`）科研自动化桥接层：你在 **1 个 Antigravity 主窗口（`Gemini 4 Neon XHigh`）** 中与总管交互，后台通过 `bin/` 下 4 个同构 CLI 脚本全自动调度 **Gemini 4 Carbon**（`agy` CLI）、**GPT-6.3 Astra**（Codex CLI）与 **Claude Opus 5.6**（本机 Claude Code CLI `/opt/homebrew/bin/claude`，`claude -p` 非交互只读模式），所有调用均带 SHA-256 哈希溯源与 `.bridge/call_ledger.jsonl` 成本记账。

## 模型默认配置（FMC v1.0）

| 角色 | 运行载体 | 默认模型 / 档位 | v1.0 隔离与可靠性策略 |
| :--- | :--- | :--- | :--- |
| **科研总管 & 对人汇报** | Antigravity 主对话窗口 | `gemini-4-neon-xhigh` | 唯一对人界面，通过 `advance_stage.py` 推进阶段 |
| **长程战略规划师** | `bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 独立 `.agy_cli.lock` `fcntl.flock` 进程锁（不再与 `agy-gatekeeper` 争锁）+ 按 `task_type` 拆会话文件 + 支持 `--opus-verdict` 硬约束继承与 `--consumed-test-ids` 防测试集复用 |
| **学术力度与关口终审** | `bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（默认 `--effort high`；支持 `CLAUDE_BIN` / `CLAUDE_GATEKEEPER_MODEL` / `CLAUDE_GATEKEEPER_EFFORT` 覆盖） | 强制纯只读、禁工具（`--tools ""`）、禁联网、禁技能与定制配置（`--disable-slash-commands --safe-mode`）、不写会话历史（`--no-session-persistence`）+ 独立 `.claude_cli.lock` `fcntl.flock` 锁 + 55,000 字符护栏 + JSON Schema 强校验 + 支持 `stage1c_screen`（两问 Deletion Test + `MECH` 保护 + `server_gpu_only` 分流）、`spec_fairness`（按需）、`r1_to_r2`（含 `PIVOT` exit `5`）、`final_triage`、`tiebreak` |
| **硬核代码与实验执行** | `bin/codex-worker` | `gpt-6.3-astra`（默认 `max`） | `Popen` 流式落盘秒存 `session_id`（超时不丢 `--resume`）+ `--require-precheck-pass` 校核 `spec_sha256` + 配合 `remote_job.py --bind-files` 解耦远端 GPU 与代码溯源 |
| **独立对抗审稿人** | `bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 `max`：`precheck` / `kill_check` / `postcheck`） | 拷贝至 `/tmp` 隔离快照只读审计（杜绝跨目录读取，并自动挂载 `_whitelist/ENGINEERING_PITFALLS.md`）+ `_r{N}.json` 轮次计数（超限返 exit `3` 交 `tiebreak`）+ `audit_index.json` 哈希绑定 + 支持 `precheck` / `postcheck` / `kill_check` |

## 目录结构

- `bin/agy-strategist`：第一性原理发散脑暴、分叉、耦合、约束继承重排（输出 `.bridge/strategist_output_<task>.{json,md}`，不写覆盖别名）
- `bin/agy-gatekeeper`：高杠杆学术关口裁决（输出 `.bridge/opus_verdict_<gate>.{json,md}`，不写覆盖别名）
- `bin/codex-worker`：流式持久化会话执行器（输出 `.bridge/worker_meta.json` 与 `worker_session_id.txt`）
- `bin/codex-auditor`：快照隔离编号审计员（输出 `.bridge/audit_report_<phase>_r{N}.json` 与 `audit_index.json`）
- `schemas/`：
  - `strategist_brainstorm.schema.json`（4 条第一性原理追问轴 + 两问删除检验 + `verifiability`）
  - `strategist_plan.schema.json`
  - `opus_stage1c_screen.schema.json`（含 `KEEP_QUICK_FALSIFY_30M`、`DEFER_NOT_SERVER_VERIFIABLE` 与 `killed_as_crowded_or_weak`）
  - `opus_spec_review.schema.json`
  - `opus_verdict.schema.json`（含 `PIVOT` 裁决态与 `hard_constraints_for_next_round` / `required_kill_thresholds`）
  - `audit_report.schema.json`（含 `kill_check` 止损有界审计阶段）

## 退出码速查
- `codex-auditor`：`0`=`AUDIT_PASS`、`2`=`AUDIT_REJECT`、`3`=`TIEBREAK_REQUIRED`（达最大轮次）、`124`=超时
- `agy-gatekeeper`：`0`=`PROCEED`、`2`=`REVISE`、`3`=`DOWNGRADE_TMC`、`4`=`DISCARD`、`5`=`PIVOT`、`124`=超时
