---
name: fmc
description: >-
  Run and operate FMC (Fucking MobiCom), the evidence-first multi-model research
  harness for Mobile Computing and On-device Agent Adaptation papers (MobiSys /
  MobiCom / SenSys / UbiComp / TMC). Use this skill whenever the user mentions
  "FMC", "Fucking MobiCom", "科研骨架", "实证骨架", wants to apply our multi-model
  research framework to a new idea or an existing active project, or asks to run
  CCF-A paper discovery, Stage 1C/1D scoop-check, Phase-0 bottleneck gating,
  30-minute Pilot falsification, SHA-bound remote GPU jobs, isolated
  precheck/postcheck/kill_check audits, code_lint checks, or Opus gatekeeping.
---

# FMC（Fucking MobiCom）v1.0 科研实证骨架使用指南

FMC v1.0（定版：`2026-12-30`）是一套**证据优先、先宏观后细节、机械护栏驱动**的多模型科研流水线：不用纯 Prompt 祈祷，而是用不可绕过的状态机（`advance_stage.py` + `check_run_guards.py`）、`/tmp` 物理隔离审计、SHA-256 代码/规格/指标全链路防伪和远程 GPU 异步解耦，把“前提是否成立、结果是否真实、究竟是实现 Bug 还是科学失败”卡死成可复核的硬证据。

- **版本状态**：**FMC v1.0**（定版：`2026-12-30`；已同步至 `auto-research/` + `research-bridge/` + 全局 `fmc` Skill，17/17 回归测试锁定）
- **骨架根目录（`FMC_ROOT`）**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/科研skills/auto-research`
- **四桥根目录（`BRIDGE_ROOT`）**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/科研skills/research-bridge`
- **已验证顶会论文去重台账**：[VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md)（抓取新论文时默认自动排除，避免重复验证）
- **验证环境**：主力为远程学校 GPU 服务器（`cityu` / `cityu_2`），**不做物理手机/真人实验**（最多在 Jetson 端验证），**严禁调用外部付费 API**（评测与推理使用本地开源模型）。

---

## 1. 五角色 × 三族制衡分工（FMC v1.0）

FMC 刻意维持 **Gemini + GPT + Claude** 三族制衡，所有 GPT 角色统一采用 **`gpt-6.3-astra max`** 满血推理档，并通过 `/tmp` 物理隔离与三族分权避免同模型盲区与“自己仲裁自己”：

