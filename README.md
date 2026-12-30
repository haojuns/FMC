# FMC（Fucking MobiCom）v2.0

专注 **`MobiCom`（含 MobiSys / SenSys 系统效率轨）** 与 **`UbiComp`（含 IMWUT 人本情景交互轨）** 的证据优先、先宏观后细节、机械护栏驱动的多模型科研自动化骨架（定版：`2026-12-30`）。**v2.0 彻底取消 TMC 期刊降级档**（构不到顶会直接 `Discard` 入负样本库）。

## 五角色 × 三族制衡分工（FMC v2.0）

| 角色 | 入口 | 默认模型与档位 | 核心职责 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | Antigravity 主窗口 | `Gemini 4 Neon XHigh` | 全流程调度、Stage 1B 第一路脑暴、Stage 1D 查重、大白话 + 小例子汇报 |
| **长程战略规划师** | `research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时回退 `medium`） | 双轨零诱导独立脑暴、正交分叉、按 5 条模块标准做 M2 耦合、继承 Opus 硬约束重排；递归 JSON Schema 强校验 |
| **硬核执行引擎** | `research-bridge/bin/codex-worker` | **`gpt-6.3-astra`（默认 `--effort max`）** | 代码实现、`code_lint` 排雷、`remote_job.py --bind-files` 远端 GPU/Jetson 异步执行与 P0 修复 |
| **独立对抗审稿人** | `research-bridge/bin/codex-auditor` | **`gpt-6.3-astra`（全阶段默认 `--effort max`）** | `/tmp` 物理隔离防逃逸只读审计（自动挂载 `ENGINEERING_PITFALLS.md`）、硬轮次上限防死循环（调用前即返 exit `3` 交 `tiebreak`）、`precheck`/`postcheck`/`kill_check` |
| **学术力度与关口终审** | `research-bridge/bin/agy-gatekeeper`（本机 `claude -p`） | `claude-opus-5-6`（默认 `high`） | 纯只读禁工具隔离、120k 字符上限、Fail-Closed **宏观四问**（Problem / Minimal Effective Design / Simple Adaptation / Track-Metric Fit）+ **两模块 5 条标准** + 二元顶会定档（零 TMC） |

## v2.0 核心机制与升级亮点

1. **真正双轨隔离 + 零 TMC 降级**：
   - `MobiCom` 轨聚焦实测系统效率（`Stars ≥ 20`、实测延迟 + 相对 ±10% 等预算 + 可执行任务级指标）；
   - `UbiComp` 轨聚焦人本/交互/数据采集（`--track UbiComp` 默认 `Stars ≥ 0` 允许 Trace/数据集论文、4 条人本脑暴轴、不强塞假 `kv_bytes_read_frac`，参考 *Kollect* 探索期先用服务器 / 离线真实 Trace / Jetson 证伪，真人实验留作后期补强）；
   - **Jetson 等效为手机测试底座**（`edge_device_scope: jetson_as_mobile`；Jetson 预计 >2.5h 由 `remote_job.py` 机械触发审批门，服务器 GPU >1h 自主后台 `nohup` 运行无需报备）。
2. **强制双机制（M1 + M2）5 条内容无关通用标准**：
   - ① 边界正交，合而成环；② 顺势协同，拒绝“两张皮”；③ 各有独立厚度，不硬拆不硬凑；④ 各自对最终端到端主指标有净贡献（经得起单独消融，不靠辅助指标找补）；⑤ 设计语言与判据尽量统一。
3. **基于真实历史反例的 P0 机械护栏加固**：
   - 拦截无效/残缺实验（`INVALID_RUN` / `INSUFFICIENT_EVIDENCE` / `decision_valid=false`）与 `phase0` 探针误晋级；
   - 修正等预算校验为**相对 ±10%**（移除自绕过漏洞、修复 `"memory_mb"` 误触 `"em"` 正则）；
   - 优先匹配当前 `metrics.json` SHA 的 `kill_check` / `postcheck`，忽略过期 `smoke` 作业误伤有效全量作业；
   - `remote_job.py` 默认强制 `--bind-files` + 执行前远端 SHA-256 核验 + 不可覆盖 `remote_job_<job_id>.json`；
   - `advance_stage.py` 自动跑 `code_lint`、`record-negative` 强制认证且禁录残缺运行，新增 `revoke-negative` 原地撤销误杀负样本。
4. **已验证顶会论文自动去重**：[`auto-research/VERIFIED_PAPERS.md`](auto-research/VERIFIED_PAPERS.md) 维护全量台账，`fetch_ccfa_candidates.py` 覆盖 CCF-A AI + Mobile/UbiComp（含 MobiCom/MobiSys/SenSys/UbiComp/IMWUT/CHI）并自动排除已验论文，`init_idea_run.py` 强校验轨道对齐并幂等回写。

## 目录结构

```text
FMC/
├── auto-research/            # FMC v2.0 骨架总纲、9 模式机械守卫、状态机、台账与负样本库
│   ├── HARNESS_SOP.md        # 最高执行规程（v2.0）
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
# 运行全部 20 项零副作用回归测试（含真实历史反例回归）
python3 -B auto-research/scripts/self_test_harness.py
```

详细操作与命令速查见 [`auto-research/HARNESS_SOP.md`](auto-research/HARNESS_SOP.md)、[`auto-research/README.md`](auto-research/README.md) 与 [`skills/fmc/SKILL.md`](skills/fmc/SKILL.md)。
