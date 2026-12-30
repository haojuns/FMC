# Experiment Task Specification (`{{IDEA_ID}}` / `{{STAGE_ROUTE}}`)

> 本任务单严格通过：`advance_stage.py` → `codex-auditor --phase precheck`（必须 exit `0` 且绑定 `spec_sha256`）→ `codex-worker --require-precheck-pass`（长任务走 `remote_job.py --bind-files`）→ `codex-auditor --phase postcheck`（止损路线走 `--phase kill_check`）。
> **信息隔离声明**：本路线在独立目录与临时快照中运行与审计，严禁参考同轮其他并列路线的方案偏好。

---

## 1. 基本元信息
- **Idea ID**：`{{IDEA_ID}}`
- **阶段与路线**：`{{STAGE_ROUTE}}`
- **Target Track**：`{{TRACK}}` *(`UbiComp` | `MobiCom`；必须与 `STATE.md` 和 `metrics.json` 严格一致)*
- **`codebook_v3` 主引擎**：`{{CODEBOOK_V3_ENGINE}}`
- **验证通道（`verifiability`）**：`{{VERIFIABILITY}}`
- **目标设备与 GPU**：`{{SERVER_AND_GPU}}` *(主力 GPU 服务器自主后台运行；端侧直接以 NVIDIA Jetson 等效手机测试，Jetson 预计 >2.5h 须提前报备并传 `--user-approved`)*
- **参考约束画像**：`{{MOBILE_PROXY_PROFILE}}` *(引用 `config/mobile_proxy_profiles.yaml`)*
- **随机种子锁定**：`[42, 43, 44]` *(快验至少固定 `seed=42`)*

## 2. 核心主张与去黑话定位
- **去黑话核心做法**：{{PLAIN_LANGUAGE_CORE}}
- **廉价区分对照（Q2）**：{{DISTINGUISHING_CONTROL}}
- **首个可证伪观测**：{{FIRST_FALSIFIABLE_OBSERVATION}}
- **Related Work 锚点与打破的假设**（须与 `<run_root>/scoop_check.json` 一致：标为 `DELETE` 的组件严禁再次出现，标为 `NARROW` 的边界即为本实验评测设定）：

## 3. Pilot Phase-0 瓶颈先验门与阶段量化成功标准
0. **Pilot Phase-0 瓶颈先验门（`pilot/phase0/`，过门前严禁写方法代码）**：
   - Stage 2 拆为两步：先在 `pilot/phase0/` 仅实现原基线 + 极简基线（**不限行数，但严禁包含任何新方法实现**），拿出实测 `baseline`/`delta_summary` 证据核验 `bottleneck_exists: true`；
   - `advance_stage.py dispatch-worker pilot` 会机械检查 `pilot/phase0/metrics.json` 是否有效且 `bottleneck_exists == true`；若实测 `bottleneck_exists == false`，严禁派发方法实现，仅允许走 `kill_check` + `record-negative`。
1. **Baseline 卫生清理与未截断瓶颈核验（Pilot 必测）**：
   - 先排查并修复原开源基线的明显实现缺陷（例如未逐层释放中间张量、冗余拷贝）；
   - 在**不截断（untruncated）**的真实负载长度或真实用户 Trace 上实测，确认 `bottleneck_exists: true`；若不成立立刻止损。
2. **相对 ±10% 等预算对比最致命极简基线与近邻简单适配基线（自动继承自 Stage 1C）**：
   - **`Deadliest_Trivial_Baseline`**：{{DEADLIEST_TRIVIAL_BASELINE}}
   - **`Simple_Adaptation_Baseline`**（最近邻相关工作的最简单直接适配）：{{SIMPLE_ADAPTATION_BASELINE}}
   - 主方法与所有 Baseline 在同一 `iso_budget_axis` 下的**相对偏差** `|method - baseline| / baseline` 必须 **≤ 10%**，严禁跨预算报告精度/质量提升。
3. **双轨定量成功门槛（Success Criterion）**：
   - **`MobiCom` 轨**：实测服务器/Jetson 指标（`latency_source ∈ {measured_gpu, measured_jetson, measured_real_device}`，禁用 `analytic_proxy`）+ 可执行任务级指标（`task_level_metric_included: true`）；决定性精度敏感阈值至少抽测一次 INT4；
   - **`UbiComp` 轨**：面向人的核心主指标（日常负担/确认轮次/交互尾延迟/数据采集效率，`latency_source` 允许 `offline_trace_measured` / `measured_gpu` / `measured_jetson`）+ 可执行任务或真实 Trace 质量护栏（`task_level_metric_included: true`）；**无需伪造 `kv_bytes_read_frac`**。