| 角色 | 入口 | 默认模型与档位 | 职责 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | 当前 Antigravity 窗口 | `Gemini 4 Neon XHigh` | 调度全流程、Stage 1B 第一路脑暴、Stage 1D 查重调度、对人汇报与拍板汇总 |
| **长程战略规划师** | `research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 第一性原理独立脑暴（`brainstorm`）、正交分叉（`branch_plan`）、双机制耦合（`coupling_design`）、继承 Opus 硬约束的失败重排（`failure_replan`） |
| **硬核执行引擎** | `research-bridge/bin/codex-worker` | `gpt-6.3-astra`（默认 **`max`**） | 写/改实验脚本、过 `code_lint`、通过 `remote_job.py --bind-files` 跑远端 GPU 任务并修复审计 P0 |
| **独立对抗审稿人** | `research-bridge/bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 **`max`**：`precheck` / `kill_check` / `postcheck`） | 拷贝至 `/tmp` 只读隔离快照审计（自动挂载 `_whitelist/ENGINEERING_PITFALLS.md`），绑定 `spec_sha256` 与产物哈希 |
| **学术力度与关口终审** | `research-bridge/bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（默认 `effort=high`，支持 `CLAUDE_BIN` / `CLAUDE_GATEKEEPER_MODEL` / `CLAUDE_GATEKEEPER_EFFORT` 覆盖） | 纯只读禁工具/禁会话持久化 + 独立 `.claude_cli.lock`（不与 `agy-strategist` 争锁）；**先宏观后细节（Macro-First）**后置验证：Stage 1C 全量筛选（Problem 实用性 / Minimal Effective Design / 近邻为何不能简单适配 + 两问 Deletion Test / PhD Scope）、`r1_to_r2`、`final_triage`、`tiebreak`、`spec_fairness`（任意宏观门失败机械禁 `PROCEED`） |

---

## 2. 先选入口模式：存量项目接入 vs 从零选题

**切忌机械从头跑全套。** 接到任务先判断项目所处状态，选对应入口：

### 模式 A：存量项目接入（把 FMC 套到正在推进的项目）
在 `auto-research/runs/<project_id>/` 建独立跟踪目录（或按项目现状绑定目录；若不走 `init_idea_run.py`，顺手把基础顶会源论文登记进 [VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md) 防止后续重复抓取），按当前卡点切入最小必要环：

1. **已有 Idea / 动机，还没写完整方法**：
   - 先跑 **Stage 1D `scoop_check.json`**（针对 1–3 个核心模块 + 整体组合对抗查重，过 `--mode scoop_check`）；
   - 再写 **≤300 行的 `pilot/phase0/`**（只跑原基线 + 最致命极简基线，**禁止写方法代码**），先证明未截断负载下 `bottleneck_exists == true` 再动工写方法，避免白写 2000 行代码。
2. **已有代码和实验在调点，或怀疑掉点 / 准备投稿前自查**：
   - 先对实验脚本跑 `check_run_guards.py --mode code_lint <script.py>`，拦截已知静默地雷（`to_empty()` 漏重建 `rotary_emb`、`tracemalloc` 混进延迟计时、隐式截断丢最新上下文）；
   - 远程提交一律走 `remote_job.py submit --bind-files <script.py>`，用 SHA-256 锁死“本地审计代码 == 服务器实跑代码”；
   - 跑 `codex-auditor <route_dir> --task-file task_spec.md --phase postcheck`（默认 `gpt-6.3-astra` `max`）或止损时跑 `--phase kill_check`（默认 `max`），机械区分**实现 Bug**还是**方法本身不行**。
3. **已有初版 M1，想加深双机制厚度冲 MobiSys / MobiCom / SenSys / UbiComp**：
   - 先做**残余瓶颈实测诊断**，把实测数据送 `agy-strategist --task-type coupling_design` 设计自然长出的 M2（拒绝无因果模块堆砌）；
   - 新增 M2 后必须刷新 `scoop_check.json`（否则 guard 触发 `BLOCKED_SCOOP_STALE_M2`）；
   - 在 `trace_ledger.json` 登记过的旧测试集之外切全新 `heldout_test`，跑齐 `Base / +M1 / +M2 / +M1+M2` 与关键阈值 INT4 复核 → `postcheck`（`max`）→ `Opus final_triage`。

### 模式 B：从零选题全流程（Stage 1A → Stage 5）
保持 **2+1 低打扰人类介入模式**（仅在 **★ 介入点 ① 选种拍板**、**★ 介入点 ② 终局定档** 以及 **③ 僵局/超预算异常** 时打扰用户）：

1. **Stage 1A（源头抓取 + 已验论文自动去重）**：`fetch_ccfa_candidates.py` 只抓 CCF-A 明确录用、GitHub **Star ≥ 20** 且含真实代码的论文，并**默认读取 [VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md) 自动剔除所有已验证/已筛查过的顶会论文**（按 arXiv Base ID、GitHub `owner/repo` 与规范化标题三重匹配，在调 GitHub API 前直接过滤省配额），输出零诱导 `source_brief.md` 并过 `--mode source_brief`。
2. **Stage 1B（零诱导双盲脑暴 — 仅前置两条轻戒律）**：按 `prompts/brainstorm_triggers.md` 的 4 条第一性原理追问轴，Neon 主控与 `agy-strategist --task-type brainstorm`（Carbon）独立产出完整卡片；前置只强调**真实痛点锚定**与**最小有效设计意识**，**刻意不前置审稿防御清单/Related Work 逐篇辩护**，避免引导性圆谎与扼杀 Wild-Card。
3. **Stage 1C（后置先宏观后细节全量筛选 → ★ 介入点 ①）**：合并未排名全量卡片送本机 `claude -p` 纯只读隔离的 `agy-gatekeeper --gate stage1c_screen`（Claude Opus 5.6 High）。**先宏观三问**（`problem_significance_ok` / `minimal_effective_design_ok` / `simple_adaptation_rebuttal_ok` + 提取 `simple_adaptation_baseline`）再做两问 Deletion Test + PhD Scope + `MECH` 保护 + `server_gpu_only` 分流；过 `--mode stage1c` 后向用户呈交幸存清单。
4. **Stage 1D（靶向查重 + 简单适配失效验证）**：仅对用户拍板的 1–3 个候选，运行 `init_idea_run.py`（传 `--source-paper` 自动幂等登记进 `VERIFIED_PAPERS.md`，并把 `deadliest_trivial_baseline` 与 `simple_adaptation_baseline` 同步下沉进 Pilot），再生成 `<run_root>/scoop_check.json`（含 `simple_adaptation_barriers` 解释最近邻相关工作为何不能简单适配）并通过 `--mode scoop_check`。
5. **Stage 2A → 2B（Phase-0 瓶颈门 → Pilot 三合一证伪）**：先过 `pilot/phase0/` 验 `bottleneck_exists=true`；再完善 `pilot/task_spec.md` → `precheck`（exit `0`，默认 `max`）→ `dispatch-worker`（默认 `max`）→ `postcheck`（默认 `max`）或 `kill_check`（止损确认无 Bug 后自动 `record-negative` 写入 `negatives/INDEX.md`）。
6. **Stage 3–5（Round 1 赛马 → Round 2–3 M1+M2 耦合收敛 → ★ 介入点 ② 终局定档）**：通过 `advance_stage.py run-gatekeeper` 推进 `r1_to_r2` 与 `final_triage`，按绑定哈希的 `AUDIT_PASS (max)` 产物生成一页式 `final/EXECUTIVE_BRIEF.md`。

---

## 3. 不可逾越的核心红线（Why It Matters）

- **唯一推进入口**：派发 Worker、止损归档和过关口一律走 `scripts/advance_stage.py`，不口头绕过；`precheck` 未返回 `0` 或 `spec_sha256` 变更后未重审，禁止启动 Worker。
- **代码溯源不断链**：所有远端 GPU 实验必须经 `remote_job.py submit --bind-files` 执行，并在 `metrics.json` 写入 `code_sha256` 与 `runtime_env`，防止“审计代码与实跑代码货不对板”。
- **晋级与诊断彻底分离**：`--intent promote` 要求至少 1 条 `AUDIT_PASS` 且 `kill_condition_triggered=false` 的路线；失败或 `KILLED` 路线只能走 `--intent diagnose` 做 `PIVOT` / `DISCARD` / `failure_replan`。
- **等预算 ±10% 与实测口径**：`metrics.json` 必须包含 `bottleneck_exists`、`latency_source`（`measured_gpu`，禁用纸上公式冒充实测）、`kv_bytes_read_frac`、`iso_budget_axis`、`evaluated_trace_ids`、`split`、`task_level_metric_included`。
- **测试集一次性使用**：凡评估过的 `heldout_test` ID 写入 `trace_ledger.json`，严禁在后续轮次或 `failure_replan` 复用同一批测试 ID 调参。
- **先宏观后细节（反 Auto-Research 技术细节盲区）**：`agy-gatekeeper` 在 `stage1c_screen`、`r1_to_r2` 与 `final_triage` 必须先审宏观三问——① Problem 是否 meaningful/important/practical；② Design 是否是 **Minimal Effective Design**（不过分复杂、与 Challenge 1-对-1 对应、specific to 目标应用场景、无 simpler/more intuitive alternative）；③ Closely related work 为何**不能被简单适配**——任一失败即机械禁止 `PROCEED`（哪怕技术细节与消融表看似无懈可击）。
- **已验证论文自动去重**：寻找新顶会论文前必须经过 [VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md) 去重（`fetch_ccfa_candidates.py` 默认开启 `--exclude-ledger`；新 run 经 `init_idea_run.py --source-paper ...` 自动回写登记；仅当明确要复验历史论文时才手动删行或传 `--no-exclude-ledger`）。
- **Bug vs Science 分离**：任何 `KILLED` 路线必须过 `codex-auditor --phase kill_check`；若返 `AUDIT_REJECT` 且发现 P0 实现 Bug，必须修 Bug 重跑后再下结论，严禁把 Bug 误杀写进 `negatives/INDEX.md`。
- **终局紧盯端到端主指标**：探索期可先做可行原型，但迭代收尾时，每个独立模块都必须在核心主指标（如真实端到端 Latency）上给出实打实的净收益，不拿功耗、显存等辅助指标替主指标无效的模块找补。
- **大白话 + 小例子汇报，给清判据再拍板**：阶段汇报与方案取舍时，少堆黑话，用直观语言配一个具体小例子讲清原理和怎么 work（如有权衡则说明代价与收益），并如实列出优缺点与风险判据，方便研究者直接做决定。

---

## 4. 高频命令速查（在 `auto-research/` 目录下执行）

```bash
# 0. 全量回归自测（改任何骨架脚本后必跑）
python3 -B scripts/self_test_harness.py

