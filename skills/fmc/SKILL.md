---
name: fmc
description: >-
  Run and operate FMC (Fucking MobiCom) v2.0, the evidence-first multi-model
  research harness strictly focused on MobiCom (MobiSys / SenSys) and UbiComp
  (IMWUT) papers with zero journal fallback. Use this skill whenever the user
  mentions "FMC", "Fucking MobiCom", "科研骨架", "实证骨架", wants to apply our
  multi-model research framework to a new idea or an existing active project,
  or asks to run dual-track CCF-A paper discovery, Stage 1C/1D scoop-check,
  Phase-0 bottleneck gating, 30-minute Pilot falsification, SHA-bound remote
  GPU/Jetson jobs, isolated precheck/postcheck/kill_check audits, code_lint
  checks, or Opus gatekeeping.
---

# FMC（Fucking MobiCom）v2.0 科研实证骨架使用指南

FMC v2.0（定版：`2026-12-30`）是一套**双轨隔离（`MobiCom` / `UbiComp`，零 TMC 降级）、证据优先、先宏观后细节、机械护栏驱动**的多模型科研流水线：不用纯 Prompt 祈祷，而是用不可绕过的状态机（`advance_stage.py` + `check_run_guards.py`）、`/tmp` 物理隔离防死循环审计、SHA-256 代码/规格/指标全链路防伪和远程 GPU/Jetson 异步解耦，把“前提是否成立、结果是否真实、究竟是实现 Bug 还是科学失败”卡死成可复核的硬证据。

- **版本状态**：**FMC v2.0**（定版：`2026-12-30`；已同步至 `auto-research/` + `research-bridge/` + 全局 `fmc` Skill + 私有仓库 `github.com/haojuns/FMC` `v2.0`）
- **骨架根目录（`FMC_ROOT`）**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/科研skills/auto-research`
- **四桥根目录（`BRIDGE_ROOT`）**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/科研skills/research-bridge`
- **已验证顶会论文去重台账**：[VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md)（抓取新论文时默认自动排除）
- **目标轨道（零 TMC 降级）**：**仅聚焦 `MobiCom`（含 MobiSys / SenSys 系统效率轨）与 `UbiComp`（含 IMWUT 人本情景交互轨）**；达不到顶会标准直接 `Discard` 入负样本库，无期刊降级承接档。
- **验证环境边界（Jetson 等效手机 + Kollect 式 UbiComp 探索）**：
  - 主力为远程学校 GPU 服务器（`cityu` / `cityu_2`，>1h 后台 `nohup` 自主运行无需报备）；
  - **端侧直接把 NVIDIA Jetson 等效为手机测试底座**（`edge_device_scope: jetson_as_mobile`；Jetson 预计 **> 2.5 小时**触发 `remote_job.py` 审批门须先报备，以内可自主执行）；
  - **UbiComp 探索期参考 *Kollect* 不因缺少真人实验提前卡死**：先在 GPU 服务器 / 离线真实 Trace / 公开数据集 / Jetson 上验证问题成立、端侧实用性与方法新颖性（`evidence_mode ∈ {server_measured, offline_trace, jetson_measured}`），真人实验留作确定中稿方向后的论文后期补强；
  - **严禁调用外部付费 API**（评测与推理一律使用本地开源模型）。

---

## 1. 五角色 × 三族制衡分工（FMC v2.0）

