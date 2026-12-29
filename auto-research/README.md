# FMC（Fucking MobiCom）v1.0 科研实证骨架（定版：2026-12-30）

面向 **MobiSys / MobiCom / SenSys / UbiComp（及 TMC 统一降级承接）** 的全自动多模型科研探索与实证验证骨架（简称 **FMC v1.0**，目录保留 `auto-research/`），基于 [../research-bridge](../research-bridge/README.md) 的四桥底座运行。主力验证在**学校 GPU 服务器（`cityu` / `cityu_2`，>1h 后台自主跑无需报备）**执行，**不做物理手机或真人实验，端侧最多在 Jetson 上验证**（Jetson 预计 >2.5h 须提前报备，以内可自主执行）。

> **快捷使用 Skill**：已封装为全局 Agent Skill **`fmc`**（`/Users/fangmumu/.agents/skills/fmc/SKILL.md`），支持“从零选题全流程”与“存量项目按需接入”两种模式。

## 一、FMC v1.0 核心机制（证据优先 + 先宏观后细节 + 探索收敛闭环）
1. **不可绕过的机械证据状态机**：[scripts/advance_stage.py](scripts/advance_stage.py) + [guardrails/check_run_guards.py](guardrails/check_run_guards.py) 强制执行 `precheck exit 0` + `spec_sha256` 绑定、自动发现路线（堵死空参绕过与空模板过关）、晋级（`promote`）与失败诊断（`diagnose`）分离、等预算 ±10% 校核、`latency_source=measured_gpu`（禁用纸上带宽公式冒充实测）、可执行任务级指标、一次性 `heldout_test` 切分（`trace_ledger.json`）与夸张词 lint。
2. **源头严审 + 已验论文自动去重 + 第一性原理零诱导双盲脑暴**：[scripts/fetch_ccfa_candidates.py](scripts/fetch_ccfa_candidates.py) 严剔 Under Review / Workshop / 医疗误抓，默认按 [VERIFIED_PAPERS.md](VERIFIED_PAPERS.md) 自动排除已验证/已筛查顶会论文并校验 GitHub 含真实代码，自动生成通过 `--mode source_brief` 的零诱导事实卡；[prompts/brainstorm_triggers.md](prompts/brainstorm_triggers.md) 废除黑话隐喻词典，改用 4 条第一性原理追问轴。
3. **校准版 Stage 1C + 先宏观后细节后置验证（Macro-First Gate）**：全量未排名完整卡片送本机 `claude -p` 纯只读隔离的 `Claude Opus 5.6 High`，先过**宏观三问**（Problem 是否 meaningful/important/practical、Design 是否 Minimal Effective Design、Closely Related Work 为何不能简单适配）再做两问 Deletion Test，明确保护原理扎实的 `MECH` 机制，保留 30 分钟争议小测通道（`KEEP_QUICK_FALSIFY_30M`，含近邻简单适配实测），在 `r1_to_r2` / `final_triage` 任意宏观门失败时机械禁止 `PROCEED`，并将依赖物理手机或真人实验的好点子诚实分流至 `DEFER_NOT_SERVER_VERIFIABLE`。
4. **Pilot 三合一证伪闸门**：[scripts/init_idea_run.py](scripts/init_idea_run.py) 接收 `--stage1c-json` 自动下沉 `deadliest_trivial_baseline` 与 `first_falsifiable_observation` 进 Pilot，先做 Baseline 卫生清理 + 未截断 `bottleneck_exists` 核验 + 等预算对比极简基线。
5. **可恢复工程底座与轻量审计**：`codex-worker` 流式秒存 `session_id` + [scripts/remote_job.py](scripts/remote_job.py)（`nohup` submit/poll/fetch 解耦超时 + `--bind-files` 代码溯源）；`codex-auditor` 临时 `/tmp` 快照隔离 + `_r{N}` 轮次计数 + 1 轮 precheck + `kill_check` 止损有界审计；`agy-strategist`（`.agy_cli.lock`）与 `agy-gatekeeper`（本机 `claude -p`，独立 `.claude_cli.lock`）分锁防并发撞车。
6. **探索收敛与大白话汇报纪律**：探索期先求可行原型，但终局收敛时每个独立模块须在核心主指标（如真实端到端 Latency）上贡献净收益（不拿辅助指标替无效模块找补）；阶段汇报与取舍时用大白话配具体小例子讲清原理与权衡，如实给清优缺点与风险判据。

