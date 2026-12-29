# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R7_P6_05_FrictionSandboxTwinGRPO_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R7_P6_05_FrictionSandboxTwinGRPO` / `phase0`
- **源头论文与轨道**：`ToolRL (NeurIPS 2025, arXiv:2504.13958)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS): On official ToolRL-Qwen2.5-3B + BFCL_v3_live_multiple (25 drifted tools, n=50 dev_eval), v2 breaking schema drift genuinely degraded accuracy by -16.0pp (70.0%->54.0%) and 3-Shot Correction RAG achieved 0.0% recovery (54.0%, +26.4% prompt KV), BUT a <0.22ms deterministic CPU FrozenV1+SchemaDiffTranslator shim recovered 100.0% of the gap (70.0%) with zero training, -32.7% prompt KV, and -441.6ms E2E latency. Additionally, daytime schema-rejection friction capture isolated only 42.1% (8/19) of actual v2 errors.
