# FMC（Fucking MobiCom）v1.0 科研实证骨架 SOP（证据优先主控总纲）

本文件是 **FMC（Fucking MobiCom）v1.0**（定版：`2026-12-30`）科研实证骨架在 **Antigravity 主窗口（`Gemini 4 Neon XHigh`）** 下的唯一最高执行规程（目录保留 `auto-research/` + `research-bridge/` 兼容路径）。所有阶段推进均必须通过 **`scripts/advance_stage.py`** 与 **`guardrails/check_run_guards.py`**，把“什么算有效证据”落实为不可绕过的机械状态机。

> **当前验证环境与报备边界**：自动化筛选与主力实验都在学校 GPU 服务器（`cityu` / `cityu_2`）执行（服务器 GPU 任务大于 1 小时直接走 `remote_job.py` 后台 `nohup` 运行，**无需报备**）；**不做物理手机端或真人实验，端侧最多在 Jetson 上验证**（Jetson 端任务预计超过 **2.5 小时**须提前报备，以内可自主执行）。因此 Stage 1C 机械分流掉必须依赖手机真机硬件或真人实验的 Idea（标为 `DEFER_NOT_SERVER_VERIFIABLE`），所有服务器实验必须汇报实测 GPU 指标（`latency_source: measured_gpu`）与可执行任务级指标，严禁用纸上带宽公式冒充实测。

---

## 0. 角色分工与 10 条不可逾越的机械红线

