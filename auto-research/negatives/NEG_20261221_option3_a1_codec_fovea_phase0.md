# NEG_20261221_option3_a1_codec_fovea_phase0

- **Date**: 2026-12-21
- **Direction / Candidate ID**: `OPT3_A1_CODEC_SALIENT_FOVEA` (Option-3 #1 Pick from Opus 5.5 `stage1c_screen`: H.264 MV Homography ViT Feature Transport + Query-Salience Refresh for Always-On Wearable Streaming VLM Agents)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-VL-3B-Instruct` (HF rev `66285546d2b821cf421d4f5eb2576359d3770cd3`, BF16, batch 1, SDPA) on `cityu` NVIDIA A800 80GB PCIe
- **Dataset**: `/home/chefang9/datasets/egodex-basic-pick-place-test/` supplemented with matching `file-001` shards from `griffinlabs/EgoDex-LeRobot-v3.0` (`41d60b449629b2181ff5b735d31c2a2cf8b3cad8`), 40 pose-stratified Apple Vision Pro egocentric clips (`moving_top25` 12.1–22.0 deg/s + `moderate_low15` 0.75–11.9 deg/s), re-encoded to live IPPP H.264 (`libx264`, `bf=0`, `g=30`) with PyAV `export_mvs` (`0` failed homographies), 64 streaming sessions (5,760 frames, 288 queries), 120 streaming QA/event probes per arm.
- **Verification**: `8/8` Python scripts `code_lint GUARD_PASS`, `14/14` SHA-256 verified, `truncated_count == 0`, Gate C exactness `BF16 max diff == 0.0` at `p=1.0`, zero leftover GPU processes.
- **Artifact Dir**: `auto-research/ideas/option3_new_frontier_2026/phase0_opt3_a1/` (`PHASE0_A1_REPORT.md`, `metrics.json`, `per_clip_results.jsonl`, `split_manifest.json`)

## Verdict: `KILL_DIRECTION` (3 of 4 Conjunctive Opus 5.5 Gates Failed)

1. **Gate A (Streaming Amdahl `f >= 70%`) — FAIL**:
   - Primary (`448×784`, 4 fps, 10 s query cadence, sliding-KV `K_win=8`): `f_dense = 50.21%` (GPU) / `47.27%` (wall), `f_4xpool = 53.89%` (GPU) / `50.53%` (wall).
   - At 5 s queries: `f_dense = 43.83%`, `f_4xpool = 46.50%`. At 2 fps: `f_dense = 34.75%–43.76%`. Even at `672×1120` 4 fps 10 s 4× pooled, `f = 68.96%` (`< 70%`).
   - **Root Cause**: On genuine sliding-KV online streaming (unlike single-pass `NEG_R4_P2`), incremental LLM prefill + periodic decode still consumes 46%–65% of GPU time.
2. **Gate B (Ego-Compensated ViT Window Reuse `>= 50%` vs Static `< 45%`) — FAIL**:
   - On `moving_top25` (305 4-fps P-frame pairs, `ε = 0.15` cosine): `Static_Reuse = 2.12%` (181/8,540), `MV_Homography_FeatureTransport = 1.93%` (165/8,540 — **worse** than static!). `35.88%` of windows touch out-of-bounds warped borders, and 2D bilinear feature-grid warping across `16×28` coarse deep ViT tokens (coupled via 4 full-attention layers + 2D-RoPE + 3D near-field parallax) degrades feature fidelity. Pre-ViT warped RGB MSE correlates weakly with true ViT feature error (Spearman `ρ = 0.277`, AUROC `0.668`).
3. **Gate C (Intra-ViT Amdahl `>= 2.5×` at `p = 0.30`) — PASS vs Stock, BUT Sub-2× vs Matched Batched Dense**:
   - Against stock `Qwen2.5-VL` (`59.47 ms` @ `448×784`): `C1 = 21.84 ms` (`2.72×`), `C2 = 22.18 ms` (`2.68×`).
   - **Critical Systems Lesson**: Exact batched SDPA over all 28 windows (`p = 1.0`, `BF16 diff = 0.0`) already cuts latency to `32.03 ms` (`1.84×` free speedup!). Relative to matched batched dense, `p = 0.30` yields only `1.47×` (`C1`) / `1.44×` (`C2`), hitting a `~21 ms` 32-layer batch-1 kernel launch floor. Only at `672×1120` does `C2` reach `2.64×` vs matched batched dense (`69.07 -> 26.21 ms`).
4. **Gate D (Equal-Budget Simple Baselines & M3 Simple Adaptation) — FAIL**:
   - `Full_4fps`: `94/120 (78.33%)` overall, `58/75 (77.33%)` on `moving_top25`.
   - `Static_VLMCache_Reuse` (`3.01×` ViT budget saving): `93/120 (77.50%)` overall, `57/75 (76.00%)` moving (`-0.83 pp`).
   - `MV_Displaced_WindowCopy_NoRoPE` (Opus M3 discrete copy, `3.01×` saving): `93/120 (77.50%)` overall, `57/75 (76.00%)` moving (`-0.83 pp`).
   - `HalfRes_EveryFrame` (`4.00×` saving): `57/75 (76.00%)` moving (`-1.33 pp`), `86/120 (71.67%)` overall.
   - `Global_SSIM_MSE_Skip` (`3.19×` saving): `89/120 (74.17%)` overall.
   - `MV_Compensated_FeatureReuse` (`2.45×` saving): **`87/120 (72.50%)` overall, `51/75 (68.00%)` moving** (`-9.33 pp` vs `Full_4fps`, `-8.00 pp` worse than static reuse!). Adding M2 query-salience weighting (`MV_Compensated_Plus_Salience`) gave only `+0.83 pp` (`88/120`).

## Lesson Learned (Do Not Revisit)
1. **Do NOT build a mobile systems paper on warping post-ViT deep features with 2D codec homographies**: 3D parallax + coarse post-merger grids + global full-attention layers destroy warped deep features, while border refreshes cap savings at ~2.45× and plain static/integer-copy reuse or half-res streaming beat it by 5–8 pp.
2. **Always measure `f` on real sliding-KV streaming, NOT single-pass multi-frame forward**: on `Qwen2.5-VL-3B`, ViT is only ~35%–54% of real sliding-KV GPU latency (`448×784`), so even an infinite-speedup ViT cannot achieve 3× end-to-end streaming speedup!
