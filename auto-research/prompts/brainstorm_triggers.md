# 第一性原理发散脑暴与反启发式校准手册（v2）

> **设计目的**：大模型在想 Idea 时容易落入两种对称陷阱——要么过度保守（只会提“挂一个小网络/做量化/调阈值”），要么**用花哨系统黑话包装常规工程启发式**（把“固定 JSON 字段”包装成 Def-Use + TLB，把“运动量大唤醒 VLM”包装成 Codec-Gate）。
>
> **v2 根本改进**：
> 1. **PhD 研究 Scope 与源论文质量前置**：所有开源源头论文强制要求 **`GitHub Stars >= 20`**（过滤弱/冷门玩具库）；脑暴与筛选优先对齐 PhD 论文矩阵 **`On-device Adaptation`（`AI pipeline + Mobile constraints`; `data + model -> agent`）** 的 3 大核心操作——**`Data collection`**（已有 `Kollect* [Latency]`、机器人数据采集）、**`Memory management`**（已有 `RunFerence* [Latency]`，重点拓展 `Memory / Storage / Isolation-Trust / Updating` 约束）、**`Model adaptation`**（已有 `AdaShadow* [Latency]`、`TaskIT* [Memory]`）。
> 2. **前置轻戒律（防伪问题 & 防堆砌，严禁引导性防御八股）**：废除旧版“跨界系统隐喻词典”，改用 **4 条第一性原理追问轴**；脑暴前只守两条轻戒律——**(a) 真实痛点锚定**（问题必须 meaningful, important, practical，拒绝人为制造的玩具问题）与 **(b) 最小有效设计意识**（贴合具体目标应用场景、与 Challenge 1-对-1 对应，不为了凑双机制硬堆复杂度；也避开单改 reward/10 行规则的薄设计空间）。**严禁**在 Stage 1B 脑暴前强迫写长篇“审稿防御书/逐篇驳斥 Related Work”，避免预防性圆谎与扼杀 Wild-Card。
> 3. **后置独立验证（先宏观灵魂三问，后看技术细节）**：Stage 1C 读取**全量未排序完整卡片**，默认使用本机 `claude -p` 驱动的 **`Claude Opus 5.6 High`** 独立后验，先审 **Problem 意义与实用性 / Minimal Effective Design / 现有近邻工作为何不能简单适配**，再做 `codebook_v3` 两问删除检验 + `mobile_design_space_ok` + `phd_scope_fit` 把关，**明确保护原理扎实的 `MECH` 机制**，并按当前纯服务器验证模式过滤 `verifiability`。

---

## 一、零诱导双盲脑暴协议（Stage 1B）

对每一篇严格确认录用且代码可跑的 CCF-A 源头论文：
0. **零诱导客观事实卡（`source_brief.md`）**：由 `fetch_ccfa_candidates.py --emit-source-briefs` 自动生成，**只含标题、录用会议、arXiv 备注、验证过的 GitHub 仓库结构、原文摘要**，**严禁包含任何 `Observed Server-Centric Assumptions` 或迁移暗示**；生成后必须通过 `check_run_guards.py --mode source_brief`。
1. **Neon 独立脑暴**：只看零诱导 `source_brief.md`，按下方 4 条第一性原理轴独立产出 **≥2 稳健 + ≥2 Wild-Card** 完整卡片。
2. **Carbon 独立脑暴**：通过 `agy-strategist --task-type brainstorm`（内置 `flock` 进程锁 + 默认 `gemini-4-carbon-medium`）**在不看 Neon 草稿的前提下**独立产出 **≥2 稳健 + ≥2 Wild-Card** 完整卡片。
3. **强制去黑话与可验证性字段**：每条脑暴 Idea 必须写清：
   - **`codebook_v3_engine`**（9 大合法引擎之一：`SET / GOAL / INS / MECH / CAP / BOUND / XFER / PRIN / INFRA`；`MECH` 完全合法，严禁标 `SYS`）；
   - **`plain_language_reversal`**：1–2 句大白话讲清反转或核心替换，禁用装饰性系统隐喻；
   - **`deleted_claim_loss`（删除检验 Q1）**：拿掉这条核心主张，具体哪项可观测结果会立刻塌陷？
   - **`distinguishing_control`（删除检验 Q2）**：用什么同预算极简对照能把本方法和常规工程启发式区分开？
   - **`verifiability`**：诚实标注首个可证伪主张能否在学校 GPU 服务器直接验证（`gpu_proxy_ok` / `needs_device` / `needs_user_study`）；
   - **`first_falsifiable_observation`**：能一锤定音推翻该主张的最小单次观测是什么、在哪里测。
4. **全量无损送审**：合并 Neon + Carbon 的**全部完整卡片**（**禁止主控提前预筛或截断成 Top 6 摘要**），打乱顺序送入 Stage 1C。

---

## 二、4 条第一性原理追问轴（取代黑话隐喻词典）

### 轴 1：代价函数改写（`cost_function_rewrite`）
- **核心追问**：原论文把哪项真实主导代价（KV 字节读写量、峰值内存、Attention FLOPs、多轮工具循环 token 数、长尾步数）当成免费或算错了量级？能否通过形式化重建模（如期望代价最小化、DP、集合覆盖、效用调度）直接改写主导项？
- **标杆对照**：*AdaShadow*（前向分布 KL + 在线时延校准 DP 选层）；*TaskIT/LifeIT*（解耦效用驱动的 LoRA 压缩与切换）。