| 角色 | 调用方式 | 默认模型 | 职责边界 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | 当前 Antigravity 窗口 | `Gemini 4 Neon XHigh` | 调度全流程、与 Carbon 零诱导双盲脑暴、驱动 `advance_stage.py`、汇总绑定哈希的 `AUDIT_PASS` 数据并向人简报 |
| **长程战略规划师** | `../research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 第一性原理独立脑暴（`brainstorm`）、正交分叉（`branch_plan`）、双机制耦合（`coupling_design`）、强制继承 Opus 硬约束的失败重排（`failure_replan`）；内置 `flock` 锁 + 按任务拆会话 |
| **硬核执行引擎** | `../research-bridge/bin/codex-worker` | `gpt-6.3-astra`（默认 `max`） | 流式落盘秒存 `session_id`（超时不丢续跑）；长任务通过 `scripts/remote_job.py`（`submit --bind-files` / `poll` / `fetch`）绑定远端代码 SHA-256 溯源；须先过 `precheck exit 0` 与 `--mode code_lint` |
| **独立对抗审稿人** | `../research-bridge/bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 `max`：`precheck` / `kill_check` / `postcheck`） | 拷贝至 `/tmp` 隔离快照只读审计（杜绝跨目录读取，并自动挂载只读 `_whitelist/ENGINEERING_PITFALLS.md`）；按 `_r{N}.json` 编号计数 + 绑定 `spec_sha256` 与产物哈希；支持 `precheck`（1 轮为主）、`postcheck`（≤2 轮，超限返 exit `3` 交 `tiebreak`）、`kill_check`（止损路线有界快审） |
| **学术力度与关口终审** | `../research-bridge/bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（`effort=high`，支持 `CLAUDE_BIN` / `CLAUDE_GATEKEEPER_MODEL` / `CLAUDE_GATEKEEPER_EFFORT` 覆盖） | 纯只读禁工具禁会话持久化 + 独立 `.claude_cli.lock` `flock` 锁 + 哈希溯源：① 批量全量卡片 `stage1c_screen`（两问 Deletion Test + `MECH` 保护 + 服务器可验证性分流）；② `r1_to_r2`（含 `PIVOT` 与强约束输出）/ `final_triage` / `tiebreak`；③ 仅在新协议或公平性争议时按需调用 `spec_fairness`；④ 胜出立项后按需做 Method 叙事抛光 |

### 10 条硬红线（全部对应机械拦截，严禁口头绕过）
1. **唯一推进入口**：派发 Worker 与推进关口一律走 `scripts/advance_stage.py`；`precheck` 非 exit `0` 或 `spec_sha256` 不匹配，禁止启动 Worker。
2. **禁止空参绕过与空模板过关**：`check_run_guards.py --mode checkpoint` 自动发现本轮全部路线，空路线集、未填模板或含夸张词（“碾压/秒杀/+xx pp!”）一律 `GUARD_FAIL`。
3. **晋级与诊断彻底分离**：`--intent promote` 必须至少有 1 条 `AUDIT_PASS` 且 `kill_condition_triggered=false` 的路线；`AUDIT_REJECT` 或 `KILLED` 路线只能走 `--intent diagnose`（做 `PIVOT` / `DISCARD` / `failure_replan`），**严禁**作为晋级下一轮或立 M2 的依据。
4. **等预算 ±10%、实测口径与终局端到端主指标纪律**：`metrics.json` 必须包含 `bottleneck_exists`、`latency_source`、`kv_bytes_read_frac`、`iso_budget_axis`、`evaluated_trace_ids`、`split`、`task_level_metric_included`。读取字节差超 ±10% 禁止报精度差；MobiCom 非 Pilot 路线禁止以 `analytic_proxy` 作为主延迟依据；非 Pilot 路线必须包含可执行任务级指标。探索期可先跑出可行原型，但**迭代收尾时每个独立模块都必须在核心主指标（如真实端到端 Latency）上给出实打实的净收益，不拿功耗、显存等辅助指标替主指标无效的模块找补**。
5. **测试集一次性使用**：每轮 `heldout_test` 轨迹 ID 登记进 `trace_ledger.json`，**严禁**在后续轮次或 `failure_replan` 中重复用作验收测试集。
6. **零诱导双盲脑暴 + 源头严审（Star ≥ 20）+ 已验论文自动去重**：`fetch_ccfa_candidates.py --only-ccf-a --only-open-source --verify-github --min-stars 20 --emit-source-briefs` 只抓主会明确录用、GitHub **Star ≥ 20** 且含真实代码的论文，并**默认读取 `VERIFIED_PAPERS.md` 自动剔除所有已验证/已筛查过的顶会源论文**（支持 `--exclude-scope all|gpu_only` 与 `--no-exclude-ledger`）；`source_brief.md` 必须通过 `check_run_guards --mode source_brief`（严禁含 `Assumptions` 段）。
7. **全量卡片送 Stage 1C（后置先宏观后细节三问门 + PhD Scope）+ 入选终审 Stage 1D 靶向查重与简单适配失效核验**：Neon + Carbon 脑暴阶段严禁前置防御性审稿长文，全部完整卡片不预排不截断送 `Claude Opus 5.6 High`（本机 `claude -p` 只读隔离）做**先宏观后细节独立后验**（① `problem_significance_ok`：问题是否 meaningful/important/practical；② `minimal_effective_design_ok`：是否不过分复杂、与 Challenge 对应、specific to 目标应用场景、无更简单直观替代方案；③ `simple_adaptation_rebuttal_ok` + `simple_adaptation_baseline`：是否讲清 closely related work 为何不能简单适配，纸面说不清则严禁 `KEEP_TOP_CANDIDATE`，仅允许进 `KEEP_QUICK_FALSIFY_30M` 实测证伪）+ 两问 Deletion Test + `phd_scope_fit` + `mobile_design_space_ok`；原理扎实的 `MECH` 必须保护；需真机/真人的好点子诚实标 `DEFER_NOT_SERVER_VERIFIABLE`；**介入点 ① 选出的 1–3 个候选在跑任何 Stage 2 GPU 实验前，必须通过 Stage 1D `scoop_check.json` 机械核验**（含 `own_bib` + 外部实时检索源 + `simple_adaptation_barriers` 说明最近邻为何不能简单适配；Round 2/3 若新增 M2 `coupling_design`，须同步补查刷新；`r1_to_r2` 与 `final_triage` 中若 `macro_paper_quality_check` 任意宏观项为 `false`，机械禁止 `PROCEED`）。
8. **重排必须继承 Opus 约束**：`failure_replan` 必须传 `--opus-verdict` 与 `--consumed-test-ids` 并通过 `check_run_guards --mode replan_constraints` 核验。
9. **止损路线有界核验 + 自动沉淀与可机检避坑**：`KILLED` 路线跑 `codex-auditor --phase kill_check` 确认并非 P0 Bug 误杀后，由 `advance_stage.py record-negative` 自动记入 `negatives/INDEX.md`（含 `revoked` 列，默认 `false`）；已复现的硬工程坑固化到 `prompts/ENGINEERING_PITFALLS.md`（≤15 条）并由 `check_run_guards.py --mode code_lint` 静态阻断。
10. **所有桥接调用强制记账**：所有四桥调用自动写入 `.bridge/call_ledger.jsonl`（耗时、token、版本哈希、裁决），汇报时严格按时间戳与 `inputs_sha256` 陈述因果顺序。

---

## 1. 用户介入点（2+1 低打扰模式 & 大白话汇报纪律）
> **汇报风格纪律**：每次阶段汇报与方案取舍时，**少堆黑话，用大白话配一个具体小例子讲清原理和怎么 work**（可能是单纯优化，如有权衡则讲清代价与收益），并如实列出各选项的优缺点与风险判据，方便直接拍板。

1. **★ 介入点 ①（选种拍板）**：Stage 1C 完成全量卡片 `Opus High` 筛查与 `check_run_guards --mode stage1c` 后，向用户呈交 **`gpu_proxy_ok`** 的幸存候选清单（附大白话原理 + 小例子、`codebook_v3` 引擎、两问删除检验与最致命极简基线；同时单列 `DEFER_NOT_SERVER_VERIFIABLE` 清单备查）。
2. **★ 介入点 ②（终局定档拍板）**：Stage 5 完成 `final_triage` 后呈交一页式简报。
3. **★ 介入点 ③（仅异常/超预算/僵局兜底）**：审计返回 exit `3`（`TIEBREAK_REQUIRED`）且 Opus 仍要求人工拍板、**Jetson 端测试预计超过 2.5 小时**，或服务器单路超过异常兜底上限（8 小时）；普通 >1h 服务器 GPU 后台任务无需报备。

---

## 2. 六阶段全自动状态机

### Stage 1：严格录用抓取 → 第一性原理零诱导双盲脑暴 → 校准版 Stage 1C
1. **1A. 抓取、已验去重与零诱导事实卡**：
   `python3 scripts/fetch_ccfa_candidates.py --only-ccf-a --only-open-source --verify-github --min-stars 20 --emit-source-briefs ideas/<batch>/`
   （默认按 `VERIFIED_PAPERS.md` 自动剔除历史已验证/已筛查论文；若要纳入新批次筛查完但未开 GPU 的论文，批次结束后同步补录至 `VERIFIED_PAPERS.md` Section 2），并对每份 `source_brief.md` 跑 `check_run_guards.py --mode source_brief`。
2. **1B. 零诱导独立双盲脑暴**：
   按 `prompts/brainstorm_triggers.md` 的 **4 条第一性原理追问轴**（代价函数 / 信息下界 / 契约边界 / 零神经替换），Neon 独立产出完整卡片，Carbon 串行调用 `agy-strategist --task-type brainstorm`（自动 `flock` + 默认 `high`，超时自动回退 `medium`）独立产出完整卡片。
3. **1C. 全量未排名卡片送 `Claude Opus 5.6 High` + 机械守卫**：
   合并全部完整卡片为 `ALL_UNRANKED_CARDS.md`（不预排、不删减）→ 跑 `agy-gatekeeper <batch> --gate stage1c_screen --checkpoint ALL_UNRANKED_CARDS.md`（默认走本机 `claude -p` + `claude-opus-5-6` + `--effort high`）→ 跑 `check_run_guards.py --mode stage1c` → **触发 ★ 介入点 ①**。
4. **1D. 终选 1–3 项靶向查重门（Stage 1D Scoop-Check，严禁对全量 32 卡执行；仅在 Stage 2 GPU 前运行）**：
   选种并 `init_idea_run.py` 后，主控对入选候选的每个核心模块（`checked_modules`，1–3 项，**不含 QLoRA/KV cache 等通用底层基建**）与整体组合（`combined_system`）执行对抗式查重（`sources_checked` 必含 `own_bib` + 至少 1 项外部实时源 `arxiv|scholar_web|venue_proceedings`，`local_library` 可选；`queries_run` ≥ `len(checked_modules)+1` 条不同 ≥3 词查询），落盘 `<run_root>/scoop_check.json`（`schema: "scoop_check/v1"`，每模块与 `combined_system` 均须填最近邻 `module_collisions`）并过 `check_run_guards.py --mode scoop_check <run_root>/scoop_check.json`（`advance_stage.py dispatch-worker` 在 `pilot/phase0` 与 `pilot` 启动前自动强校验，存在时全阶段生效；Round 2/3 若 `.bridge/call_ledger.jsonl` 中存在晚于 `checked_utc` 的 `coupling_design` 记录则触发 `BLOCKED_SCOOP_STALE_M2` 强制补查 M2；旧 run 仅在文件缺失时可用 `--allow-skip-scoop-check` 兼容）。校准红线（“稍微紧一点，但依然不要太紧”）：
   - **冲突等级**：`LOW`（同大领域或仅共享底层基建，绝不杀）｜`MEDIUM`（单模块同机制族但设定/约束不同）｜`HIGH`（同机制+同设定+同模块，需可核验 arXiv/DOI/URL/Venue+Year 引文且 `overlap_mechanism ≥ 40` 字）｜`FATAL`（已有工作覆盖完整组合系统与核心主张，须可核验引文）。
   - **裁决真值表**：仅全为 `LOW` 时允许 `CLEAR`；出现 `MEDIUM` 或部分核心模块 `HIGH` 时必须 `DIFFERENTIATE` 并给出逐项 `differentiation_plan`（`HIGH` 仅允许 `DELETE|NARROW`，`MEDIUM` 允许 `DELETE|NARROW|REFRAME`，禁止 `REPLACE`，每条 `delta ≥ 30` 字）；仅当存在 `FATAL` 或**全部核心模块**均为 `HIGH` 时必须 `SCOOPED_KILL`（防止无据误杀，同时阻断派发并走 `record-negative` 归档）。
   - **最小 `scoop_check.json` 结构**：`{schema, idea_id, candidate_id, checked_utc, checked_modules:[{id, mechanism}], queries_run:[...], sources_checked:[...], module_collisions:[{module, title, venue_or_arxiv, overlap_mechanism, severity, self_overlap}], simple_adaptation_barriers:[{prior_work, naive_adaptation, why_adaptation_fails}], verdict, differentiation_plan:[{module, against, action, delta}], summary}`。

### Stage 2：Pilot Phase-0 瓶颈先验门 → 三合一证伪闸门
用户选种后运行：
`python3 scripts/init_idea_run.py <idea_id> --track <MobiCom|UbiComp> --source-paper "<Title (Venue, arXiv:..., github)>" --stage1c-json <verdict.json> --candidate-id <ID>`
（自动校验 Stage 1C 放行、自动把 `deadliest_trivial_baseline` 与 `first_falsifiable_observation` 注入 `pilot/task_spec.md`、创建 `trace_ledger.json`，并自动将该源论文幂等登记/升级到 `VERIFIED_PAPERS.md` Section 1）。
1. **Stage 2A（`pilot/phase0/` 瓶颈先验门，禁止写方法代码）**：先在 `pilot/phase0/` 编写 **≤300 行纯基线 + 极简基线验瓶颈脚本**（通过 `check_run_guards.py --mode code_lint` 与 `precheck`），用 `remote_job.py submit --bind-files` 跑完并输出 `pilot/phase0/metrics.json`（含 `code_sha256` 与 `runtime_env`）。若 `bottleneck_exists=false`，`advance_stage.py dispatch-worker pilot` 将机械阻断方法派发，仅允许走 `kill_check` + `record-negative` 止损归档；
2. **Stage 2B（`pilot/` 方法实现与等预算快验）**：确认 `pilot/phase0/metrics.json` 中 `bottleneck_exists=true` 后，完善 `pilot/task_spec.md`（含 **① 对齐 Phase-0 基线卫生、② 等预算 ±10% 对比 `deadliest_trivial_baseline`、③ 一次性 `dev` / `heldout_test` 切分**）并过 `codex-auditor pilot --task-file task_spec.md --phase precheck`（exit `0`）；
3. `advance_stage.py dispatch-worker pilot --task-file task_spec.md --allow-network`（自动检查 Phase-0 门；远程脚本必须先过 `--mode code_lint` 并用 `remote_job.py submit --bind-files` 执行）；
4. `codex-auditor pilot --task-file task_spec.md --phase postcheck`（若止损走 `kill_check`）+ `check_run_guards.py --mode route pilot`（自动核验 `code_sha256` 与 `bound_files` 溯源）；
5. 若打不赢极简基线触发止损，经 `kill_check` 认证后自动 `record-negative` 归档（`revoked=false`）。

### Stage 3：Round 1 多路线并行赛马与实测诊断
1. `agy-strategist --task-type branch_plan` 设计 3–4 条正交路线（仅当采用新评测协议或存在公平性争议时按需调用 `agy-gatekeeper --gate spec_fairness`）；
2. 每条路线在独立目录走 `precheck (exit 0)` → `advance_stage.py dispatch-worker` → `postcheck` / `kill_check`；
3. 若全线失败或需归因，走 `advance_stage.py run-gatekeeper --gate r1_to_r2 --stage round1 --checkpoint round1/CHECKPOINT.md --intent diagnose` 拿 Opus 裁决（`REVISE` / `PIVOT` / `DISCARD`）+ 硬约束，再以 `--opus-verdict` + `--consumed-test-ids` 调 `Carbon failure_replan` 并过 `check_run_guards --mode replan_constraints`；
4. 若至少 1 条路线 `AUDIT_PASS` 且未触发止损，先跑一次**残余瓶颈实测诊断**（再设计 M2），走 `--intent promote` 调 `advance_stage.py run-gatekeeper --gate r1_to_r2`。

### Stage 4：Round 2–3 双机制耦合收敛与强压测
1. `agy-strategist --task-type coupling_design --opus-verdict ... --consumed-test-ids trace_ledger.json` 基于实测残余瓶颈设计 M2；
2. 在全新未看过的 `heldout_test` 切分上跑齐 `Base / +M1 / +M2 / +M1+M2`、强基线、决定性阈值 INT4 抽测，**确认每个独立模块都在核心端到端主指标（如真实 Latency）上贡献净收益（不用辅助指标替主指标无效模块找补）**；如需端侧性能校验最多在 Jetson 上进行（预计 >2.5 小时须提前报备），终局审计确认 `codex-auditor --phase postcheck --effort max`。

### Stage 5：终局定档与一页式汇报
1. `advance_stage.py run-gatekeeper --gate final_triage --stage round3 --checkpoint final/CHECKPOINT.md --intent promote`；
2. 按绑定哈希的 `AUDIT_PASS (max)` 产物与 Opus 裁决生成 `final/EXECUTIVE_BRIEF.md`（绝不虚构先后顺序或联合诊断）→ **触发 ★ 介入点 ②**；
3. 用户拍板写论文后再按需用 `Claude Opus 5.6` 做 Method 叙事抛光。
