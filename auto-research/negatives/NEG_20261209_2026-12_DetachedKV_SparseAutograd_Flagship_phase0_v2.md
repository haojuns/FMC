# 负样本与失败路线沉淀：`NEG_20261209_2026-12_DetachedKV_SparseAutograd_Flagship_phase0_v2`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_DetachedKV_SparseAutograd_Flagship` / `phase0_v2`
- **源头论文与轨道**：`TTRL (NeurIPS 2025) + TokenTune (EMNLP 2024)` ｜ `Unknown`
- **失败阶段**：`pilot/phase0_v2`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `None`
- `kill_condition_triggered`: `None`
- `latency_source`: `None`
- `kv_bytes_read_frac`: `null`
- `delta_summary`: `{}`

## 2. 一句话死因与避坑教训
- Clean audited Stage A early-stop (kill_check r1 = AUDIT_PASS, 0 P0/0 P1, provenance_status = OK, pristine Countdown-4 dev_eval N=250 100% untouched). 29/35 Stage A predicates PASSED: L=8192 Method_Full 10.48 GiB (3x lower VRAM than TokenTune_Eager 30.85 GiB, FullStd/LossMask OOM, 3.63x faster than GradCkpt); B=2 L=2048 10.81x bwd / 3.45x mu=1 / 3.16x mu=2 vs GradCkpt, 10.91x dyn VRAM cut vs LossMask, M2 L=8192 scorer peak 50.93 MiB <= 64 MiB, CUTLASS Sm80 compact-H_kv SDPA verified; real Countdown-4 M2 physics beat random anchors on all bands/modules (early +0.0517 vs +0.0066 = 7.8x vs random; k_proj +0.1044; v_proj +0.1172). Failed 6/35 predicates due to 3 fixable systems bottlenecks: (1) uncheckpointed sparse MLP pushed B=2 VRAM to 8.32 GiB vs <8.0 GiB (B=1 was 7.22 GiB); (2) unoptimized 36-layer M2 scorer cost 91.8 ms (Method_M1M3 without scorer hit 2.66x ep0 / 1.66x mu=1 vs single-pass TokenTune_GQA, while Method_Full dropped to 1.81x / 1.40x / 1.15x vs 2.0x / 1.5x / 1.25x); (3) 3% anchor early-layer cosine lift was +0.0517 vs >=+0.10 (while k_proj/v_proj were +0.1044/+0.1172); (4) GradCkpt(ChunkedCE) vs FullStd(unchunked F.linear) BF16 reduction-order cosine 0.9978 vs >=0.999 (LossMask_GradCkpt vs LossMask was 0.999999).
