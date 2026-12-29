# NEG_20261221_route_b_rb_g3_phase0

- **Date**: 2026-12-21
- **Direction / Candidate ID**: `RB_G3_CAMERA_VIEW_RETIREMENT` (Route B #2 Backup Pick from Opus 5.5 `stage1c_screen`, anchored on ICLR 2026 `monurcan/efficient_test_time_scaling` [TTAug+TTAdapt], `core_model_adaptation`: Amortizing multi-view VLM TTAug with sentinel-gated rank-4 LoRA on recurring camera defects)
- **Model & Hardware**: Frozen/online-LoRA `Qwen/Qwen2.5-VL-3B-Instruct` (HF rev `66285546d2b821cf421d4f5eb2576359d3770cd3`, BF16, SDPA, seed 17) on `cityu` NVIDIA A800 80GB PCIe GPU 0 (`558 s` total GPU wall time)
- **Dataset**: Official VizWiz-VQA 2018 validation (`Multimodal-Fatima/VizWiz_validation`, rev `54b3cc446d5138b72ca1b3539bc64fd1848cff70`), 4 warmup + 16 calibration + 64 test requests (39/64 answerable, 8 blocks of 8 cycling twice through `unchanged`, `darkened ×0.45`, `blue_cast (0.65,0.85,1.0)`, `jpeg_q18`).
- **Verification**: `5/5` Python scripts `code_lint GUARD_PASS`, `100%` SHA-256 matched `metrics.json`, `0` input truncations across 3,875 rows, `1,152` scored + `64` pre-update predictions verified, zero leftover GPU processes.
- **Artifact Dir**: `auto-research/ideas/route_b_mobicom_2026_core/phase0_rb_g3/` (`PHASE0_RBG3_REPORT.md`, `metrics.json`, `per_sample_results.jsonl`)

## Verdict: `KILL_DIRECTION` (4 of 5 Conjunctive Gates Failed)

1. **Gate 1 (Answerable count `>= 24`) — PASS**: `39/64`.
2. **Gate 2 (Best eligible `>= 0.40` AND `>= +0.04` over best single view) — FAIL (`+0.00000`)**:
   - Sole `B★` arm was single-view **`orig_672`** (`0.78125` overall LOO / `0.71795` answerable LOO, `15.21 s`).
   - Single-view `view1_autocontrast` (`0.76719`, `13.05 s`) and `brightness_gamma` (`0.76250`, `13.32 s`) BOTH outperformed 8-view TTAug (`0.75156`, `44.23 s`).
3. **Gate 3 (Frozen 8-view teacher beats original by `>= +0.02`) — FAIL (`-0.00469`)**:
   - `fused_8views` (`0.75156`, `0.64359` answerable, `44.23 s`) lost to single-view `view0_orig` (`0.75625`, `0.65128` answerable, `13.16 s`) and trailed `orig_672` by `-0.02969` overall / `-0.07436` answerable.
4. **Gate 4 (Exposed multi-view `f >= 0.70` on `B★`) — FAIL (`f = -0.00979` / `0.00000` removable)**:
   - Because `B★ = orig_672` uses zero auxiliary views, removable auxiliary-view work is identically `0.0`.
5. **Gate 5 (Pre-update cross-image transfer `>= +0.02` on 56 later images, `>= 4/8` blocks) — FAIL (`+0.00000`, `0/8` blocks)**:
   - Across all 56 later images (`positions 2..8`), `lora_every_step` (`65.39 s`, 64/64 nonzero gradients) changed the pre-update token sequence on only `1/56` images and changed the LOO VQA score on **`0/56`** (`+0.00000` overall and answerable lift across all 8/8 blocks).

## Lesson Learned (Do Not Revisit)
On modern small VLMs (`Qwen2.5-VL-3B`), simply spending modest resolution budget on a single crisp pass (`orig_672`, `15.2 s`) or 1-view autocontrast/gamma (`13.1 s`) decisively dominates 8-view pixel-augmentation `TTAug` (`44.2 s`, `-3.0 pp` overall / `-7.4 pp` answerable), and consensus-pseudolabel rank-4 LoRA produces zero cross-image transfer (`0/56` score changes).
