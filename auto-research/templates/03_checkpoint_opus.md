# Claude Opus 5.6 Gatekeeper Checkpoint (`{{IDEA_ID}}` | Gate: `{{GATE}}`)

> **硬性规范**：本文件必须通过 `advance_stage.py check-gate` 与 `check_run_guards.py --mode checkpoint` 才允许调用 `agy-gatekeeper`。
> - 严禁夸张营销词（如“碾压 / 秒杀 / 吊打 / +xx pp!”）；
> - 严禁留空模板或把 `AUDIT_REJECT` / `KILLED` 路线放进 `promote` 晋级关口（诊断与转向请显式声明 `DIAGNOSIS / PIVOT` 并使用 `--intent diagnose`）；
> - 所有数字必须精确对应经过 SHA-256 绑定的 `metrics.json`（包括精确的标定阈值、字节占比与任务级指标）。

---

## 1. 基本信息与验证意图
- **Idea ID & 简称**：`{{IDEA_ID}}` — `{{SHORT_TITLE}}`
- **关口意图（Intent）**：`PROMOTE（晋级下一轮）` / `DIAGNOSIS（失败诊断 / PIVOT / DISCARD）`
- **源头论文（CCF-A）**：
- **当前主轨**：`{{TRACK}}` ｜ **`codebook_v3` 引擎**：`{{CODEBOOK_V3_ENGINE}}`
- **验证环境**：GPU Server (`{{MOBILE_PROXY_PROFILE}}`, `latency_source=measured_gpu`)
- **测试集一次性切分记录**：Dev IDs = `...` ｜ 本轮 Held-Out IDs = `...`（来自 `trace_ledger.json`）

## 1.5 宏观论文质量三问自检（先宏观、后技术细节 — 防 AI Auto-Research 假象）
- **① Problem 是否 meaningful / important / practical**：*(真实移动/Agent 场景刚需何在？为何不是人为构造的玩具瓶颈？)*
- **② Design 是否是 Minimal Effective Design（最小有效设计）**：*(每个模块与哪条具体 Challenge 1-对-1 对应？为何 specific to 目标应用场景？是否删掉任何组件都不行、且无 simpler/more intuitive alternative？)*
- **③ Closely Related Work 为何不能被简单适配（Why Simple Adaptation Fails）**：*(最接近的先验工作做最简单适配为何在机理与实测上均失效？)*

## 2. Pilot 三合一实测证据（卫生清理 + 未截断瓶颈 + 极简基线）
- **Baseline 卫生清理确认**：
- **未截断负载实测瓶颈（`bottleneck_exists`）**：
- **极简基线对照（`deadliest_trivial_baseline`）**：

## 3. 多路线实测对照表（严守等预算 ±10% 与任务级指标）
| 路线 | 预算轴与占比（`kv_bytes_read_frac`） | 实测延迟/显存（`measured_gpu`，含全额开销） | 可执行任务级指标 | 实际冻结参数/阈值 | 审计状态（含轮次）& 去留 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Origin_Baseline` | | | | | |
| `Deadliest_Trivial_Baseline` | | | | | |
| `route_1` | | | | | |
| `route_2` | | | | | |

## 4. 标杆级双机制六要素自检（仅晋级时填写；诊断模式改为实测残余瓶颈归因）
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
- **本关口请求 Claude Opus 5.6 拍板的具体问题（`PROCEED` / `REVISE` / `PIVOT` / `DOWNGRADE_TMC` / `DISCARD`）**：
