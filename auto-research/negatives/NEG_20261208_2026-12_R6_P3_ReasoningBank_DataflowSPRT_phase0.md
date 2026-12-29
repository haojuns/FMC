# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R6_P3_ReasoningBank_DataflowSPRT_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R6_P3_ReasoningBank_DataflowSPRT` / `phase0`
- **源头论文与轨道**：`ReasoningBank (ICLR 2026, arXiv:2509.25140)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified postcheck r2 (AUDIT_PASS, p0=0, provenance_status=OK, route=GUARD_PASS): On all 57 official AppWorld v0.2.0 dev tasks with Qwen3-4B BF16 (100% valid code turns, 0 truncations), every hypothesis gate failed decisively: (1) pure HTTP-200 silent failures were only 1/56=1.79% (<<20%), with 37/56 caught by NonZeroErrorCache (10/11 among completed failures) and 55/56=98.21% caught by NonZeroError_Or_MaxTurns; (2) 4B autoeval FPR was 8.93% verbatim / 10.71% adapted (<15%) and zero-GPU Dataflow-Liveness added +0.0pp recall over NonZeroErrorCache (0/1 pure silent); (3) P3-08 Arm_Dist0_Targeted (20.0%) lost -11.43pp to trivial Turn0TailRepeat (31.43%) on matched 35/35 probes.