| 角色 | 入口 | 默认模型与档位 | 职责 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | 当前 Antigravity 窗口 | `Gemini 4 Neon XHigh` | 调度全流程、Stage 1B 第一路脑暴、Stage 1D 查重调度、对人用大白话+小例子汇报与拍板汇总 |
| **长程战略规划师** | `research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 双轨第一性原理脑暴（`brainstorm`）、正交分叉（`branch_plan`）、按 5 条模块标准做双机制耦合（`coupling_design`）、继承 Opus 硬约束的失败重排（`failure_replan`）；递归 JSON Schema 强校验 |
| **硬核执行引擎** | `research-bridge/bin/codex-worker` | `gpt-6.3-astra`（默认 `--effort max`） | 写/改实验脚本、过 `code_lint`、通过 `remote_job.py --bind-files` 跑远端 GPU/Jetson 任务并修复审计 P0 |
| **独立对抗审稿人** | `research-bridge/bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 `--effort max`） | 拷贝至 `/tmp` 只读隔离快照审计（防符号链接逃逸 + 自动挂载 `ENGINEERING_PITFALLS.md`）；硬轮次上限（`precheck ≤ 2`、`postcheck ≤ 2`、`kill_check ≤ 1`），超限调用前即返 exit `3` 防死循环 |
| **学术力度与关口终审** | `research-bridge/bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（默认 `effort=high`，支持环境变量覆盖） | 纯只读禁工具/禁会话持久化 + 120,000 字符上限 + 强一致性锁：Fail-Closed 宏观四问（Problem / Minimal Effective Design / Simple-Adaptation Rebuttal / Track-Metric Fit）+ 两模块 5 条标准 + `r1_to_r2` / `final_triage`（仅 `PROCEED` 或 `DISCARD`，零 TMC） / `tiebreak` / `spec_fairness` |

---

## 2. 强制双机制（M1 + M2）的 5 条核心通用标准

所有最终成型论文必须具备**两个核心模块（M1 + M2）**，且严格满足以下 **5 个内容无关条件**（贯穿 `agy-strategist coupling_design`、`agy-gatekeeper`、`03_checkpoint_opus.md` 与终局消融）：

1. **边界正交，合而成环**：两个模块按系统的核心语义分工来切分（而不是机械按底层执行阶段硬切），彼此职责清晰不打架，合起来刚好串成完整的端到端工作周期。
2. **顺势协同，拒绝“两张皮”**：两个模块不能是互不相关的拼盘——后一个模块要能自然承接或低开销复用前一个模块的中间信息/结果（或由前一个模块暴露出的残余瓶颈自然引出），整套系统一脉相承。
3. **各有独立厚度，不硬拆、不硬凑**：每个模块及模块下的每个小节，都必须立得住自己独立的非平凡挑战，不能把一个简单步骤硬切成两节凑篇幅，也不能把零散工程技巧“摊大饼”式拼成一节。
4. **各自对主指标有净贡献（经得起单独消融）**：两个模块在最终端到端主指标（如真实 Latency 或 UbiComp 核心用户主指标）上都必须各自有实打实的收益，拆掉任何一个都会明显变慢或掉点——绝不靠强模块拖弱模块凑数，也不用功耗/显存等辅助指标替主指标无效模块找补。
5. **设计语言与判据尽量统一**：两个模块之间尽量沿用同一套简洁、自适应的机制或统计准则（少堆各自独立的手工阈值），让整套方法读起来凝练、有整体感。

---

## 3. 先选入口模式：存量项目接入 vs 从零选题

### 模式 A：存量项目接入（把 FMC 套到正在推进的项目）
在 `auto-research/runs/<project_id>/` 建独立跟踪目录（并将基础顶会源论文登记进 [VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md)），按当前卡点切入最小必要环：

1. **已有 Idea / 动机，还没写完整方法**：
   - 先跑 **Stage 1D `scoop_check.json`**（1–3 个核心模块 + `combined_system` 对抗查重 + `simple_adaptation_barriers`，过 `--mode scoop_check`）；
   - 再写 **`pilot/phase0/`**（仅原基线 + 极简基线，**不限行数，但严禁写新方法代码**），拿出实测证据证真 `bottleneck_exists == true` 再动工写方法。
2. **已有代码和实验在调点，或怀疑掉点 / 准备投稿前自查**：
   - 先跑 `check_run_guards.py --mode code_lint <script.py>`，拦截静默地雷（`to_empty()` 漏重建 `rotary_emb`、`tracemalloc` 混进计时、隐式截断）；
   - 远端提交一律走 `remote_job.py submit --bind-files <script.py>`（执行前远端自动校验 SHA-256 + 不可覆盖作业 JSON + Jetson >2.5h 审批门）；
   - 跑 `codex-auditor <route_dir> --task-file task_spec.md --phase postcheck`（止损走 `--phase kill_check`），机械区分**实现 Bug**还是**方法本身不行**。
3. **已有初版 M1，想加深双机制厚度冲 MobiCom / UbiComp**：
   - 先做**残余瓶颈实测诊断**，按上述**两模块 5 条标准**调 `agy-strategist --task-type coupling_design` 设计自然长出的 M2；
   - 新增 M2 后必须刷新 `scoop_check.json`（否则触发 `BLOCKED_SCOOP_STALE_M2`）；
   - 在全新 `heldout_test` 上跑齐 `Base / +M1 / +M2 / +M1+M2` 与关键阈值 INT4 复核 → 端侧实测上 Jetson（>2.5h 报备）→ `postcheck (max)` → `Opus final_triage`。

### 模式 B：从零选题全流程（Stage 1A → Stage 5，2+1 低打扰介入）
1. **Stage 1A（双轨源头抓取 + 已验论文自动去重）**：`fetch_ccfa_candidates.py` 覆盖 CCF-A AI + Mobile/UbiComp（含 MobiCom/MobiSys/SenSys/UbiComp/IMWUT/CHI），拦截 `Not accepted/Rejected`，默认按 `VERIFIED_PAPERS.md` 自动去重：`--track MobiCom` 默认 `Stars ≥ 20`，`--track UbiComp` 默认 `Stars ≥ 0`。
2. **Stage 1B（双轨零诱导双盲脑暴）**：按 `prompts/brainstorm_triggers.md` 的双轨 4 轴（MobiCom 4 轴 / UbiComp 4 轴），Neon 与 Carbon 独立产出完整卡片（前置只守真实痛点与最小有效设计，不前置审稿防御八股）。
3. **Stage 1C（Fail-Closed 宏观优先全量筛选 → ★ 介入点 ①）**：全量卡片送 `agy-gatekeeper --gate stage1c_screen --verification-mode server_and_jetson` → `check_run_guards.py --mode stage1c`（默认 Fail-Closed，接受 `gpu_proxy_ok | offline_trace_ok | jetson_ok`）→ 用大白话 + 小例子向用户呈交幸存清单。
4. **Stage 1D（靶向查重 + 简单适配屏障）**：`init_idea_run.py` 初始化（强校验 `--track` 对齐、保护非空 `trace_ledger.json`、登记 `stage2_initialized`）→ 生成 `scoop_check.json`（必含 `simple_adaptation_barriers`）并过 `--mode scoop_check`。
5. **Stage 2A → 2B（Phase-0 瓶颈门 → Pilot 三合一证伪）**：先过 `pilot/phase0/` 拿实测证据证真 `bottleneck_exists=true` → 再走 `pilot/` `precheck` → `dispatch-worker`（自动跑 `code_lint`）→ `postcheck`/`kill_check` → 认证止损后 `record-negative`。
6. **Stage 3–5（Round 1 赛马 → Round 2–3 M1+M2 耦合收敛 → ★ 介入点 ② 终局定档）**：通过 `advance_stage.py run-gatekeeper` 推进 `r1_to_r2` 与 `final_triage`（仅 `PROCEED` 冲顶会或 `DISCARD`，零 TMC），生成一页式 `final/EXECUTIVE_BRIEF.md`。

---

## 4. 不可逾越的核心红线（FMC v2.0 机械锁死）

- **唯一推进入口**：派发 Worker、止损归档和过关口一律走 `scripts/advance_stage.py`；`dispatch-worker` 自动校验 `code_lint`、Phase-0 实测证据、`precheck` SHA-256 及无 `tiebreak_required` / `isolation_violations`。
- **绝不让无效/残缺实验或 Phase-0 探针晋级**：凡 `decision_valid=false`、`eligible_for_promotion=false`、`status/verdict_status ∈ {INVALID_RUN, INSUFFICIENT_EVIDENCE, INCOMPLETE_NO_ADVANCE, ERROR, FAILED}` 或 `phase0`，机械禁止晋级，也禁止写入 `negatives/INDEX.md`。
- **双轨差异化指标 + 相对 ±10% 等预算 + 防跨轨串台**：`MobiCom` 要求预算轴 + `measured_gpu`/`measured_jetson` + 可执行任务级指标；`UbiComp` 面向人本主指标（不强塞假 `kv_bytes_read_frac`，允许 `offline_trace_measured`）；预算相对偏差 `|method - baseline| / baseline > 10%` 严禁汇报精度差（无绕过开关）。
- **测试集一次性使用与单一根账本**：`<run_root>/trace_ledger.json` 全局唯一，损坏即硬错，拦截跨路线及同路线改 spec 后的 held-out 复用（仅同 `eval_batch_id` 配对消融除外）。
- **代码执行溯源全闭环**：`remote_job.py submit` 默认强制 `--bind-files`，远端跑命令前即校验 SHA-256（不符直接中止），落盘不可覆盖 `remote_job_<job_id>.json`。
- **负样本防污染 + 原地撤销**：`record-negative` 强制要求匹配的 `kill_check`/`postcheck` `AUDIT_PASS`（仅 `--from-scoop-kill` / `--from-gatekeeper-discard` 例外）；事后发现 P0 工程 Bug 时运行 `advance_stage.py revoke-negative <NEG_ID> --reason ...` 原地标记 `revoked=true`。
- **大白话 + 小例子汇报**：汇报与取舍时少堆黑话，用直观语言配具体小例子讲清原理、代价与收益，并给出清晰优缺点与风险判据。

---

## 5. 高频命令速查（在 `auto-research/` 目录下执行）

```bash
# 0. 全量回归自测（含真实历史反例回归测试，改骨架后必跑）
python3 -B scripts/self_test_harness.py

