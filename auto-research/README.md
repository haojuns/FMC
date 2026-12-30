# FMC（Fucking MobiCom）v2.0 科研实证骨架（定版：2026-12-30）

专注 **`MobiCom`（含 MobiSys / SenSys 系统效率轨）** 与 **`UbiComp`（含 IMWUT 人本情景交互轨）** 的全自动多模型科研探索与实证验证骨架（简称 **FMC v2.0**，目录保留 `auto-research/`），基于 [../research-bridge](../research-bridge/README.md) 的四桥底座运行。**彻底删除 TMC 降级档**（不达顶会标准直接 `Discard` 入负样本库）；主力验证在学校 GPU 服务器（`cityu` / `cityu_2`，>1h 后台自主跑无需报备），**端侧直接把 Jetson 等效为手机测试底座**（Jetson 预计 >2.5h 触发审批门须报备），**UbiComp 探索期参考 *Kollect* 先用服务器/离线 Trace/Jetson 验证问题与创新性，不因无真人实验提前卡死**。

> **快捷使用 Skill**：已封装为全局 Agent Skill **`fmc`**（`/Users/fangmumu/.agents/skills/fmc/SKILL.md`），支持“从零选题全流程”与“存量项目按需接入”两种模式。

## 一、FMC v2.0 核心机制（双轨硬隔离 + 两模块 5 条标准 + 全链防伪）
1. **不可绕过的机械证据状态机**：[scripts/advance_stage.py](scripts/advance_stage.py) + [guardrails/check_run_guards.py](guardrails/check_run_guards.py) 强制执行 `precheck exit 0` + `spec_sha256` 绑定、自动 `code_lint`、拦截无效/残缺实验（`INVALID_RUN` / `INSUFFICIENT_EVIDENCE` / `decision_valid=false`）与 Phase-0 探针误晋级、相对 **±10%** 等预算校核、跨轨防串台（`TRACK_MISMATCH`）、权威 `effort` 校验与一次性 `heldout_test`（`trace_ledger.json`，防同路线改 spec 复用）。
2. **双轨差异化源头抓取与脑暴**：[scripts/fetch_ccfa_candidates.py](scripts/fetch_ccfa_candidates.py) 覆盖 CCF-A AI + Mobile/UbiComp（含 MobiCom/MobiSys/SenSys/UbiComp/IMWUT/CHI），拦截 `Not accepted/Rejected`，默认按 [VERIFIED_PAPERS.md](VERIFIED_PAPERS.md) 自动去重；`--track MobiCom` 默认 `Stars ≥ 20`，`--track UbiComp` 默认 `Stars ≥ 0`（不误杀 Trace/数据集论文）；[prompts/brainstorm_triggers.md](prompts/brainstorm_triggers.md) 为双轨分别提供 4 条第一性原理追问轴。
3. **Fail-Closed 宏观优先门 + 双机制 5 条标准**：全量未排名卡片送本机 `claude -p` 只读隔离的 `Claude Opus 5.6 High`，Fail-Closed 校核宏观三问（Problem 意义/实用性、Minimal Effective Design、近邻为何不能简单适配）与 `evidence_mode`（`server_measured | offline_trace | jetson_measured | unsupported`）；终局要求 M1+M2 满足 **边界正交合而成环、顺势协同拒绝两张皮、各有独立厚度、各自对主指标有净贡献、设计语言与判据统一** 5 条通用标准，且零 TMC 降级。
4. **Pilot Phase-0 瓶颈先验门（不限行数、禁写方法代码）**：[scripts/init_idea_run.py](scripts/init_idea_run.py) 自动校验 `--track` 对齐、保护非空 `trace_ledger.json`、登记 `stage2_initialized` 并下沉 `deadliest_trivial_baseline`；先跑 `pilot/phase0/` 拿实测证据证真 `bottleneck_exists=true` 再写方法。
5. **全链代码溯源、防死循环审计与负样本防污染**：[scripts/remote_job.py](scripts/remote_job.py) 默认强制 `--bind-files`、执行前远端校验 SHA-256、不可覆盖 `remote_job_<job_id>.json` 并内置 Jetson >2.5h 审批门；`codex-auditor` 硬限轮次（`precheck/postcheck ≤ 2, kill_check ≤ 1`，超限调用前直接 exit `3` 交 `tiebreak`）+ 符号链接防逃逸；`record-negative` 强制 `kill_check` 认证且禁录残缺 run，支持 `revoke-negative` 原地撤销。
6. **大白话 + 小例子汇报纪律**：阶段汇报与方案取舍时少堆黑话，用直观语言配具体小例子讲清原理、代价与收益，如实列出优缺点与风险判据。

