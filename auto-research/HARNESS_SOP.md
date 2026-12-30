# FMC（Fucking MobiCom）v2.0 科研实证骨架 SOP（双轨证据优先主控总纲）

本文件是 **FMC（Fucking MobiCom）v2.0**（定版：`2026-12-30`）科研实证骨架在 **Antigravity 主窗口（`Gemini 4 Neon XHigh`）** 下的唯一最高执行规程（目录保留 `auto-research/` + `research-bridge/` 兼容路径）。所有阶段推进均必须通过 **`scripts/advance_stage.py`** 与 **`guardrails/check_run_guards.py`**，把“什么算有效证据”落实为不可绕过的机械状态机。

> **双轨聚焦与定档纪律（彻底取消 TMC 降级档）**：本骨架**只面向 `MobiCom`（含 MobiSys / SenSys 系统效率轨）与 `UbiComp`（含 IMWUT 人本情景交互轨）两条顶会轨道**；达不到顶会标准直接 `Discard` 沉淀进负样本库，**不再设置任何期刊降级承接档**。
>
> **验证环境与报备边界（Jetson 等效手机 + Kollect 式 UbiComp 探索）**：
> 1. 主力验证在学校 GPU 服务器（`cityu` / `cityu_2`）执行（服务器 GPU 任务大于 1 小时直接走 `remote_job.py` 后台 `nohup` 运行，**无需报备**）；
> 2. **端侧测试直接把 NVIDIA Jetson 当成手机等价测试底座**（`edge_device_scope: jetson_as_mobile`；Jetson 端任务预计超过 **2.5 小时**须提前报备并传 `--user-approved`，2.5 小时以内可自主执行）；
> 3. **UbiComp 探索期不因缺少真人实验而提前卡死（参考 *Kollect*）**：先在 GPU 服务器 / 离线真实用户 Trace / 公开数据集 / Jetson 上跑通“问题是否成立、移动端是否有实用价值、方法是否足够新颖”（`evidence_mode ∈ {server_measured, offline_trace, jetson_measured}`），真人实验留作确定中稿方向后的论文后期补强。只有连离线 Trace/代理观测都无法证伪、离开特定手机硬件或实时真人就寸步难行的 Idea 才标为 `DEFER_NOT_SERVER_VERIFIABLE`（`evidence_mode: unsupported`）。

---

## 0. 角色分工、两模块 5 条铁律与 10 条机械红线

| 角色 | 调用方式 | 默认模型 | 职责边界 |
| :--- | :--- | :--- | :--- |
| **主控总管 & 对人汇报** | 当前 Antigravity 窗口 | `Gemini 4 Neon XHigh` | 调度全流程、与 Carbon 零诱导双盲脑暴、驱动 `advance_stage.py`、汇总绑定哈希的 `AUDIT_PASS` 数据并向人用大白话+小例子简报 |
| **长程战略规划师** | `../research-bridge/bin/agy-strategist` | `gemini-4-carbon-high`（超时自动回退 `medium`） | 双轨第一性原理独立脑暴（`brainstorm`）、正交分叉（`branch_plan`）、双机制耦合（`coupling_design`，受 5 条模块标准约束）、强制继承 Opus 硬约束的失败重排（`failure_replan`）；内置 `flock` 锁 + 递归 JSON Schema 强校验 |
| **硬核执行引擎** | `../research-bridge/bin/codex-worker` | `gpt-6.3-astra`（默认 `max`，CLI `--effort`） | 流式落盘秒存 `session_id`（超时不丢续跑）；长任务通过 `scripts/remote_job.py`（强制 `--bind-files` 执行前 SHA-256 校验 + 不可覆盖作业 JSON + Jetson >2.5h 审批门）；须先过 `precheck exit 0` 与 `--mode code_lint` |
| **独立对抗审稿人** | `../research-bridge/bin/codex-auditor` | `gpt-6.3-astra`（全阶段默认 `max`：`precheck` / `kill_check` / `postcheck`） | 拷贝至 `/tmp` 隔离快照只读审计（符号链接防逃逸 + 自动挂载 `_whitelist/ENGINEERING_PITFALLS.md`）；硬轮次上限（`precheck ≤ 2`、`postcheck ≤ 2`、`kill_check ≤ 1`），超限在调用模型前即机械返 exit `3` 交 `tiebreak`；`audit_index.json` 权威记录 `effort`、`spec_sha256`、`artifact_hashes` 与 `isolation_violations` |
| **学术力度与关口终审** | `../research-bridge/bin/agy-gatekeeper`（底层：本机 `claude -p`） | `claude-opus-5-6`（默认 `effort=high`，支持环境变量覆盖） | 纯只读禁工具禁会话持久化 + 独立 `.claude_cli.lock` + 120,000 字符上限 + 一致性硬锁：① 全量卡片 `stage1c_screen`（先宏观后细节 + 两问 Deletion Test + `MECH` 保护 + `evidence_mode` 分流）；② `r1_to_r2`（含两模块 5 条标准、`PIVOT` 与硬约束）/ `final_triage`（仅允许 `PROCEED` 或 `DISCARD`，零降级档）/ `tiebreak`；③ 按需 `spec_fairness` |