## 二、目录结构

```text
auto-research/
├── HARNESS_SOP.md                     # FMC v1.0 证据优先主控总纲
├── VERIFIED_PAPERS.md                 # 已验证/已筛查顶会论文去重台账（fetcher 默认自动排除，init 自动回写）
├── config/
│   ├── pipeline.yaml                  # FMC v1.0 配置、模型配置、报备边界与收敛纪律
│   └── mobile_proxy_profiles.yaml     # 服务器实测优先口径与保守参考约束
├── prompts/
│   ├── brainstorm_triggers.md         # 4条第一性原理追问轴 + 校准版 Stage 1C 漏斗
│   ├── benchmark_bar_rubric.md        # 5篇标杆论文 6 要素力度标尺与双轨定档表
│   ├── adversarial_audit_checklist.md # GPT-6.3 Astra 独立审计清单与 P0/P1 防死循环护栏
│   └── ENGINEERING_PITFALLS.md        # 可机检工程避坑清单（≤15条，由 code_lint + auditor 自动挂载）
├── templates/
│   ├── 01_routeA_paper_card.md        # 含两问删除检验与 verifiability 的完整卡片
│   ├── 02_task_spec.md                # Pilot 三合一闸门与 metrics 契约
│   ├── 03_checkpoint_opus.md          # 区分 promote / diagnose 的宏观优先反夸张关口单
│   ├── 04_final_executive_brief.md    # 一页式终局决策简报（含大白话+小例子）
│   └── 05_negative_lesson.md          # 失败路线负样本模板
├── guardrails/
│   └── check_run_guards.py            # 9 模式机械守卫（source_brief / stage1c / scoop_check / spec_fairness / spec / route / code_lint / checkpoint / replan_constraints）
├── scripts/
│   ├── fetch_ccfa_candidates.py       # 严格录用 + 已验论文自动去重 + GitHub 代码核验 + 零诱导事实卡生成
│   ├── init_idea_run.py               # 绑定 Stage 1C 自动下沉极简基线、trace_ledger.json 与 VERIFIED_PAPERS 登记
│   ├── advance_stage.py               # 唯一阶段推进入口（dispatch-worker / record-negative / check-gate / run-gatekeeper）
│   ├── remote_job.py                  # SSH nohup 远程 GPU 作业提交/轮询/拉取器
│   └── self_test_harness.py           # 自动化回归测试套件（零副作用临时目录验证）
├── ideas/                             # 源头抓取池、5+5 校准集与 Stage 1 选种批次
├── runs/                              # 每个进入验证的 Idea 隔离运行目录
└── negatives/INDEX.md                 # 全局负样本索引库（止损自动沉淀）
```

## 三、常用命令速查
```bash
# 1. 严格抓取已录用且含真实代码的 CCF-A 论文并输出零诱导事实卡
python3 scripts/fetch_ccfa_candidates.py --only-open-source --only-ccf-a --verify-github --emit-source-briefs ideas/<batch>

# 2. 运行全量回归测试
python3 scripts/self_test_harness.py

# 3. 从通过 Stage 1C 的候选初始化运行目录（自动注入最致命极简基线）
python3 scripts/init_idea_run.py 2026-12_example --title "Short Title" --track MobiCom \
  --stage1c-json ideas/<batch>/.bridge/opus_verdict_stage1c_screen.json --candidate-id P1-A1

# 4. 严格通过唯一状态机派发 Worker 与推进关口
python3 scripts/advance_stage.py dispatch-worker runs/<id>/pilot --task-file task_spec.md --allow-network
python3 scripts/advance_stage.py run-gatekeeper runs/<id> --gate r1_to_r2 --stage round1 --checkpoint round1/CHECKPOINT.md --intent promote
```
