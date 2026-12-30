# FMC（Fucking MobiCom）v2.0 Multi-Model Research Bridge（全自动四桥通信底座）

统一跨平台、零手动切模型的 **FMC v2.0**（定版：`2026-12-30`）科研自动化桥接层：你在 **1 个 Antigravity 主窗口（`Gemini 4 Neon XHigh`）** 中与总管交互，后台通过 `bin/` 下 4 个同构 CLI 脚本全自动调度 **Gemini 4 Carbon**（`agy` CLI）、**GPT-6.3 Astra**（Codex CLI）与 **Claude Opus 5.6**（本机 Claude Code CLI `/opt/homebrew/bin/claude`，`claude -p` 非交互只读模式），所有调用均带 SHA-256 哈希溯源与 `.bridge/call_ledger.jsonl` 成本记账。

## 模型默认配置（FMC v2.0）

| 角色 | 运行载体 | 默认模型 / 档位 | v2.0 隔离与可靠性策略 |
| :--- | :--- | :--- | :--- |
| **科研总管 & 对人汇报** | Antigravity 主对话窗口 | `gemini-4-neon-xhigh` | 唯一对人界面，通过 `advance_stage.py` 推进阶段 |
| **长程战略规划师** | `bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 独立 `.agy_cli.lock` `fcntl.flock` 进程锁 + 按 `task_type` 拆会话文件 + 递归 Draft-07 子集 JSON Schema 强校验 + 相对路径防撞 `inputs_sha256` + 双轨脑暴轴与两模块 5 条标准 + `--opus-verdict` / `--consumed-test-ids` 硬约束继承 |
| **学术力度与关口终审** | `bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（默认 `--effort high`；支持环境变量覆盖） | 纯只读、禁工具（`--tools ""`）、禁联网、禁技能与定制配置、不写会话历史 + 独立 `.claude_cli.lock` + **120,000 字符上限** + 默认 `--timeout 900` + `server_and_jetson` 模式（Jetson 等效手机 + Kollect 式 UbiComp 探索）+ **彻底删除 TMC 降级档** + 强一致性锁（`PROCEED` 必过宏观四问 + `passes_method_bar=true` + 轨道一致；`final_triage` 仅允许 `PROCEED`/`DISCARD`） |
| **硬核代码与实验执行** | `bin/codex-worker` | `gpt-6.3-astra`（默认 `--effort max`） | 切换标准 `--effort` 参数 + 默认 `--timeout 2400` + 流式秒存 `session_id`（超时不丢 `--resume`）+ `--require-precheck-pass` 校核 `spec_sha256` + 配合 `remote_job.py --bind-files` 执行前校验代码溯源 |
| **独立对抗审稿人** | `bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 `--effort max`） | 拷贝至 `/tmp` 隔离快照只读审计（符号链接防逃逸 + 自动剔除 `worker_last_message*` + 挂载 `_whitelist/ENGINEERING_PITFALLS.md`）+ 仅扫描实际执行命令防 stdout 误报越界 + 硬轮次上限（`precheck ≤ 2`、`postcheck ≤ 2`、`kill_check ≤ 1`，超限调用前直接 exit `3` 防死循环，仅 `--after-tiebreak` 解锁）+ `audit_index.json` 权威记录 `effort`/`max_rounds`/`execution_id`/`isolation_violations` |

## 目录结构

- `bin/agy-strategist`：双轨第一性原理发散脑暴、分叉、耦合（含 5 条模块标准）、约束继承重排
- `bin/agy-gatekeeper`：高杠杆学术关口裁决（`stage1c_screen` / `spec_fairness` / `r1_to_r2` / `final_triage` / `tiebreak`）
- `bin/codex-worker`：流式持久化会话执行器（输出 `.bridge/worker_meta.json` 与 `worker_session_id.txt`）
- `bin/codex-auditor`：快照隔离防死循环审计员（输出 `.bridge/audit_report_<phase>_r{N}.json` 与 `audit_index.json`）
- `schemas/`：
  - `strategist_brainstorm.schema.json`（MobiCom 4 轴 + UbiComp 4 轴 + 两问删除检验 + `verifiability`）
  - `strategist_plan.schema.json`
  - `opus_stage1c_screen.schema.json`（零 TMC、含 `evidence_mode`、`offline_trace_ok`、`jetson_ok`、`KEEP_QUICK_FALSIFY_30M` 与 `DEFER_NOT_SERVER_VERIFIABLE`）
  - `opus_spec_review.schema.json`（仅 `MobiCom` / `UbiComp` / `Discard`）
  - `opus_verdict.schema.json`（零 TMC、`macro_paper_quality_check` 含 `track_metric_fit`、`PIVOT` 裁决态与硬约束输出）
  - `audit_report.schema.json`（含 `precheck` / `postcheck` / `kill_check`）

## 退出码速查
- `codex-auditor`：`0`=`AUDIT_PASS`、`2`=`AUDIT_REJECT`、`3`=`TIEBREAK_REQUIRED`（达最大轮次或未解僵局）、`124`=超时
- `agy-gatekeeper`：`0`=`PROCEED`、`2`=`REVISE`、`4`=`DISCARD`、`5`=`PIVOT`、`124`=超时（v2.0 已彻底删除旧版 `3=DOWNGRADE_TMC`）