# 1. Stage 1A: 抓取 Star>=20 开源 CCF-A 新论文（默认自动排除 VERIFIED_PAPERS.md 中已验论文）
#    可选：--exclude-scope gpu_only（仅排除已跑 GPU 的论文）或 --no-exclude-ledger（临时关闭去重）
python3 -B scripts/fetch_ccfa_candidates.py --only-ccf-a --only-open-source \
  --verify-github --min-stars 20 --emit-source-briefs ideas/<batch>/
python3 -B guardrails/check_run_guards.py --mode source_brief ideas/<batch>/<paper>/source_brief.md

# 2. Stage 1C: Opus 全量筛选 + 机械守卫
../research-bridge/bin/agy-gatekeeper ideas/<batch> --gate stage1c_screen \
  --checkpoint ideas/<batch>/ALL_UNRANKED_CARDS.md
python3 -B guardrails/check_run_guards.py --mode stage1c ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json

# 3. 初始化运行目录（传 --source-paper 自动登记进 VERIFIED_PAPERS.md）+ Stage 1D 靶向查重核验
python3 -B scripts/init_idea_run.py <idea_id> --title "<Title>" --track MobiCom \
  --source-paper "<Paper Title (Venue 2026, arXiv:XXXX.XXXXX, https://github.com/org/repo)>" \
  --stage1c-json ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json --candidate-id <CID>
