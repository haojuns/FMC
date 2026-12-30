# 第一性原理双轨发散脑暴与反启发式校准手册（FMC v2.0）

> **设计目的**：大模型在想 Idea 时容易落入两种对称陷阱——要么过度保守（只会提“挂一个小网络/做量化/调阈值”），要么**用花哨系统黑话包装常规工程启发式**（把“固定 JSON 字段”包装成 Def-Use + TLB，把“运动量大唤醒 VLM”包装成 Codec-Gate）。
>
> **v2.0 根本改进（真正双轨 + 零 TMC + Jetson 等效手机 + Kollect 式 UbiComp 探索）**：
> 1. **PhD 研究 Scope 与双轨源论文门槛**：
>    - **`MobiCom` 轨（含 MobiSys / SenSys 系统效率轨）**：开源源头论文默认要求 **`GitHub Stars >= 20`**（过滤冷门玩具库）；每次脑暴必须回答“移动端真瓶颈上限在哪里、为什么通用算子/量化治不了”。
>    - **`UbiComp` 轨（含 IMWUT 人本情景交互轨）**：**不设 `Stars >= 20` 硬门槛**（允许公开真实 Trace/数据集/交互基准论文）；探索期参考 ***Kollect***——先在服务器/离线 Trace/Jetson 上验证“问题是否成立、在移动端是否有用、方法是否新颖”，**绝不因前期没有真人实验就提前卡死好想法**（真人实验留作确定方向后的论文后期补强）。
>    - 优先对齐 PhD 论文矩阵 **`On-device Adaptation`（`AI pipeline + Mobile constraints`; `data + model -> agent`）**：**`Data collection`**（`Kollect*`、机器人数据采集）、**`Memory management`**（`RunFerence*`，重点拓展 `Memory / Storage / Isolation-Trust / Updating`）、**`Model adaptation`**（`AdaShadow*`、`TaskIT*`）。
> 2. **前置轻戒律（防伪问题 & 防堆砌，严禁引导性防御八股）**：按轨道选用对应的 **4 条第一性原理追问轴**；脑暴前只守两条轻戒律——**(a) 真实痛点锚定**（问题必须 meaningful, important, practical）与 **(b) 最小有效设计意识**（贴合具体目标应用场景、与 Challenge 1-对-1 对应，不硬凑复杂度，也避开单改 reward/10 行规则的薄设计空间）。**严禁**在 Stage 1B 脑暴前强迫写长篇“审稿防御书/逐篇驳斥 Related Work”，避免预防性圆谎与扼杀 Wild-Card。
> 3. **后置独立验证（先宏观灵魂三问，后看技术细节）**：Stage 1C 读取**全量未排序完整卡片**，默认由本机 `claude -p` 驱动的 **`Claude Opus 5.6 High`** 独立后验，先审 **Problem 意义与实用性 / Minimal Effective Design / 现有近邻工作为何不能简单适配**，再做 `codebook_v3` 两问删除检验 + `mobile_design_space_ok` + `phd_scope_fit` 把关，**明确保护原理扎实的 `MECH` 机制**，按 `evidence_mode`（`server_measured | offline_trace | jetson_measured | unsupported`）分流；**无 TMC 降级档**，不达顶会标准直接淘汰。

---

## 一、零诱导双盲脑暴协议（Stage 1B）