# 1. Stage 1A: 双轨抓取 CCF-A 新论文（默认自动排除 VERIFIED_PAPERS.md 已验论文）
python3 -B scripts/fetch_ccfa_candidates.py --track MobiCom --only-ccf-a --only-open-source \
  --verify-github --emit-source-briefs ideas/<batch>/
python3 -B scripts/fetch_ccfa_candidates.py --track UbiComp --only-ccf-a \
  --verify-github --emit-source-briefs ideas/<batch>/
python3 -B guardrails/check_run_guards.py --mode source_brief ideas/<batch>/<paper>/source_brief.md

# 2. Stage 1C: Opus 全量筛选 + Fail-Closed 机械守卫
../research-bridge/bin/agy-gatekeeper ideas/<batch> --gate stage1c_screen \
  --verification-mode server_and_jetson --checkpoint ideas/<batch>/ALL_UNRANKED_CARDS.md
python3 -B guardrails/check_run_guards.py --mode stage1c ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json

# 3. 初始化运行目录（校验轨道一致 + 自动登记 VERIFIED_PAPERS.md）+ Stage 1D 查重核验
python3 -B scripts/init_idea_run.py <idea_id> --title "<Title>" --track MobiCom \
  --source-paper "<Paper Title (Venue 2026, arXiv:XXXX.XXXXX, https://github.com/org/repo)>" \
  --stage1c-json ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json --candidate-id <CID>