python3 -B guardrails/check_run_guards.py --mode scoop_check runs/<idea_id>/scoop_check.json \
  --expected-idea-id <idea_id>

# 4. 代码静态排雷 + 规格守卫 + Precheck（GPT-6.3 Astra max）
python3 -B guardrails/check_run_guards.py --mode code_lint runs/<idea_id>/pilot/run_pilot.py
python3 -B guardrails/check_run_guards.py --mode spec --is-pilot runs/<idea_id>/pilot/task_spec.md
../research-bridge/bin/codex-auditor runs/<idea_id>/pilot \
  --task-file runs/<idea_id>/pilot/task_spec.md --phase precheck

# 5. 唯一状态机派发 Worker（默认 GPT-6.3 Astra max；自动校验 Phase-0 / Scoop-Check / Precheck SHA）
python3 -B scripts/advance_stage.py dispatch-worker runs/<idea_id>/pilot \
  --task-file task_spec.md --allow-network

# 6. 远端 GPU 异步提交（强制 --bind-files 绑定脚本 SHA-256）/ 轮询 / 拉取
python3 -B scripts/remote_job.py submit --host cityu_2 --gpu 0 \
  --remote-dir /home/chefang9/proj/<dir> --job-name <name> \
  --state-dir runs/<idea_id>/pilot/.bridge \
  --bind-files runs/<idea_id>/pilot/run_pilot.py \
  --cmd "<remote python command>"