对每一篇严格确认录用的 CCF-A 源头论文：
0. **零诱导客观事实卡（`source_brief.md`）**：由 `fetch_ccfa_candidates.py --emit-source-briefs` 自动生成，**只含标题、录用会议、arXiv 备注、验证过的 GitHub 仓库结构（优先展示实际核验通过的 `canonical_url`）、原文摘要**，**严禁包含任何 `Observed Server-Centric Assumptions` 或迁移暗示**；生成后必须通过 `check_run_guards.py --mode source_brief`。
1. **Neon 独立脑暴**：只看零诱导 `source_brief.md`，按目标轨道对应的 4 条第一性原理轴独立产出 **≥2 稳健 + ≥2 Wild-Card** 完整卡片。
2. **Carbon 独立脑暴**：通过 `agy-strategist --task-type brainstorm`（独立 `.agy_cli.lock` + 默认 **`gemini-4-carbon-high`**，超时自动回退 `medium`）**在不看 Neon 草稿的前提下**独立产出 **≥2 稳健 + ≥2 Wild-Card** 完整卡片。
3. **强制去黑话与可验证性字段**：每条脑暴 Idea 必须写清：
   - **`codebook_v3_engine`**（9 大合法引擎之一：`SET / GOAL / INS / MECH / CAP / BOUND / XFER / PRIN / INFRA`；`MECH` 完全合法，严禁标 `SYS`）；
   - **`plain_language_reversal`**：1–2 句大白话讲清反转或核心替换，禁用装饰性系统隐喻；
   - **`deleted_claim_loss`（删除检验 Q1）**：拿掉这条核心主张，具体哪项可观测结果会立刻塌陷？
   - **`distinguishing_control`（删除检验 Q2）**：用什么同预算极简对照能把本方法和常规工程启发式区分开？
   - **`verifiability`**：诚实标注首个可证伪主张的验证通道（`gpu_proxy_ok` / `offline_trace_ok` / `jetson_ok` / `needs_device` / `needs_user_study`）；
   - **`first_falsifiable_observation`**：能一锤定音推翻该主张的最小单次观测是什么、在哪里测（GPU 服务器 / 离线 Trace / Jetson）。
4. **全量无损送审**：合并 Neon + Carbon 的**全部完整卡片**（**禁止主控提前预筛或截断成 Top 6 摘要**），打乱顺序送入 Stage 1C。

---

## 二、MobiCom 系统轨：4 条第一性原理追问轴

> **MobiCom 天花板自检**：每次发散必须同时明确——移动端真瓶颈上限是什么？为什么通用算子优化、现成 INT4 量化或标准缓存策略治不了？

### 轴 1：代价函数改写（`cost_function_rewrite`）
- **核心追问**：原论文把哪项真实主导代价（KV 字节读写量、峰值内存、Attention FLOPs、多轮工具循环 token 数、长尾步数）当成免费或算错了量级？能否通过形式化重建模（期望代价最小化、DP、集合覆盖、效用调度）直接改写主导项？
- **标杆对照**：*AdaShadow*（前向分布 KL + 在线时延校准 DP 选层）；*TaskIT*（解耦效用驱动的 LoRA 压缩与切换）。

### 轴 2：信息与结构下界（`information_lower_bound`）
- **核心追问**：原论文为“任意无结构输入”付出了全量计算，但在真实 Agent/移动任务轨迹中，存在什么**可定量测出的信息冗余、重复模式或等价类结构**，使我们可以原则性地跳过、复用或压缩大部分计算而不损失可执行任务成功率？
- **标杆对照**：*Agent-X*（Agent 输出存在强局部重复 → 零 GPU n-gram 替代神经草稿模型）。

### 轴 3：契约与问题边界重构（`contract_boundary_shift`）
- **核心追问**：原论文默认了怎样的输入输出接口、责任边界或执行时机（`GOAL` / `SET`）？如果改写任务契约（例如离线签名综合 + 运行时拦截，或将实时热路径转为按需延迟计算），能否从源头消灭整个子问题？
- **标杆对照**：*RunFerence*（离线综合签名 + AST 拦截下放本地 Runtime + Set-Cover 紧凑观测视图）。

### 轴 4：零神经/低复杂度原语替换（`zero_nn_substitution`）
- **核心追问**：原方法里最吃显存/算力的辅助神经网络（Draft Model、Reranker、Verifier/Reward Model、反向传播梯度），能不能用**零参数统计量、无反传分布散度、离散组合优化或确定性程序分析**彻底替代，且在同等预算下明显赢过极简随机/阈值对照？

---

## 三、UbiComp 人本情景轨：4 条第一性原理追问轴

> **UbiComp 探索纪律（参考 *Kollect*）**：UbiComp 的价值核心在于**真实日常用户负担、情景感知、数据采集与交互体验**，绝不强行套用 KV 带宽指标，也绝不在探索期因缺少真人实验而放弃好点子——先在离线真实用户 Trace / 公开数据集 / GPU 服务器 / Jetson 上证伪问题与核心机制，真人实验留作后期补强。