python3 -B guardrails/check_run_guards.py --mode scoop_check runs/<idea_id>/scoop_check.json \
  --expected-idea-id <idea_id>

# 4. 代码排雷 + 规格守卫 + Precheck（GPT-6.3 Astra max）
python3 -B guardrails/check_run_guards.py --mode code_lint runs/<idea_id>/pilot/run_pilot.py
python3 -B guardrails/check_run_guards.py --mode spec --is-pilot runs/<idea_id>/pilot/task_spec.md
../research-bridge/bin/codex-auditor runs/<idea_id>/pilot \
  --task-file runs/<idea_id>/pilot/task_spec.md --phase precheck

# 5. 唯一状态机派发 Worker（自动校核 code_lint / Phase-0 / Scoop-Check / Precheck SHA）
python3 -B scripts/advance_stage.py dispatch-worker runs/<idea_id>/pilot \
  --task-file task_spec.md --allow-network

# 6. 远端 GPU / Jetson 异步提交（强制 --bind-files；Jetson >2.5h 须先报备并加 --user-approved）
python3 -B scripts/remote_job.py submit --host cityu_2 --gpu 0 --target-device server_gpu \
  --remote-dir /home/chefang9/proj/<dir> --job-name <name> \
  --state-dir runs/<idea_id>/pilot/.bridge \
  --bind-files runs/<idea_id>/pilot/run_pilot.py \
  --cmd "<remote python command>"
python3 -B scripts/remote_job.py poll --job-file <returned_job_file> --wait
python3 -B scripts/remote_job.py fetch --job-file <returned_job_file> \
  --local-dir runs/<idea_id>/pilot --files metrics.json run.log

