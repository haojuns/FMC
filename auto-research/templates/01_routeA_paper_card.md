# Route A 候选 Idea 卡片：`{{IDEA_ID}}`

- **创建时间**：`{{DATE}}`
- **初筛档位**：`[A·稳健靠谱]` / `[B·高潜野路子]` / `[B-30m·争议小测]` / `[DEFER·需真机或真人]` / `[C·淘汰]`
- **预标轨道**：`[Track: UbiComp]` / `[Track: MobiCom]`
- **PhD 研究矩阵贴合度（`phd_scope_fit`）**：`core_memory_management`（高优空位） / `core_data_collection` / `core_model_adaptation` / `adjacent_agent_systems` / `out_of_scope`
- **移动端设计空间是否充实（`mobile_design_space_ok`）**：`true` / `false`（*必须足以支撑 2 个耦合机制的完整 Mobile 论文，严禁单改 reward/loss 或 10 行规则已解 80%*）
- **`codebook_v3` 主创新引擎**：`SET` / `GOAL` / `INS` / `MECH` / `CAP` / `BOUND` / `XFER` / `PRIN` / `INFRA`（*`MECH` 为合法默认类；严禁标 `SYS`*）
- **第一性原理追问轴**：`cost_function_rewrite` / `information_lower_bound` / `contract_boundary_shift` / `zero_nn_substitution`
- **灵感来源类型**：`Steady` / `Wild-Card`（产出方：`Neon` / `Carbon` / `双盲重合`）
- **纯服务器可验证性（`verifiability`）**：`gpu_proxy_ok` / `needs_device` / `needs_user_study`

---

## 1. 严格录用 CCF-A 源头论文信息
- **论文标题**：
- **录用会议与年份**：*(仅限已明确录用，剔除 Under Review / Workshop)*
- **已验证开源仓库 URL**：*(已校验非空含真实实现代码)*
- **原方法核心做法（2 句话）**：

## 2. 真实场景痛点、去黑话核心反转与两问删除检验（`codebook_v3`）
- **真实场景痛点与目标应用特异性（1 句，严禁造玩具问题或堆砌复杂度）**：
- **去黑话大白话核心反转（1–2 句，禁用装饰性系统黑话）**：
- **Q1 删除检验（`deleted_claim_loss`）**：拿掉这条核心主张，具体哪项可观测结果或结论会立刻塌陷？
- **Q2 廉价区分对照（`distinguishing_control`）**：用什么同预算极简对照能把本方法与常规工程启发式区分开？
- **为什么现有工作漏掉了这一点**：

## 3. 移动端轻量查重与 Claude Opus 5.6 Stage 1C（后置先宏观后细节）筛查
- **近似移动顶会/arXiv 检索记录**：*(MobiSys / MobiCom / SenSys / UbiComp / TMC)*
- **查重判定**：`PASS` / `HARD_COLLISION`
- **Claude Opus 5.6 `stage1c_screen` 裁决**：`KEEP_TOP_CANDIDATE` / `KEEP_WILDCARD_TEST_FIRST` / `KEEP_QUICK_FALSIFY_30M` / `DEFER_NOT_SERVER_VERIFIABLE` / `KILL_HEURISTIC_OR_JARGON` / `KILL_CROWDED_OR_WEAK`
- **宏观三问后验结果**：`problem_significance_ok` = `___` ｜ `minimal_effective_design_ok` = `___` ｜ `simple_adaptation_rebuttal_ok` = `___`
- **最致命极简基线（`deadliest_trivial_baseline`，自动下沉进 Pilot 任务单）**：
- **最危险近邻简单适配基线（`simple_adaptation_baseline`，自动下沉进 Pilot 任务单）**：

## 4. 首个可证伪观测与 Pilot 三合一闸门
- **首个可证伪观测（`first_falsifiable_observation`）**：哪一项单次观测如果失败就能直接推翻主张？在哪里测？（GPU 服务器 / 真机 / 真人）
- **验证底座与数据集（含可执行任务级指标）**：
- **直接止损线（Kill Condition）**：*(例如：卫生清理后未截断负载未突破预算阈值，或同预算 ±10% 下打不赢 `deadliest_trivial_baseline`)*
