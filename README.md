# FMC（Fucking MobiCom）v1.0

面向 **MobiSys / MobiCom / SenSys / UbiComp（及 TMC 降级承接）** 的证据优先、先宏观后细节、机械护栏驱动的多模型科研自动化骨架（定版：`2026-12-30`）。

## 五角色 × 三族制衡分工（FMC v1.0）

| 角色 | 入口 | 默认模型与档位 | 核心职责 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | Antigravity 主窗口 | `Gemini 4 Neon XHigh` | 全流程调度、Stage 1B 第一路脑暴、Stage 1D 查重、大白话+小例子汇报 |
| **长程战略规划师** | `research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时回退 `medium`） | 零诱导独立脑暴、正交分叉、残余瓶颈驱动的 M2 耦合、继承 Opus 硬约束重排 |
| **硬核执行引擎** | `research-bridge/bin/codex-worker` | **`gpt-6.3-astra`（默认 `max`）** | 代码实现、`code_lint` 排雷、`remote_job.py --bind-files` 远端 GPU 异步执行与 P0 修复 |
| **独立对抗审稿人** | `research-bridge/bin/codex-auditor` | **`gpt-6.3-astra`（全阶段默认 `max`）** | `/tmp` 物理隔离只读审计（自动挂载 `ENGINEERING_PITFALLS.md`）、SHA-256 绑定、`precheck`/`postcheck`/`kill_check` |
| **学术力度与关口终审** | `research-bridge/bin/agy-gatekeeper`（本机 `claude -p`） | `claude-opus-5-6`（默认 `high`） | 纯只读禁工具隔离、**先宏观后细节（Macro-First）**三问硬锁（Problem 实用性 / Minimal Effective Design / 近邻不能简单适配）与终局定档 |

## 核心机制

1. **已验证顶会论文自动去重**：[`auto-research/VERIFIED_PAPERS.md`](auto-research/VERIFIED_PAPERS.md) 维护全量已验证/已筛查顶会源论文台账；`fetch_ccfa_candidates.py` 默认按 arXiv Base ID / GitHub `owner/repo` / 规范化标题自动排除，`init_idea_run.py` 自动幂等回写。
2. **前轻后重反引导架构**：Stage 1B 脑暴零诱导、不写预防性防御八股；Stage 1C / Stage 1D / `r1_to_r2` / `final_triage` 由独立只读 `Opus 5.6` 先过宏观三问再看技术细节，任一失败机械禁 `PROCEED`。
3. **不可绕过的机械证据链**：`advance_stage.py` + `check_run_guards.py`（9 模式守卫）+ Phase-0 瓶颈先验门 + `code_lint` 静默坑静态拦截 + `remote_job.py --bind-files` 远端脚本 SHA-256 溯源 + `trace_ledger.json` 一次性测试集锁定。
4. **探索收敛与验证边界**：主力在学校 GPU 服务器（>1h 后台 `nohup` 自主执行、无需报备）；不做物理手机/真人实验，端侧最多在 Jetson 上验证（预计 >2.5h 提前报备）；探索期先出可行原型，终局收敛时每个独立模块须在核心端到端主指标上贡献实打实的净收益。

## 目录结构

```text
fmc/
├── auto-research/            # FMC v1.0 骨架总纲、9模式机械守卫、状态机、台账与负样本库
│   ├── HARNESS_SOP.md        # 最高执行规程（v1.0）
│   ├── VERIFIED_PAPERS.md    # 已验证/已筛查顶会源论文去重台账
│   ├── config/               # pipeline.yaml & mobile_proxy_profiles.yaml
│   ├── guardrails/           # check_run_guards.py
│   ├── prompts/              # brainstorm_triggers / benchmark_bar_rubric / audit checklist / ENGINEERING_PITFALLS
│   ├── scripts/              # fetch / init / advance_stage / remote_job / self_test_harness
│   ├── templates/            # 01–05 标准模板
│   └── negatives/            # 认证科学负样本库（INDEX.md + 详情）
├── research-bridge/          # 四桥 CLI 底座与 JSON Schemas
│   ├── bin/                  # agy-strategist / agy-gatekeeper / codex-worker / codex-auditor
│   └── schemas/              # 6 份结构化输出 Schema
└── skills/
    └── fmc/SKILL.md          # 全局 Agent Skill 副本（可复制到 ~/.agents/skills/fmc/SKILL.md）
```

## 快速校验

```bash
# 运行全部 17 项零副作用回归测试
python3 -B auto-research/scripts/self_test_harness.py
```

详细操作与命令速查见 [`auto-research/HARNESS_SOP.md`](auto-research/HARNESS_SOP.md)、[`auto-research/README.md`](auto-research/README.md) 与 [`skills/fmc/SKILL.md`](skills/fmc/SKILL.md)。