4. **止损/证伪条件（Kill Condition）**：*(只有拿出经过审计的实测数字或物理上限才允许判失败；触发止损后进入 `kill_check` 有界审计并写入 `negatives/INDEX.md`；工程报错/不完整运行标为 `decision_valid=false` 修复重跑，严禁写入负样本库)*

## 4. 数据集、一次性测试切分与锁死 Baseline 清单
- **开源代码底座与 Commit**：
- **Dev vs. Held-Out Test 切分（严格一次性使用）**：
  - `dev` 集轨迹 ID（允许标定阈值与调参）：
  - `heldout_test` 集轨迹 ID（**严禁跨轮或改 spec 后复用，登记在 `<run_root>/trace_ledger.json`**）：
- **锁死 Baseline 列表（严禁削弱任何一项）**：
  1. `Origin_Baseline`：原 CCF-A 开源方法（完成卫生清理、对齐量化与上下文长度）
  2. `Deadliest_Trivial_Baseline`：{{DEADLIEST_TRIVIAL_BASELINE}}
  3. `Simple_Adaptation_Baseline`：{{SIMPLE_ADAPTATION_BASELINE}}（若最近邻工作做简单适配就能解决目标问题，必须直接止损）
  4. *(Round 2/3 必加)* 消融项：`+M1`、`+M2`、`+M1+M2`（验证两模块各自对端到端主指标有净收益）

## 5. 全额开销与实测口径（严禁纸上带宽公式冒充实测）
- **必须计入总延迟/总负担的额外开销**：辅助预测/索引/解析/序列化/调度/冷启动（`overhead_included: true`）；
- **实测优先**：`MobiCom` 主表延迟/显存必须为 `measured_gpu` 或 `measured_jetson`；`UbiComp` 主表可为 `offline_trace_measured`、`measured_gpu` 或 `measured_jetson`。

## 6. 交付物契约（必须落盘在当前 `workdir` 内）
1. 可复现代码与一键复现命令：`repro_cmd.sh`；
2. 原始运行日志：`run.log`；
3. 机器可读指标文件：`metrics.json`（受 `guardrails/check_run_guards.py` 机械强制核验；`UbiComp` 轨可省略 `kv_bytes_read_frac` 并使用 `budget` 或人本主指标）：
   ```json
   {
     "idea_id": "{{IDEA_ID}}",
     "route_id": "{{STAGE_ROUTE}}",
     "track": "{{TRACK}}",
     "mobile_proxy_profile": "{{MOBILE_PROXY_PROFILE}}",
     "measurement_mode": "mobile_proxy_emulated",
     "latency_source": "measured_gpu",
     "bottleneck_exists": true,
     "task_level_metric_included": true,
     "iso_budget_axis": "kv_bytes_read_frac",
     "kv_bytes_read_frac": {"baseline": 0.25, "method": 0.25},
     "split": "heldout_test",
     "evaluated_trace_ids": ["id_0"],
     "seeds": [42],
     "overhead_included": true,
     "baseline": {},
     "method": {},
     "overhead_breakdown": {},
     "delta_summary": {},
     "kill_condition_triggered": false,
     "decision_valid": true,
     "code_sha256": {"run_exp.py": "<sha256_of_executed_script>"},
     "runtime_env": {
       "torch": "<torch.__version__>",
       "transformers": "<transformers.__version__>",
       "cuda": "<torch.version.cuda>",
       "gpu": "<torch.cuda.get_device_name(0)>"
     }
   }
   ```
4. **代码溯源与工程踩坑静态门禁**：
   - 执行前必须通过 `python3 -B auto-research/guardrails/check_run_guards.py --mode code_lint <script_or_dir>`；
   - 远端提交 `remote_job.py submit` 默认强制附带 `--bind-files <executed_scripts>`，执行前自动在远端校验 SHA-256，拉回时自动落盘并写入 `code_sha256`。

## 7. 禁用清单（触犯即 P0 阻断）
- 严禁修改当前 `workdir` 之外的任何文件；
- 严禁编造、Mock 或在非等预算（相对偏差 >10%）下汇报精度/质量提升；
- 严禁复用 `<run_root>/trace_ledger.json` 中已消耗的 `heldout_test` 轨迹（除非显式配对同一 `eval_batch_id`）；
- 长于 2 分钟的远端 GPU/Jetson 脚本必须通过 `auto-research/scripts/remote_job.py`（`submit --bind-files` / `poll` / `fetch`）执行。