### 强制双机制（M1 + M2）与两模块 5 条通用标准
所有最终成型论文必须具备**两个深度耦合的核心机制（M1 + M2）**，且严格满足以下 **5 个内容无关标准**：
1. **边界正交，合而成环**：两个模块按系统的核心语义分工来切分（而不是机械按底层执行阶段硬切），彼此职责清晰不打架，合起来刚好串成完整的端到端工作周期。
2. **顺势协同，拒绝“两张皮”**：两个模块不能是互不相关的拼盘——后一个模块要能自然承接或低开销复用前一个模块的中间信息/结果，或由前一个模块暴露出的残余瓶颈自然引出，整套系统一脉相承。
3. **各有独立厚度，不硬拆、不硬凑**：每个模块及下属小节都必须立得住自己独立的非平凡挑战，不能把一个简单步骤硬切成两节凑篇幅，也不能把零散工程技巧“摊大饼”式拼成一节。
4. **各自对主指标有净贡献（经得起单独消融）**：两个模块在最终端到端主指标（如真实 Latency 或 UbiComp 核心用户指标）上都必须各自有实打实的净收益，拆掉任何一个都会明显变慢或掉点——绝不靠强模块拖弱模块凑数，也不用功耗/显存等辅助指标替主指标无效模块找补。
5. **设计语言与判据尽量统一**：两个模块之间尽量沿用同一套简洁、自适应的机制或统计准则（少堆各自独立的手工阈值），让整套方法读起来凝练、有整体感。

### 10 条硬红线（全部对应机械拦截，严禁口头绕过）
1. **唯一推进入口**：派发 Worker 与推进关口一律走 `scripts/advance_stage.py`；`dispatch-worker` 自动跑现有脚本 `code_lint`、核验 `precheck` 无 `tiebreak_required` / `isolation_violations` 且 `spec_sha256` 精确匹配；绕过开关（`--allow-skip-*`）强制记账进 `call_ledger.jsonl`。
2. **禁止无效/残缺实验晋级与空模板过关**：凡 `metrics.json` 含 `decision_valid=false`、`eligible_for_promotion=false`、`status/verdict_status ∈ {INVALID_RUN, INSUFFICIENT_EVIDENCE, INCOMPLETE_NO_ADVANCE, ERROR, FAILED}` 或 `phase0` 瓶颈探针，机械禁止晋级；`check_run_guards --mode checkpoint` 自动发现本轮全部路线，忽略模板引用块（`>`）但拦截正文夸张词与空模板。
3. **晋级与诊断彻底分离**：`--intent promote` 必须至少有 1 条 `AUDIT_PASS`、有效且 `kill_condition_triggered=false` 的非 Phase-0 路线；`AUDIT_REJECT` / `KILLED` 路线只能走 `--intent diagnose` 做 `PIVOT` / `DISCARD` / `failure_replan`；`final_triage` 禁止在 `pilot`/`phase0` 上调用，且只允许 `PROCEED`（达标 `MobiCom` 或 `UbiComp`）或 `DISCARD`。
4. **双轨差异化指标 + 相对 ±10% 等预算 + 跨轨硬锁定**：
   - `MobiCom` 轨：必须汇报预算轴（`kv_bytes_read_frac` 或 `budget`）、实测延迟（`measured_gpu` / `measured_jetson` / `measured_real_device`，禁用 `analytic_proxy`）与可执行任务级指标；
   - `UbiComp` 轨：面向人本/交互/数据采集主指标，**不再强塞假的 `kv_bytes_read_frac`**，允许 `offline_trace_measured` / `measured_gpu` / `measured_jetson`；
   - **相对 ±10% 等预算校验**：以 `|method - baseline| / baseline > 10%` 判定（移除 `iso_budget_comparison=false` 自绕过漏洞，并用词边界匹配精度字段避免 `memory_mb` 误触），同时核验 `metrics.track` 与 `STATE.md` / `task_spec.md` 一致（防 `TRACK_MISMATCH`）。