### 轴 2：信息与结构下界（`information_lower_bound`）
- **核心追问**：原论文为“任意无结构输入”付出了全量计算，但在真实 Agent/移动任务轨迹中，存在什么**可定量测出的信息冗余、重复模式或等价类结构**，使我们可以原则性地跳过、复用或压缩大部分计算而不损失可执行任务成功率？
- **标杆对照**：*Agent-X*（Agent 输出存在强局部重复 → 零 GPU n-gram 替代神经草稿模型）；*Kollect*（API 分组与槽位模式结构 → 对齐式早退编码 + 分组检索）。

### 轴 3：契约与问题边界重构（`contract_boundary_shift`）
- **核心追问**：原论文默认了怎样的输入输出接口、责任边界或执行时机（`GOAL` / `SET`）？如果改写任务契约（例如把“逐步生成机械编排代码”改写为“离线签名综合 + 运行时拦截”，或把“实时热路径硬算”改写为“按需延迟计算”），能否从源头消灭整个子问题？
- **标杆对照**：*RunFerence*（离线综合签名 + AST 拦截下放本地 Runtime + Set-Cover 紧凑观测视图）。

### 轴 4：零神经/低复杂度原语替换（`zero_nn_substitution`）
- **核心追问**：原方法里最吃显存/算力的辅助神经网络（Draft Model、Reranker、Verifier/Reward Model、反向传播梯度），能不能用**零参数统计量、无反传分布散度、离散组合优化或确定性程序分析**彻底替代，且在同等预算下明显赢过极简随机/阈值对照？

---

## 三、Stage 1C：后置“先宏观后细节”三问门 + `codebook_v3` 两问删除检验 + `MECH` 保护

> **参考标尺**：`/Users/fangmumu/Library/Mobile Documents/com~apple~CloudDocs/PHD/paper-library/analysis/unified_innovation_600/codebook_v3.md`
> **为什么放后置而非脑暴前**：若把严厉审稿清单前置给脑暴者，模型会写出“预防性防御八股”把平庸方案圆得滴水不漏；放在脑暴完成后的只读隔离 Gatekeeper（`Claude Opus 5.6 High`，本机 `claude -p`）执行，才能刺破“技术细节挑不出毛病的 AI auto-research 假象”。

将**全量未排名完整卡片**送入 **`agy-gatekeeper <batch_dir> --gate stage1c_screen --checkpoint ALL_UNRANKED_CARDS.md`**（默认 `claude-opus-5-6` + `--effort high`），再过 **`check_run_guards.py --mode stage1c`**：

0. **先宏观灵魂三问（Macro-First Gate，不先陷入技术细节）**：
   - **M1 Problem 价值（`problem_significance_ok`）**：问题本身是否 **meaningful, important, practical**？还是只存在于人为构造约束里的“玩具瓶颈”？（`false` 直接机械淘汰）
   - **M2 最小有效设计（`minimal_effective_design_ok`）**：设计是否不过分复杂、与 Challenge 1-对-1 对应、**specific to 目标移动/Agent 应用场景**，且不存在更简单直观（simpler, more intuitive）的替代设计？（`false` 直接机械淘汰）
   - **M3 为何不能简单适配（`simple_adaptation_rebuttal_ok` + `simple_adaptation_baseline`）**：是否讲清了为何 closely related work **不能被简单适配（cannot be simply adapted）** 来解决该目标问题？若纸面说不清，严禁直接放行 `KEEP_TOP_CANDIDATE`，要么淘汰，要么把最危险的 `simple_adaptation_baseline` 丢进 `KEEP_QUICK_FALSIFY_30M` 实测证伪。
1. **真正删除检验两问**：
   - **Q1 (`deleted_claim_loss`)**：拿掉核心主张，会失去哪项可观测结论？
   - **Q2 (`distinguishing_control`)**：什么廉价等预算对照能把它和常规做法区分开？
2. **明确 `MECH` 保护条款**：`MECH` 是 `codebook_v3` 的默认合法引擎。凡具备原理性替换、形式化优化或耦合机制设计，且能清晰说明为何在等预算下赢过 `deadliest_trivial_baseline` 的 `MECH` 候选，**必须放行**（严禁一刀切只留 `GOAL`/`INS`）。
3. **争议项 30 分钟小测通道（`KEEP_QUICK_FALSIFY_30M`）**：对存在争议但能给出清晰区分对照实验的候选，允许保留一次 ≤30 分钟极简证伪小测，避免误杀。
4. **纯服务器可验证性分流（`server_gpu_only` 默认开启）**：
   - 科学质量过关 **且** `verifiability == gpu_proxy_ok` → 进入 `recommended_for_pilot`（呈交用户选种，由 `init_idea_run.py --stage1c-json` 自动把 `deadliest_trivial_baseline` 下沉进 Pilot 任务单）；
   - 科学质量过关 **但** `verifiability ∈ {needs_device, needs_user_study}` → 诚实标为 **`DEFER_NOT_SERVER_VERIFIABLE`**（绝不诬陷成启发式，但移出当前纯服务器 GPU 验证队列，留待未来具备真机/用户实验条件时再启）；
   - 剥皮后无原理优势的工程规则/已过度拥挤无新意 → `KILL_HEURISTIC_OR_JARGON` 或 `KILL_CROWDED_OR_WEAK`，机械拦截。
