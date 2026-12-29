# 负样本与失败路线沉淀：`NEG_20261208_2026-12_R7_P2_04_C2C_EntropySpikePatch_phase0`

- **日期**：`2026-12-08`
- **关联 Idea / 路线**：`2026-12_R7_P2_04_C2C_EntropySpikePatch` / `phase0`
- **源头论文与轨道**：`Cache-to-Cache (ICLR 2026, arXiv:2510.03215)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, provenance_status=OK, route=GUARD_PASS): On N=80 GSM8K dev with official qwen3_0.6b+qwen3_4b_Fuser (bs=1 BF16, zero 4B decode), mid-decode entropy-spike C2C KV patching hit 50.00% (+3.75pp vs 0.6B_Alone 46.25%, failing +8pp Gate 1; +1.25pp vs UniformMidpoint 48.75%), was strictly Pareto-dominated by trivial entropy-triggered 4B token deferral (K16: 52.50% at 1.073x; Takeover_EOS: 73.75% [+23.75pp] at 1.198x with zero fuser cold-load), and collapsed under W4A16-G128 INT4 receiver quantization (40%->20%, C2C_T0 40%->10%).