5. **测试集一次性使用与单一根账本**：全 run 唯一 `trace_ledger.json` 位于 `<run_root>/`（`init_idea_run.py --force` 也不清空非空账本）；账本损坏按硬错误拦截；跨路线及同路线改写 `task_spec.md` 后的 held-out 复用一律阻断（仅同 `eval_batch_id` 配对消融除外）。
6. **双轨源头抓取 + 已验论文自动去重 + 零诱导事实卡**：`fetch_ccfa_candidates.py` 覆盖 CCF-A AI + Mobile/UbiComp（含 `MobiCom/MobiSys/SenSys/UbiComp/IMWUT/CHI`），正确拒绝 `"Not accepted / Rejected"` 注释，按 `--track MobiCom`（默认 `Stars ≥ 20`）或 `--track UbiComp`（默认 `Stars ≥ 0`，允许 Trace/数据集论文）过滤，默认读取 `VERIFIED_PAPERS.md` 自动去重，且 `source_brief.md` 优先展示真实核验通过的 `canonical_url` 并过 `--mode source_brief`。
7. **全量卡片送 Stage 1C（闭环 Fail-Closed 宏观三问门）+ Stage 1D 靶向查重与简单适配屏障**：Stage 1B 脑暴零诱导且不前置审稿八股；Stage 1C 全量卡片送 `Claude Opus 5.6 High`，`check_run_guards --mode stage1c` 对宏观三问布尔值与 `phd_scope_fit` **默认 Fail-Closed**（缺字段即拦截），并支持 `gpu_proxy_ok | offline_trace_ok | jetson_ok`；Stage 1D `scoop_check.json` 拦截未来时间戳、强制填写 `simple_adaptation_barriers`；Round 2/3 新增 M2 须同步刷新。
8. **重排必须继承 Opus 约束**：`failure_replan` 必须传 `--opus-verdict` 与 `--consumed-test-ids` 并通过 `check_run_guards --mode replan_constraints` 核验。
9. **止损核验 + 负样本防污染 + 原地撤销**：`advance_stage.py record-negative` 强制校验 `decision_valid != false` 且已有匹配当前 `metrics.json` SHA-256 的 `kill_check` / `postcheck` `AUDIT_PASS`（仅 `--from-scoop-kill` / `--from-gatekeeper-discard` 例外），同日不互相覆盖；事后查出 P0 工程 Bug 时用 `advance_stage.py revoke-negative <NEG_ID> --reason ...` 原地标 `revoked=true`。
10. **代码执行溯源全闭环 + 审计权威记账**：`remote_job.py submit` 默认强制 `--bind-files`，远端执行前校验 SHA-256（不符直接中止不跑实验）并写不可覆盖的 `remote_job_<job_id>.json`；`check_run_guards --mode route` 按 `job_id`/最新有效作业核验（不受过期 smoke 误伤）、优先匹配当前 `metrics.json` SHA 的 `kill_check`/`postcheck`、复核 `run.log`/`task_spec.md` 哈希，并从 `audit_index.json` 读取权威 `effort`。

---

## 1. 用户介入点（2+1 低打扰模式 & 大白话汇报纪律）
> **汇报风格纪律**：每次阶段汇报与方案取舍时，**少堆黑话，用大白话配一个具体小例子讲清原理和怎么 work**（可能是单纯优化，如有权衡则讲清代价与收益），并如实列出各选项的优缺点与风险判据，方便直接拍板。

1. **★ 介入点 ①（选种拍板）**：Stage 1C 完成全量卡片 `Opus High` 筛查与 `check_run_guards --mode stage1c` 后，向用户呈交可验证候选清单（`gpu_proxy_ok` / `offline_trace_ok` / `jetson_ok`，附大白话原理 + 小例子、`codebook_v3` 引擎、两问删除检验与最致命极简基线；单列 `DEFER_NOT_SERVER_VERIFIABLE` 备查）。
2. **★ 介入点 ②（终局定档拍板）**：Stage 5 完成 `final_triage` 后呈交一页式简报（仅 `MobiCom Level` / `UbiComp Level` / `Discard`）。
3. **★ 介入点 ③（仅异常/超预算/僵局兜底）**：审计返回 exit `3`（`TIEBREAK_REQUIRED`）且 Opus 仍要求人工拍板、**Jetson 端测试预计超过 2.5 小时**（`remote_job.py` 自动触发 `BLOCKED_JETSON_APPROVAL_REQUIRED`），或服务器单路超过异常兜底上限（8 小时）；普通 >1h 服务器 GPU 后台任务无需报备。

---

## 2. 六阶段全自动状态机

### Stage 1：双轨严格抓取 → 第一性原理零诱导双盲脑暴 → 校准版 Stage 1C → Stage 1D 查重
1. **1A. 抓取、已验去重与零诱导事实卡**：
   - MobiCom 轨：`python3 scripts/fetch_ccfa_candidates.py --track MobiCom --only-ccf-a --only-open-source --verify-github --emit-source-briefs ideas/<batch>/`（默认 `min_stars=20`）
   - UbiComp 轨：`python3 scripts/fetch_ccfa_candidates.py --track UbiComp --only-ccf-a --verify-github --emit-source-briefs ideas/<batch>/`（默认 `min_stars=0`，不误杀 Trace/数据集论文）
   对每份 `source_brief.md` 跑 `check_run_guards.py --mode source_brief`。
