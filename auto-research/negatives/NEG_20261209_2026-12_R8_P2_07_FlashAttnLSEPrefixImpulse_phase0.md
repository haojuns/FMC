# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R8_P2_07_FlashAttnLSEPrefixImpulse_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R8_P2_07_FlashAttnLSEPrefixImpulse` / `phase0`
- **源头论文与轨道**：`KVCOMM (NeurIPS 2025, arXiv:2510.12872)` ｜ `Unknown`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS) in 5m54s on Llama-3.1-8B + N=50 SQuAD v1.1 multi-section dev: All 3 gates failed decisively. Gate 1 physics test confirmed nonlinear MLP+RMSNorm compounding collapses single-layer FlashAttention-LSE prefix mass R^2 from 0.59/0.61 (Layer 1) down to 0.055/0.061 at Layer 2 and 0.012/0.014 in Deep layers (frozen eq R^2 negative across Early/Middle/Deep bands). Gate 0 also failed as bare RoPEOnly had zero QA degradation vs FullRecompute (81.75 vs 81.30 F1) while being 55.3ms faster than Method (128.7 vs 184.0ms net TTFT, speedup only 1.052x vs FullRecompute).
