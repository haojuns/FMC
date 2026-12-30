# Claude Opus 5.6 Gatekeeper Checkpoint (`{{IDEA_ID}}` | Gate: `{{GATE}}`)

> **硬性规范**：本文件必须通过 `advance_stage.py check-gate` 与 `check_run_guards.py --mode checkpoint` 才允许调用 `agy-gatekeeper`。
> - 严禁使用夸大性营销修辞或庆祝感叹号；保持客观实证口吻；
> - 严禁留空模板、严禁把 `phase0` 探针、无效运行（`decision_valid=false` / `INVALID_RUN`）或 `AUDIT_REJECT` / `KILLED` 路线放进 `promote` 晋级关口（诊断与转向请显式声明 `DIAGNOSIS / PIVOT` 并使用 `--intent diagnose`）；
> - 所有数字必须精确对应经过 SHA-256 绑定的 `metrics.json`；FMC v2.0 仅面向 `MobiCom` / `UbiComp` 双顶会轨道，无期刊降级档。

---

## 1. 基本信息与验证意图
- **Idea ID & 简称**：`{{IDEA_ID}}` — `{{SHORT_TITLE}}`
- **关口意图（Intent）**：`PROMOTE（晋级下一轮）` / `DIAGNOSIS（失败诊断 / PIVOT / DISCARD）`
- **源头论文（CCF-A）**：
- **Target Track**：`{{TRACK}}` ｜ **`codebook_v3` 引擎**：`{{CODEBOOK_V3_ENGINE}}`
- **验证环境与证据模式**：`{{MOBILE_PROXY_PROFILE}}`（GPU Server / Offline Real Trace / Jetson-as-Mobile）
- **测试集一次性切分记录**：Dev IDs = `...` ｜ 本轮 Held-Out IDs = `...`（来自 `<run_root>/trace_ledger.json`）

## 1.5 宏观论文质量四问自检（先宏观、后技术细节 — 防 AI Auto-Research 假象）
- **① Problem 是否 meaningful / important / practical**：*(真实移动/Agent/日常用户交互刚需何在？为何不是人为构造的玩具瓶颈？)*
- **② Design 是否是 Minimal Effective Design（最小有效设计）**：*(每个模块与哪条具体 Challenge 1-对-1 对应？为何 specific to 目标应用场景？是否删掉任何组件都不行、且无 simpler/more intuitive alternative？)*
- **③ Closely Related Work 为何不能被简单适配（Why Simple Adaptation Fails）**：*(最接近的先验工作做最简单适配为何在机理与实测上均失效？)*
- **④ 轨道与主指标是否严格匹配（`track_metric_fit`）**：*(`MobiCom` 核查实测系统效率+任务质量；`UbiComp` 核查面向人的日常负担/交互/数据采集主指标)*

## 2. Pilot Phase-0 与三合一实测证据（卫生清理 + 未截断瓶颈 + 极简基线）
- **Baseline 卫生清理确认**：
- **未截断负载实测瓶颈（`bottleneck_exists`）**：
- **极简基线与近邻简单适配对照（`deadliest_trivial_baseline` / `simple_adaptation_baseline`）**：

## 3. 多路线实测对照表（严守相对 ±10% 等预算与双轨主指标）
| 路线 | 预算轴与相对偏差（≤10%） | 主指标实测（含全额开销） | 可执行任务 / Trace 质量护栏 | 实际冻结参数/阈值 | 审计状态（含轮次与权威 effort）& 去留 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Origin_Baseline` | | | | | |
| `Deadliest_Trivial_Baseline` | | | | | |
| `route_1` | | | | | |
| `route_2` | | | | | |

## 4. 双机制（M1 + M2）5 条核心标准与 6 要素自检（仅晋级填写；诊断模式改为实测残余瓶颈归因）
- **两模块 5 条标准逐条核验**：
  1. **边界正交，合而成环**：
  2. **顺势协同，拒绝“两张皮”**：
  3. **各有独立厚度，不硬拆、不硬凑**：
  4. **各自对主指标有净贡献（经得起单独消融，不靠辅助指标找补）**：
  5. **设计语言与判据尽量统一**：

### Mechanism 1（Anchor）
- **目标与 I/O**：
- **Related Work 局限 / Challenge**：
- **实证 Observation**：
- **非启发式 Key Idea**：
- **自身开销与等预算独立增益**：
- **实测诊断出的残余瓶颈 / 副作用**（*必须来自实测，禁止拍脑袋设计 M2*）：

### Mechanism 2（Synergy）
- **目标与 I/O**：
- **与 M1 的非独立耦合接口**：
- **联合消融（`Base` / `+M1` / `+M2` / `+M1+M2`）**：

### 已剥离至 `Implementation` 的工程支撑项
- 

## 5. 已知风险与待裁决问题
- **最担心的审稿人攻击点**：
- **本关口请求 Claude Opus 5.6 拍板的具体问题（`r1_to_r2`：`PROCEED` / `REVISE` / `PIVOT` / `DISCARD`；`final_triage`：仅 `PROCEED` / `DISCARD`）**：