# 7. 完工独立审计（postcheck / kill_check 全阶段默认 max）+ 路线守卫
../research-bridge/bin/codex-auditor runs/<idea_id>/pilot \
  --task-file runs/<idea_id>/pilot/task_spec.md --phase postcheck
python3 -B guardrails/check_run_guards.py --mode route \
  --trace-ledger runs/<idea_id>/trace_ledger.json runs/<idea_id>/pilot

# 8. 认证止损归档 / 误杀原地撤销 / 关口推进
python3 -B scripts/advance_stage.py record-negative runs/<idea_id> runs/<idea_id>/pilot \
  --stage pilot --source-paper "<Paper>" --reason "<Evidenced root cause>"
python3 -B scripts/advance_stage.py revoke-negative NEG_YYYYMMDD_<slug> \
  --reason "PIT-01 rotary_emb bug discovered post-hoc"
python3 -B scripts/advance_stage.py run-gatekeeper runs/<idea_id> \
  --gate r1_to_r2 --stage round1 --checkpoint runs/<idea_id>/round1/CHECKPOINT.md --intent promote
```

**常用退出码**：
- `codex-auditor`：`0` = `AUDIT_PASS`，`2` = `AUDIT_REJECT`，`3` = `TIEBREAK_REQUIRED`（达轮次上限，调用前即阻断；需 Opus `tiebreak` 授权后加 `--after-tiebreak`），`124` = 超时。
- `agy-gatekeeper`：`0` = `PROCEED`，`2` = `REVISE`，`4` = `DISCARD`，`5` = `PIVOT`，`124` = 超时（v2.0 已彻底删除旧版 `3 = DOWNGRADE_TMC`）。

---

## 6. 远程 GPU / Jetson 服务器与工程纪律

- **上卡前先查 `nvidia-smi`**：`cityu_2` 上严禁触碰他人正在使用的 GPU；超过 2 分钟的任务一律走 `remote_job.py` 后台 `nohup`。**长任务报备边界**：服务器 GPU 任务大于 1 小时自主后台运行无需报备；端侧把 Jetson 等效为手机，Jetson 预计超过 **2.5 小时**的任务会被 `remote_job.py` 自动拦截并要求提前报备（获批后传 `--user-approved`）。
- **环境路径**：在 `cityu_2` 上运行本地 venv 时按需携带 `LD_LIBRARY_PATH=/opt/anaconda3/envs/fangmumu-3.12/lib:${LD_LIBRARY_PATH:-}`，跑完后清理临时 `smoke_run*` 与 `__pycache__`。
- **新工程坑沉淀**：若 `postcheck` / `kill_check` 抓出新的静默工程 Bug，先修复重跑并用 `revoke-negative` 撤销误杀记录，再按 `症状 | 根因 | tripwire` 补入 `prompts/ENGINEERING_PITFALLS.md`（上限 15 条，能静态检查的下沉到 `code_lint`）。

---

## 7. 按需查阅的深度规范（Progressive Disclosure）

执行具体环节时按需读取对应文件（勿一次性全读撑爆上下文）：
- 完整 6 阶段规程与 10 条红线：`auto-research/HARNESS_SOP.md`
- 双轨配置、两模块 5 条标准与模型总表：`auto-research/config/pipeline.yaml`
- 标杆 6 要素 + 两模块 5 条标准 + 双轨定档：`auto-research/prompts/benchmark_bar_rubric.md`
- 已踩过的工程地雷与 tripwire：`auto-research/prompts/ENGINEERING_PITFALLS.md`
- 审计攻击重点与硬限轮规则：`auto-research/prompts/adversarial_audit_checklist.md`
- 双轨脑暴 4+4 轴与 Stage 1C 标准：`auto-research/prompts/brainstorm_triggers.md`
- 已验证顶会论文去重台账：[VERIFIED_PAPERS.md](file:///Users/fangmumu/Library/Mobile%20Documents/com~apple~CloudDocs/PHD/%E7%A7%91%E7%A0%94skills/auto-research/VERIFIED_PAPERS.md)
- 历史科学负结果库：`auto-research/negatives/INDEX.md`
- 各阶段标准模板：`auto-research/templates/`（`01`–`05`）