python3 -B scripts/remote_job.py poll --job-file runs/<idea_id>/pilot/.bridge/remote_job_<name>.json --wait
python3 -B scripts/remote_job.py fetch --job-file runs/<idea_id>/pilot/.bridge/remote_job_<name>.json \
  --local-dir runs/<idea_id>/pilot --files metrics.json run.log split_manifest.json per_sample_results.jsonl trace_ledger.json

# 7. 完工独立审计（postcheck / kill_check 全阶段默认 GPT-6.3 Astra max）+ 路线守卫
../research-bridge/bin/codex-auditor runs/<idea_id>/pilot \
  --task-file runs/<idea_id>/pilot/task_spec.md --phase postcheck
python3 -B guardrails/check_run_guards.py --mode route \
  --trace-ledger runs/<idea_id>/trace_ledger.json runs/<idea_id>/pilot

# 8. 认证止损归档 / 关口推进
python3 -B scripts/advance_stage.py record-negative runs/<idea_id> runs/<idea_id>/pilot \
  --stage pilot --source-paper "<Paper>" --reason "<Evidenced root cause>"
python3 -B scripts/advance_stage.py run-gatekeeper runs/<idea_id> \
  --gate r1_to_r2 --stage round1 --checkpoint runs/<idea_id>/round1/CHECKPOINT.md --intent promote
```

**常用退出码**：
- `codex-auditor`：`0` = `AUDIT_PASS`，`2` = `AUDIT_REJECT`（修 P0 重审），`3` = `TIEBREAK_REQUIRED`（超最大轮次，立刻拉起 `agy-gatekeeper --gate tiebreak`），`124` = 超时。
- `agy-gatekeeper`：`0` = `PROCEED`，`2` = `REVISE`，`3` = `DOWNGRADE_TMC`，`4` = `DISCARD`，`5` = `PIVOT`，`124` = 超时。

---

## 5. 远程 GPU 服务器与工程纪律

- **上卡前先查 `nvidia-smi`**：`cityu_2` 上严禁触碰他人正在使用的 GPU（例如他人常驻占用的卡）；所有超过 2 分钟的任务一律走 `remote_job.py` 后台 `nohup`，不依赖前台 SSH 不断线。**长任务报备边界**：服务器 GPU 任务直接后台运行，大于 1 小时无需报备；端侧不做手机实测，最多在 Jetson 上测试，Jetson 上预计超过 **2.5 小时** 的任务须提前报备，以内可自主执行。
- **环境路径**：在 `cityu_2` 上运行本地 venv 时注意按需携带 `LD_LIBRARY_PATH=/opt/anaconda3/envs/fangmumu-3.12/lib:${LD_LIBRARY_PATH:-}`，跑完后清理临时 `smoke_run*` 与 `__pycache__`。
- **新工程坑沉淀**：若 `postcheck` / `kill_check` 抓出新的静默工程 Bug，先修复重跑，再按 `症状 | 根因 | tripwire` 补入 `prompts/ENGINEERING_PITFALLS.md`（上限 15 条，能静态检查的下沉到 `code_lint`）。

---

## 6. 按需查阅的深度规范（Progressive Disclosure）

执行具体环节时，按需读取对应文件（勿一次性全读撑爆上下文）：
- 完整 6 阶段规程与 10 条红线：`auto-research/HARNESS_SOP.md`
- 模型、PhD Scope 矩阵与阈值总表：`auto-research/config/pipeline.yaml`
- 已踩过的工程地雷与 tripwire：`auto-research/prompts/ENGINEERING_PITFALLS.md`
- 审计攻击重点与防死循环规则：`auto-research/prompts/adversarial_audit_checklist.md`
- 第一性原理脑暴 4 轴与 Stage 1C 标准：`auto-research/prompts/brainstorm_triggers.md`
- 已验证顶会论文去重台账（新抓取自动剔除）：[VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md)
- 历史科学负结果库（防重蹈覆辙）：`auto-research/negatives/INDEX.md`
- 各阶段标准模板：`auto-research/templates/`（`01`–`05`）