2. **1B. 零诱导独立双盲脑暴**：
   按 `prompts/brainstorm_triggers.md` 的双轨第一性原理追问轴（MobiCom 4 轴 + UbiComp 4 轴），Neon 与 `agy-strategist --task-type brainstorm`（Carbon）独立双盲产出完整卡片。
3. **1C. 全量未排名卡片送 `Claude Opus 5.6 High` + Fail-Closed 机械守卫**：
   合并全部完整卡片为 `ALL_UNRANKED_CARDS.md` → `agy-gatekeeper <batch> --gate stage1c_screen --checkpoint ALL_UNRANKED_CARDS.md --verification-mode server_and_jetson` → `check_run_guards.py --mode stage1c` → **触发 ★ 介入点 ①**。
4. **1D. 终选 1–3 项靶向查重门（Stage 1D Scoop-Check）**：
   `init_idea_run.py` 初始化后（校验 `--track` 与 Stage 1C 一致，自动在 `VERIFIED_PAPERS.md` 记为 `stage2_initialized`），生成 `<run_root>/scoop_check.json`（必含 `own_bib` + 外部源 + 逐模块最近邻 + `simple_adaptation_barriers`）并过 `check_run_guards.py --mode scoop_check`。Round 2/3 若新增 M2 `coupling_design` 晚于 `checked_utc`，自动触发 `BLOCKED_SCOOP_STALE_M2` 强制补查。

### Stage 2：Pilot Phase-0 瓶颈先验门 → 三合一证伪闸门
1. **Stage 2A（`pilot/phase0/` 瓶颈先验门，禁止写方法代码）**：先在 `pilot/phase0/` 仅实现原开源基线 + 最致命极简基线（**不限脚本行数，保持简洁只验基线、禁止写新方法代码**），过 `code_lint` 与 `precheck` 后用 `remote_job.py submit --bind-files` 跑完输出 `pilot/phase0/metrics.json`（必含实测 `baseline`/`delta_summary` 等有效证据与 `bottleneck_exists`）。若 `bottleneck_exists=false` 或 run 无效，`advance_stage.py dispatch-worker pilot` 机械阻断方法派发，仅允许 `kill_check` + `record-negative`。
2. **Stage 2B（`pilot/` 方法实现与等预算快验）**：Phase-0 证实 `bottleneck_exists=true` 后，完善 `pilot/task_spec.md` → `precheck`（exit `0`）→ `advance_stage.py dispatch-worker pilot` → `postcheck`（止损走 `kill_check`）+ `check_run_guards --mode route pilot`。

### Stage 3：Round 1 多路线并行赛马与实测诊断
1. `agy-strategist --task-type branch_plan` 设计 3–4 条正交路线（按需 `spec_fairness`）；
2. 每条路线在独立目录走 `precheck` → `dispatch-worker` → `postcheck`/`kill_check`；
3. 全线失败或需归因走 `--intent diagnose` 拿 Opus `PIVOT`/`DISCARD` + 硬约束，再跑 `failure_replan` 并过 `--mode replan_constraints`；
4. 至少 1 条有效路线 `AUDIT_PASS` 且未止损时，先做**残余瓶颈实测诊断**，再走 `--intent promote` 调 `run-gatekeeper --gate r1_to_r2`。

### Stage 4：Round 2–3 双机制耦合收敛与强压测
1. `agy-strategist --task-type coupling_design --opus-verdict ... --consumed-test-ids trace_ledger.json` 严格按**两模块 5 条标准**基于实测残余瓶颈设计 M2；
2. 刷新 `scoop_check.json` 覆盖 M2；在全新未用过的 `heldout_test` 上跑齐 `Base / +M1 / +M2 / +M1+M2`、强基线、决定性阈值 INT4 抽测，**确认 M1 与 M2 各自在最终端到端主指标上贡献实打实的净收益**；端侧实测直接上 Jetson（预计 >2.5h 须提前报备），终局审计确认 `codex-auditor --phase postcheck --effort max`。

### Stage 5：终局定档与一页式汇报
1. `advance_stage.py run-gatekeeper --gate final_triage --stage round3 --checkpoint final/CHECKPOINT.md --intent promote`（仅输出 `PROCEED` 达标 `MobiCom`/`UbiComp` 或 `DISCARD`）；
2. 按绑定哈希的 `AUDIT_PASS (max)` 产物与 Opus 裁决生成 `final/EXECUTIVE_BRIEF.md` → **触发 ★ 介入点 ②**；
3. 用户拍板写论文后再按需做论文后期补强（如 UbiComp 真人实验）与 Method 叙事抛光。
