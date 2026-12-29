# NEG_20261222_ubiq_suite3_4_egolife_atm_retention

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `UBIQ_SUITE3_4_RETENTION_JPEG_TEXTCAP` (Overnight text byte-cap retention `T3`, lexical recurrence collision `T2`, eager hourly 7B summarization `A6`, and age-decay JPEG retention reallocation `ScrapMem` on 7-day smart-glasses + 4-year phone archives)
- **Model & Hardware**: Frozen `Qwen/Qwen2.5-7B-Instruct` on GPU 5 (`598.05 s`) + Frozen `Qwen/Qwen2.5-VL-3B-Instruct` on GPU 6 (`2,036 s`) on `cityu` NVIDIA A800 80GB (`0` truncations; `0` leftover GPU processes)
- **Dataset / Environment**: `lmms-lab/EgoLife` (`A1_JAKE`, 7 days, `3,142` aligned minutes, `131` prior-day + `40` same-day QA + `40` raw video clips) + `Jingbiao/ATM-Bench` (`3,759` JPEGs, `533` MP4s, `6,742` emails; `80` ordinary + `28` hard photo QA).
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/exp_suite3_egocentric_omni/` (`egolife_7day/SUITE3_EGOLIFE_REPORT.md`, `atm_visual_retention/SUITE4_ATM_VISUAL_REPORT.md`)

## Verdict: `KILL_DIRECTION` (All 4 Compression/Retention Premises Falsified; Preserved Real Localization & Pixel-Grounding Signals)

1. **Suite 3 (`EgoLife` 7-Day Text) — `T3` Byte-Cap, `T2` Lexical Recurrence, and `A6` Hourly Summarization KILLED**:
   - **No mobile text storage wall**: 6 full days of aligned smart-glasses captions + ASR transcripts = only **`3.51 MB`** UTF-8 total!
   - **T3 KILLED**: `A4_Latest_Only_25pct` (`44.3%`, `58/131`) BEAT `A8_Unbounded_Raw_Hybrid` (`37.4%`, `49/131`; `A8 - A4 = -6.87 pp`, `[-16.8, 3.1]`), proving retrieval degradation—not byte starvation—is the bottleneck (`A9_Gold_Time_Oracle` jumped to **`60.3%`**, `+22.90 pp` `[12.2, 32.8]` over `A8`!).
   - **T2 KILLED**: Max pre-query cross-day bigram Jaccard was **`0.2165`** (`0` pairs `>= 0.50`).
   - **Eager Hourly 7B Summarization (`A6`) CATASTROPHICALLY FAILED**: Cost `248 s` GPU overnight and collapsed to blind guessing **`28.2%` (`== A0_No_Memory 28.2%`)**, with **`131/131` targets erased**, `Hit@10 = 1.5%`, and **`90.1%` wrong-day Top-1**!
2. **Suite 4 (`ATM-Bench` 4-Year Phone Archive) — `ScrapMem` JPEG Age-Decay Reallocation KILLED**:
   - At strictly matched JPEG archive bytes (`22.98%` of original, `293.4–295.9 MB`, `±0.8%`), all 5 policies (`R0 Original`, `R1 Age-Decay`, `R2 Uniform`, `R3 Reversed`, `R4 Shuffled`) **TIED** across all splits (`Ord retrieved`: `15, 16, 16, 15, 17 / 80`; `Ord gold`: `26, 24, 26, 24, 26 / 80`; `Hard gold`: `4, 5, 4, 5, 3 / 28`).
   - Hindsight ILP oracle over the shared archive saved only **`11.66%`** total archive bytes (**`1.18%`** holding unqueried JPEGs fixed) because videos dominate (`2.01 GB` vs `293 MB` JPEGs).
3. **Preserved Real Positive Signals**:
   - `ATM-Bench` Hard Gold raw pixels (`M4`) beat Caption+OCR (`M2`) by **`+15.52 pp` Token-F1** (`40.2% vs 24.6%`, `[+4.62, +28.40]`, 8W/2L), while Hard Retrieved collapsed to `0/28` EM / `7.0%` F1 (`21.5%` recall).
   - `EgoLife` 40 clips (top-14% timestamp overlay masked): Real frames `19/40` (`47.5%`) vs Text `13/40` (`32.5%`, `+15 pp`), though Swapped frames hit `17/40` (`42.5%`) — proving every future VLM check MUST include a swapped-clip negative control!

## Lesson Learned (Do Not Revisit)
Do NOT pitch text byte-cap compression, eager hourly LLM summarization, or photo JPEG age-decay tiering for mobile/wearable lifelog memory. Text is tiny (`3.5 MB/week`), eager summarization destroys episodic anchors, and video—not JPEG downscaling—dominates storage and compute.
