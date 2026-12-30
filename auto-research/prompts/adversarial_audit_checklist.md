# FMC v2.0 对抗审计清单（Codex Auditor / GPT-6.3 Astra 专用参考基准）

本清单用于规范 `codex-auditor`（`precheck`、`postcheck` 与 `kill_check`）及主控撰写 `--criteria` 时的攻击重点，同时彻底杜绝无休止吹毛求疵死循环。

---

## 一、两级严重度与硬限轮护栏（已由 `codex-auditor` 机械锁死）

- **P0 阻断项（`AUDIT_REJECT`，exit `2`）**：**仅限**会推翻实验结论、构成学术不端/不公平对比、或导致结果不可复现的硬伤，且**每一条 P0 必须给出精确的文件路径、行号或日志数字证据**。严禁输出无 P0 证据的空 `AUDIT_REJECT`。
- **P1 建议项（不阻断，`AUDIT_PASS` 下记录）**：代码风格、边角异常处理、可进一步完善的画图/补充指标。
- **硬限轮防死循环**：
  - `precheck` 最多 **2 轮**、`postcheck` 最多 **2 轮**、`kill_check` 最多 **1 轮**；
  - 达到上限仍未 `AUDIT_PASS` 时，`codex-auditor` 写入 `tiebreak_required=true` 并返回 exit `3`；此后若未经 Opus `tiebreak` 仲裁授权（`--after-tiebreak`），再次调用将在调用模型前即机械拒跑返 exit `3`。
- **推理深度默认全开 `max`**：全阶段默认 `--effort max`（`gpt-6.3-astra`），真实执行档位由宿主机写入 `audit_index.json`（不轻信模型自报字段）。

---

## 二、Precheck（开工前预审）7 大必查项

1. **双轨指标匹配（严禁跨轨错配）**：
   - `UbiComp` 轨是否锁死了面向人的体验/负担/数据采集主指标（探索期允许离线真实 Trace / GPU 服务器 / Jetson 验证，**禁止**强行要求无关的 `kv_bytes_read_frac`）；
   - `MobiCom` 轨是否锁死了明确的系统级约束主指标与等预算轴。
2. **Baseline 公平性**：是否包含原方法（卫生清理后）、最致命极简启发式（`deadliest_trivial_baseline`）以及近邻简单适配对照（`simple_adaptation_baseline`）？
3. **开销口径完整**：是否明确要求测量辅助模块推理耗时、预处理/索引时间、常驻内存与冷启动开销？
4. **移动/端侧代理画像明确**：是否写明 `config/mobile_proxy_profiles.yaml` 中的具体画像（或 Jetson 等效手机实测配置）及全部参数？
5. **无循环评估风险**：优化目标公式用到的仿真参数，是否和评测时算最终结果的模型完全同源导致同义反复？
6. **隔离与复现要求**：是否规定固定随机种子、一次性 `heldout_test` 切分、以及代码 SHA-256 绑定与 `metrics.json` / `run.log` 产出？
7. **止损/杀线清晰**：是否写明了明确的 Kill Condition，防止无意义空耗 GPU/Jetson？

---

## 三、Postcheck（完工后硬审计）9 大必查项

1. **数字与日志字节级一致**：`metrics.json` 中每一项主指标必须能在原始 `run.log` 和实际执行代码中溯源，且 `status` / `decision_valid` 未标记为无效/残缺运行，严禁手填或 Mock 造数。
2. **代码溯源与防工程地雷**：核查是否通过 `code_lint`（无 `_whitelist/ENGINEERING_PITFALLS.md` 中的 `to_empty()` 漏 `rotary_emb`、`tracemalloc` 污染计时、隐式截断），且 `code_sha256` 与远端实跑脚本一致。
3. **Baseline 未被暗中削弱 & 相对 ±10% 等预算**：核查 Baseline 的超参、量化格式、缓存/前缀复用开关、上下文上限是否与新方法对齐；预算相对偏差 `|method - baseline| / baseline > 10%` 严禁汇报精度提升。
4. **全额开销核算**：核查总延迟与峰值内存是否真正加回了辅助预测器/调度器/检索/序列化耗时及运行时 RSS。
5. **跨表/消融一致与两模块独立净贡献**：核查 `Base / +M1 / +M2 / +M1+M2` 定义一致，且 Round 2/3 收尾时 M1 与 M2 各自对端到端主指标均有真实净收益（不靠辅助指标找补）。
6. **防数据泄露与测试集复用**：核查阈值/轻量模型仅在 `dev` 上拟合，`heldout_test` 未跨轮或改 spec 后复用。
7. **精度/成功率护栏**：核查加速/省内存是否以不可接受的任务成功率塌陷或 UbiComp 尾延迟暴涨为代价。
8. **真机/环境诚实性**：结果如实标注 `mobile_proxy_emulated` / `jetson_edge` / `offline_trace`，无虚假宣称物理手机或真人实测。
9. **沙箱边界干净**：Worker 未越界修改指定 `workdir` 之外的文件。
