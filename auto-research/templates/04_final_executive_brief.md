# 终局验证一页式决策简报：`{{IDEA_ID}}` — `{{SHORT_TITLE}}`

> **数据溯源声明**：以下所有实验数字均已通过 `codex-auditor (GPT-6.3 Astra max)` 独立复核（`AUDIT_PASS`），并经 `agy-gatekeeper (Claude Opus 5.6 High, 本机 claude -p)` 宏观优先终局把关。

---

## 1. 顶部裁决卡（先宏观质量、后技术细节；大白话 + 小例子讲清）
- **推荐定档**：`[UbiComp Level]` / `[MobiCom Level]` / `[TMC Level ← 由 ___ 轨降级]` / `[Discard]`
- **一句话结论**：
- **大白话原理 + 具体小例子**：*(少堆黑话，用一个具体小例子讲清系统怎么 work；如有权衡则讲清代价与收益)*
- **宏观三问独立核验（Claude Opus 5.6）**：`Problem Meaningful/Important/Practical: ___` ｜ `Minimal Effective Design: ___` ｜ `Closely Related Work Simple-Adaptation Ruled Out: ___`
- **审计与把关状态**：`Astra max: AUDIT_PASS (P0=0)` ｜ `Claude Opus 5.6 High: {{DECISION}} (置信度: {{CONFIDENCE}})`

## 2. 动机实测证据（原 CCF-A 方法在移动端为何撞墙）
- 源头论文：
- 移动约束代理画像：`{{MOBILE_PROXY_PROFILE}}`
- 关键撞墙数字（2–3 条）：

## 3. 多路线赛马总览（为什么选了胜出方案、死了哪些死胡同）
| 路线 | 定位 | 一句话核心思路 | 核心指标（含开销） | 精度/成功率 | 结局与原因 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Origin_Baseline` | 原方法 | | | | 基线 |
| `Simple_Heuristic` | 强启发式 | | | | 强对照 |
| `route_1` | | | | | |
| `route_2` | | | | | |

## 4. 统一双机制框架与核心消融（终局每个独立模块须在端到端主指标上贡献净收益）
- **统一框架目标**：
- **Mechanism 1（Anchor）**：*(一句话原理 + Related Work 突破点 + 端到端主指标净收益)*
- **Mechanism 2（Synergy）**：*(一句话原理 + 与 M1 的非独立耦合闭环 + 端到端主指标净收益；不拿辅助指标替主指标无效找补)*
- **已剥离至 Implementation 的工程项**：

| 配置 | 主指标（含全额开销） | 相对提升 | 任务成功率 / 精度 | 辅助额外开销（时延 / 内存） |
| :--- | :--- | :--- | :--- | :--- |
| `Base` | | — | | — |
| `+ M1` | | | | |
| `+ M2` | | | | |
| **`+ M1 + M2`（完整框架）** | | | | |

## 5. 顶会审稿风险与端侧迁移落差（Astra + Claude Opus 5.6 联合红队）
1. **风险 1（最致命）**：`...` → *已有/待补缓解方案*：
2. **风险 2**：`...` → *已有/待补缓解方案*：
3. **服务器 GPU → 端侧（最多 Jetson）迁移落差**：*(说明显存带宽/功耗/温控差异与是否需要补 Jetson 端验证；不做手机端或真人实验)*

## 6. 请你拍板（如实给出各选项优缺点与风险判据）
- **[选项 A · 推荐]** 推进至论文正式实验阶段（服务器全量 Benchmark + 按需补 Jetson 端实测；Jetson 预计 >2.5h 提前报备）
- **[选项 B]** 按 **TMC Level** 路线转入期刊补强（扩多场景泛化 + 参数敏感性 + 理论边界）
- **[选项 C]** 归档放弃，写入负样本库并立即启动下一个候选 Idea