### 轴 U1：日常用户负担压缩（`daily_user_burden`）
- **核心追问**：用户在真实日常移动端使用中（数据标注/采集、反复确认、纠错、等待响应）承受了哪项高摩擦负担？能否用原则性机制大幅压缩用户的操作步数、确认轮次或等待尾延迟？
- **标杆对照**：*Kollect*（压缩移动端日常数据采集与个性化交互的摩擦和等待）。

### 轴 U2：被忽视的情景信号（`missed_context_signal`）
- **核心追问**：现有云端/通用 Agent 忽略了移动日常轨迹中哪种天然存在的情景结构（操作习惯模式、App 切换上下文、槽位/指令局部性、历史交互周期性），导致反复问蠢问题或重复执行低效流程？

### 轴 U3：介入时机与打扰边界（`intervention_timing`）
- **核心追问**：系统什么时候该主动介入/确认/采集、什么时候该静默延后或批处理？能否将“固定频率打扰”重构为基于不确定性/交互收益的自适应介入策略？

### 轴 U4：跨天/长期个性化适应（`longitudinal_adaptation`）
- **核心追问**：用户在多日/多周使用中偏好、日常日程和常用任务分布会持续漂移，如何在端侧有限存储与极低用户打扰下持续适应个体习惯而不遗忘历史高频模式？

---

## 四、Stage 1C：后置“先宏观后细节”三问门 + `codebook_v3` 两问删除检验 + `MECH` 保护

> **参考标尺**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/paper-library/analysis/unified_innovation_600/codebook_v3.md`

将**全量未排名完整卡片**送入 **`agy-gatekeeper <batch_dir> --gate stage1c_screen --checkpoint ALL_UNRANKED_CARDS.md --verification-mode server_and_jetson`**，再过 **`check_run_guards.py --mode stage1c`**（v2.0 默认 **Fail-Closed**，缺宏观布尔值即拦截）：

0. **先宏观灵魂三问（Macro-First Gate）**：
   - **M1 Problem 价值（`problem_significance_ok`）**：问题本身是否 **meaningful, important, practical**？（`false` 或缺失直接机械淘汰）
   - **M2 最小有效设计（`minimal_effective_design_ok`）**：设计是否不过分复杂、与 Challenge 1-对-1 对应、**specific to 目标移动/Agent 应用场景**，且不存在更简单直观的替代设计？（`false` 或缺失直接机械淘汰）
   - **M3 为何不能简单适配（`simple_adaptation_rebuttal_ok` + `simple_adaptation_baseline`）**：是否讲清 closely related work 为何**不能被简单适配**？纸面说不清严禁 `KEEP_TOP_CANDIDATE`，仅可淘汰或降进 `KEEP_QUICK_FALSIFY_30M` 实测证伪。
1. **真正删除检验两问**：Q1 (`deleted_claim_loss`) 与 Q2 (`distinguishing_control`)。
2. **明确 `MECH` 保护条款**：原理扎实、能在等预算下明显赢过 `deadliest_trivial_baseline` 的 `MECH` 候选**必须放行**。
3. **争议项 30 分钟小测通道（`KEEP_QUICK_FALSIFY_30M`）**：避免误杀有潜力的边界候选。
4. **`server_and_jetson` 证据通道分流（Jetson 等效手机 + Kollect 式 UbiComp）**：
   - 科学质量过关 **且** `verifiability ∈ {gpu_proxy_ok, offline_trace_ok, jetson_ok}` 且 `evidence_mode ∈ {server_measured, offline_trace, jetson_measured}` → 进入 `recommended_for_pilot`；
   - 科学质量过关 **但** 必须依赖无法被 Jetson 替代的手机专属硬件或探索期即离不开活人在线交互（`verifiability ∈ {needs_device, needs_user_study}` 且 `evidence_mode == unsupported`）→ 诚实标为 **`DEFER_NOT_SERVER_VERIFIABLE`**；
   - 无原理优势的工程规则或无顶会空间 → `KILL_HEURISTIC_OR_JARGON` / `KILL_CROWDED_OR_WEAK`（**零 TMC 降级**）。
