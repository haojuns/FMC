# 标杆论文方法模块力度标尺（Method Granularity Rubric）

本标尺直接校准自你的 5 篇标杆论文：**AdaShadow (SenSys)**、**TaskIT/LifeIT (CVPR+TMC)**、**Kollect (UbiComp)**、**RunFerence (MobiCom)**、**Agent-X (MobiSys)**，用于 Round 2 机制定型与 `Claude Opus 5.6` 关口终审。

---

## 一、顶会“先宏观、后细节”总门禁 + 独立机制 6 要素（Method Bar）

> **防“AI Auto-Research 假象”总原则**：审稿与关口终审**严禁先陷入技术细节/公式/消融表**，否则任何工程整洁的 auto-research 方案都会显得“挑不出 weakness”。任何方案进入 Round 2 或冲顶会前，必须先过以下 **宏观三问（Macro-First Gate）**：
> 1. **Problem 是否 meaningful, important, practical**：解决的是真实移动/Agent 部署中的硬痛点，而非为了凑实验人为构造的玩具场景。
> 2. **Design 是否是 Minimal Effective Design（最小有效设计）**：① 不过分复杂（**严禁为了凑“双机制”硬塞第二个模块**，M2 只能在 M1 跑出实测残余瓶颈后自然长出）；② 每个模块与具体 Challenge 严格 1-对-1 对应；③ **Specific to 目标应用场景**（利用移动/Agent 特有结构属性，而非通用 ML 套壳）；④ 不存在 **simpler, more intuitive alternative** 就能达到同等效果。
> 3. **Closely Related Work 为何不能被简单适配（Why Simple Adaptation Fails）**：必须从机理与实测双层面证明，拿最接近的已有工作做简单适配（调参/换 prompt/标准量化剪枝/加轻量 wrapper）会根本性失效；否则就没有设计新方法的必要性。

一个能放进顶会（MobiCom / MobiSys / SenSys / UbiComp）或 TMC Method 章节的机制，**既不能是拍脑袋的启发式规则，也不能是为了显复杂而堆砌的过度设计**，必须完整落清以下 **6 要素**（直接对齐 *AdaShadow / TaskIT* 的论证骨架）：

1. **明确目标、Challenge 对应与 I/O（Goal + Challenge Alignment + I/O）**：一句话说清机制吃什么输入、吐什么输出、**严格一一对应哪一条具体 Challenge**，且删除它没有更简单直观的替代方案。
2. **学术锚点与“简单适配为何失效”（Related Work → Why Simple Adaptation Fails）**：明确指出最接近的已有工作，并证明**为什么移动设备/移动 Agent/用户交互的某个特有属性**让直接套用或简单适配（simple adaptation）必然失效（严禁泛泛而谈“现有方法太慢/太重”）。
3. **可验证的实证洞察（Empirical Observation）**：不是空口假设，而是能在 Pilot 或 Trace 中画出一张 Motivation 图直接证明的规律（例如：分布偏移反映在前向通道统计量中；API 命令自然按分组聚类；Prefill 与 Decode 在多步间相互反弹）。
4. **非启发式核心思想（Principled Key Idea）**：拥有清晰的形式化/算法/系统抽象（如期望代价最小化、DP、Set-Cover、分组配额分配、无反传统计代理、前缀不可变运行时拦截、n-gram 草稿匹配），且能清晰说明**为什么它本质上优于简单启发式**（如静态 LRU、固定阈值、简单 BM25）。
5. **非独立耦合接口（Non-Independent Coupling）**：框架内的 **Mechanism 1** 与 **Mechanism 2** 绝不能是“两个互不相干的补丁硬拼在一起”，必须满足以下至少一种深耦合关系：
   - *因果闭环耦合*：M1 解决了主瓶颈但诱发了副作用 X，M2 利用 M1 的内部信号消除 X 并反哺 M1（如 *RunFerence* 卸载解码诱发观测膨胀，由紧凑暴露视图闭环消解）；
   - *上下游对齐耦合*：M2 的决策目标显式对齐 M1 的下游结构约束，单独替换会破坏整体最优（如 *Kollect* 的早退编码器必须与下游分组检索器对齐）；
   - *共享预算联合优化*：M1 与 M2 共享同一移动受限资源预算（RAM/带宽/延迟 SLO），通过联合调度实现 `M1+M2 > M1单独 + M2单独` 的协同增益（如 *AdaShadow* 的重要性评估 + 在线延迟校准 → DP 联合调度）。
6. **自身开销、独立消融与终局端到端主指标净收益（Cost + Ablation + End-to-End Net Gain）**：探索期允许先做出可行原型，但**迭代收尾定型时，每个独立模块都必须在核心主指标（如真实端到端 Latency）上给出实打实的净收益**，明确报告额外时间/显存/准备开销，并在 `Base` / `+M1` / `+M2` / `+M1+M2` 消融中各自展示清晰贡献；**严禁拿功耗、显存等辅助指标替主指标无效的模块找补**。

---

## 二、硬边界：Method 模块 vs. Implementation 工程细节

凡是实验有效、但属于以下类别的技巧，**一律不得包装成 Method 创新模块**，必须老实剥离到 **`Implementation`** 章节（就像 *LifeIT* 把 device-readiness trigger 明确划归 Implementation）：

| 属于 `Method` 级创新机制 | 必须剥离到 `Implementation` 的工程细节 |
| :--- | :--- |
| 形式化的代价/效用决策规则（含模型与边界） | 硬编码的魔数阈值、固定 sleep 防抖、经验重试退避 |
| 改变问题抽象的新数据结构/视图/索引（如 Set-Cover 视图、API 分组库） | SQLite WAL 持久化队列、原子文件替换、异步后台线程 |
| 零参数或对齐式机制替代重组件（如 n-gram 草稿、无反传分布偏移评估） | 防死循环兜底守卫、设备温控/电量的轮询就绪触发器 |
| 跨模块信号传递与联合调度算法 | 批处理胶水代码、推理引擎参数开关、现成量化格式切换 |

---

## 三、轨道与三档定级对照表

| 最终定档 | 轨道归属 | 必须同时满足的核心条件 |
| :--- | :--- | :--- |
| **`UbiComp Level`** | 人机交互 / 用户体验轨 | ① 主指标直接服务于人（交互等待时间、确认/纠错轮次、用户打扰/个性化体验）；② 强实证动机 + 双机制全部过 6 要素标尺且深度耦合；③ 显著击败强 Baseline 与极简启发式；④ 通过 `Astra max` 与 `Claude Opus 5.6` 双审 |
| **`MobiCom Level`** *(含 MobiSys / SenSys)* | 移动系统效率轨 | ① 主指标服务于移动系统约束突破（系统延迟、显存/KV、能耗/温控、异构效率）；② 强实证动机 + 双机制全部过 6 要素标尺且深度耦合；③ 显著击败强 Baseline 与极简启发式；④ 通过 `Astra max` 与 `Claude Opus 5.6` 双审 |
| **`TMC Level`** | 由 UbiComp 或 MobiCom 轨统一降级承接 | 实验**确定有效、可复现、双机制完整**，但存在：场景需求稀缺性/反直觉度一般、创新跨度偏稳健渐进、或更适合通过理论分析/多场景泛化扩展为期刊长文 |
| **`Discard`** | 淘汰入负样本库 | 动机不成立 / 开销抵消收益 / 打不过简单启发式 / 强依赖不现实假设 |