## 二、目录结构

```text
auto-research/
├── HARNESS_SOP.md                     # FMC v2.0 双轨证据优先主控总纲
├── VERIFIED_PAPERS.md                 # 已验证/已筛查顶会论文去重台账（fetcher 自动排除，init 自动回写）
├── config/
│   ├── pipeline.yaml                  # FMC v2.0 双轨配置、两模块 5 条标准、报备边界与模型配置
│   └── mobile_proxy_profiles.yaml     # 服务器/Jetson 实测优先口径与保守参考约束
├── prompts/
│   ├── brainstorm_triggers.md         # MobiCom 4 轴 + UbiComp 4 轴第一性原理追问与 Stage 1C 漏斗
│   ├── benchmark_bar_rubric.md        # 5 篇标杆论文 6 要素标尺、两模块 5 条标准与双轨定档表（零 TMC）
│   ├── adversarial_audit_checklist.md # GPT-6.3 Astra 独立审计清单与防死循环硬护栏
│   └── ENGINEERING_PITFALLS.md        # 可机检工程避坑清单（≤15 条，由 code_lint + auditor 自动挂载）
├── templates/
│   ├── 01_routeA_paper_card.md        # 双轨脑暴与两问删除检验卡片
│   ├── 02_task_spec.md                # Phase-0 先验门、双轨 metrics 契约与代码溯源规范
│   ├── 03_checkpoint_opus.md          # 宏观优先 + 两模块 5 条标准关口单（无自触发夸张词）
│   ├── 04_final_executive_brief.md    # 一页式终局决策简报（仅 MobiCom / UbiComp / Discard）
│   └── 05_negative_lesson.md          # 负样本沉淀模板（含 metrics_sha256 与 revoked 字段）
├── guardrails/
│   └── check_run_guards.py            # 9 模式 Fail-Closed 机械守卫
├── scripts/
│   ├── fetch_ccfa_candidates.py       # 双轨严格录用抓取 + 已验论文自动去重 + GitHub 核验
│   ├── init_idea_run.py               # Stage 1C 强校验 + 轨道对齐 + 保护非空 ledger + 登记 stage2_initialized
│   ├── advance_stage.py               # 唯一阶段推进入口（dispatch-worker / record-negative / revoke-negative / check-gate / run-gatekeeper）
│   ├── remote_job.py                  # SSH nohup GPU/Jetson 作业器（强制 --bind-files + 执行前 SHA 核验 + Jetson >2.5h 审批门）
│   └── self_test_harness.py           # 自动化回归测试套件（含真实历史反例回归测试）
├── ideas/                             # 源头抓取池与 Stage 1 选种批次
├── runs/                              # 每个 Idea 的隔离运行目录
└── negatives/INDEX.md                 # 全局负样本索引库（止损认证后自动沉淀，支持原地 revoke）
```

## 三、常用命令速查
```bash
# 1. 双轨抓取已录用 CCF-A 论文并输出零诱导事实卡（MobiCom 默认 Stars>=20；UbiComp 默认 Stars>=0）
python3 -B scripts/fetch_ccfa_candidates.py --track MobiCom --only-open-source --only-ccf-a --verify-github --emit-source-briefs ideas/<batch>
python3 -B scripts/fetch_ccfa_candidates.py --track UbiComp --only-ccf-a --verify-github --emit-source-briefs ideas/<batch>

# 2. 运行全量回归测试（含真实历史反例用例）
python3 -B scripts/self_test_harness.py

# 3. 从通过 Stage 1C 的候选初始化运行目录（自动校验轨道对齐并注入极简基线）
python3 -B scripts/init_idea_run.py 2026-12_example --title "Short Title" --track MobiCom \
  --stage1c-json ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json --candidate-id P1-A1

# 4. 严格通过唯一状态机派发 Worker、推进关口与撤销误杀负样本
python3 -B scripts/advance_stage.py dispatch-worker runs/<id>/pilot --task-file task_spec.md --allow-network
python3 -B scripts/advance_stage.py run-gatekeeper runs/<id> --gate r1_to_r2 --stage round1 --checkpoint round1/CHECKPOINT.md --intent promote
python3 -B scripts/advance_stage.py revoke-negative NEG_YYYYMMDD_id --reason "PIT-01 rotary_emb bug"
```
