# Experiment Task Specification (`{{IDEA_ID}}` / `{{STAGE_ROUTE}}`)

> 本任务单严格通过：`advance_stage.py` → `codex-auditor --phase precheck`（必须 exit `0` 且绑定 `spec_sha256`）→ `codex-worker --require-precheck-pass`（长任务走 `remote_job.py`）→ `codex-auditor --phase postcheck`（止损路线走 `--phase kill_check`）。
> **信息隔离声明**：本路线在独立目录与临时快照中运行与审计，严禁参考同轮其他并列路线的方案偏好。

---

## 1. 基本元信息
- **Idea ID**：`{{IDEA_ID}}`
- **阶段与路线**：`{{STAGE_ROUTE}}`
- **目标轨道**：`{{TRACK}}` *(`UbiComp` | `MobiCom`)*
- **`codebook_v3` 主引擎**：`{{CODEBOOK_V3_ENGINE}}`
- **服务器可验证性**：`{{VERIFIABILITY}}`
- **目标服务器与 GPU**：`{{SERVER_AND_GPU}}` *(所有验证均在 GPU 服务器执行，不依赖真机)*
- **参考约束画像**：`{{MOBILE_PROXY_PROFILE}}` *(引用 `config/mobile_proxy_profiles.yaml`)*
- **随机种子锁定**：`[42, 43, 44]` *(快验至少固定 `seed=42`)*

## 2. 核心主张与去黑话定位
- **去黑话核心做法**：{{PLAIN_LANGUAGE_CORE}}
- **廉价区分对照（Q2）**：{{DISTINGUISHING_CONTROL}}
- **首个可证伪观测**：{{FIRST_FALSIFIABLE_OBSERVATION}}
- **Related Work 锚点与打破的假设**（须与 `<run_root>/scoop_check.json` 一致：标为 `DELETE` 的组件严禁再次出现，标为 `NARROW` 的边界即为本实验评测设定）：

## 3. Pilot 三合一证伪闸门 / 阶段量化成功标准（Anti-Early-Stop Goal）
0. **Pilot Phase-0 瓶颈先验门（`pilot/phase0/`，过门前禁止写方法代码）**：
   - Stage 2 必须拆为两步：先在 `pilot/phase0/` 写 **≤ 300 行纯基线 + 极简基线脚本**（严禁包含任何新方法实现），先核验 `bottleneck_exists: true`；
   - `advance_stage.py dispatch-worker pilot` 会机械检查 `pilot/phase0/metrics.json` 是否存在且 `bottleneck_exists == true`；若实测 `bottleneck_exists == false`，严禁派发方法实现，仅允许走 `kill_check` + `record-negative`。
1. **Baseline 卫生清理与未截断瓶颈核验（Pilot 必测）**：
   - 先排查并修复原开源基线的明显实现缺陷（例如未逐层释放中间张量、冗余拷贝）；
   - 在**不截断（untruncated）**的真实负载长度上实测，确认 `bottleneck_exists: true`（确实突破目标画像约束或产生显著可测实测瓶颈）；若不成立立刻止损。
2. **同预算对比最致命极简基线与近邻简单适配基线（自动继承自 Stage 1C）**：
   - **`Deadliest_Trivial_Baseline`**：{{DEADLIEST_TRIVIAL_BASELINE}}
   - **`Simple_Adaptation_Baseline`**（最近邻相关工作的最简单直接适配）：{{SIMPLE_ADAPTATION_BASELINE}}
   - 必须保证主方法与所有 Baseline 在同一 `iso_budget_axis`（如 KV 读取字节占比 / token 预算 / 触发率）下**误差 ≤ ±10%**，严禁跨预算报告精度差。
3. **定量成功门槛（Success Criterion）**：
   - 实测服务器指标（`latency_source: "measured_gpu"`：CUDA 同步实测延迟、峰值显存/KV 字节、token/轮次开销）改善幅度：
   - **可执行任务级指标护栏（`task_level_metric_included: true`）**：严禁仅用 teacher-forced token 吻合度冒充任务成功率；
   - 若核心信号依赖精度敏感阈值（如熵/激活分布），在决定性指标上至少抽测一次 INT4 量化。
4. **止损/证伪条件（Kill Condition）**：*(只有拿出经过审计的实测数字或物理上限才允许判失败；触发止损后进入 `kill_check` 有界审计并自动写入 `negatives/INDEX.md`)*

## 4. 数据集、一次性测试切分与锁死 Baseline 清单
- **开源代码底座与 Commit**：
- **Dev vs. Held-Out Test 切分（严格一次性使用）**：
  - `dev` 集轨迹 ID（允许标定阈值与调参）：
  - `heldout_test` 集轨迹 ID（**严禁跨轮复用，登记在 `trace_ledger.json`**）：
- **锁死 Baseline 列表（严禁削弱任何一项）**：
  1. `Origin_Baseline`：原 CCF-A 开源方法（完成卫生清理、对齐量化与上下文长度）
  2. `Deadliest_Trivial_Baseline`：{{DEADLIEST_TRIVIAL_BASELINE}}
  3. `Simple_Adaptation_Baseline`：{{SIMPLE_ADAPTATION_BASELINE}}（若最近邻工作做简单适配就能解决目标问题，必须直接止损）
  4. *(Round 2/3 必加)* 消融项：`+M1`、`+M2`、`+M1+M2`

## 5. 全额开销与实测口径（严禁纸上带宽公式冒充实测）
- **必须计入总延迟的额外开销**：辅助预测/索引/解析/序列化/调度/冷启动（`overhead_included: true`）；
- **实测优先**：主表所有延迟/显存/字节指标必须标为 `"latency_source": "measured_gpu"`（CUDA 同步计时 + 实际显存/字节统计）；任何移动硬件折算仅能放在次级 `proxy_projection` 中，且**严禁用顺序带宽（如 2.8 GB/s）除随机缺页字节**。

## 6. 交付物契约（必须落盘在当前 `workdir` 内）
1. 可复现代码与一键复现命令：`repro_cmd.sh`；
2. 原始运行日志：`run.log`；
3. 机器可读指标文件：`metrics.json`（以下全部顶层字段均受 `guardrails/check_run_guards.py` 机械强制核验）：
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
   - 执行前必须通过 `python3 auto-research/guardrails/check_run_guards.py --mode code_lint <script_or_dir>`（检查 `prompts/ENGINEERING_PITFALLS.md` 中的 tripwire）；
   - 长任务提交 `remote_job.py submit` 时必须附带 `--bind-files <executed_scripts>`，拉回时自动比对远端 `.code_sha` 并写入 `code_sha256`。

## 7. 禁用清单（触犯即 P0 阻断）
- 严禁修改当前 `workdir` 之外的任何文件；
- 严禁编造、Mock 或在非等预算（>±10%）下汇报精度提升；
- 严禁复用 `trace_ledger.json` 中已消耗的 `heldout_test` 轨迹；
- 长于 2 分钟的远端 GPU 脚本必须通过 `auto-research/scripts/remote_job.py`（`submit --bind-files` / `poll` / `fetch`）执行。
