# NEG_20261222_ubiq_d2_toolsandbox_lora [REVOKED — HARNESS SERIALIZATION BUG]

> **REVOCATION NOTICE (2026-12-22 11:45 CST)**: Subsequent forensic trace audit of `day1_traces.jsonl` and `d2_runner.py` caught a critical harness bug at `d2_runner.py` lines 303 & 415: `json.dumps(arguments, ensure_ascii=False)` was interpolated directly into Python code executed by `ToolSandbox`'s `ExecutionEnvironment`, emitting JavaScript `true`/`false`/`null` instead of Python `True`/`False`/`None` (`repr(arguments)`). This produced **32/47 (68%)** spurious `NameError: name 'true'/'false'/'null' is not defined` crashes on Day 1, artificially collapsing all boolean/optional tool calls (`set_wifi_status`, `set_cellular_service_status`, `set_low_battery_mode_status`, etc.) to `0%` completion and leaving ONLY `6/6` `INSUFFICIENT_INFORMATION` completions in Day 1 (`E4` training set). Therefore `D2` is **REVOKED** (`revoked = true`) and must be re-executed cleanly with `repr(arguments)` before drawing any conclusion on `ToolSandbox` offline evolution.

- **Date**: 2026-12-22
- **Direction / Candidate ID**: `UBIQ_D2_TOOLSANDBOX_OFFLINE_LORA` (Overnight offline agent evolution from passively observable Day-1 failures via LoRA fine-tuning vs passive prompt memory on Apple `ToolSandbox`)
- **Model & Hardware**: `Qwen/Qwen3-4B` agent + frozen `Qwen/Qwen3-8B` user simulator (BF16, SDPA, seed 17) on `cityu` NVIDIA A800 80GB PCIe GPU 4 (`code_lint GUARD_PASS`, SHA-256 `provenance_status: OK`, `0` oracle leaks in `E1–E3`, `0` leftover GPU processes)
- **Dataset / Environment**: Official Apple `ToolSandbox` (`50` Day-1 interaction scenarios / `50` strictly base-family-disjoint Day-2 test scenarios, `0` family overlap, official `Scenario.play` & `Evaluation.evaluate`).
- **Artifact Dir**: `auto-research/ideas/ubiquitous_offline_mem_2026/exp_winner_phase0/d2_toolsandbox_offline_evolution/` (`D2_TOOLSANDBOX_EVOLUTION_REPORT.md`, `metrics.json`)

## Verdict: `KILL_DIRECTION` (`kill_condition_triggered = true`; Even Oracle LoRA Degrades Milestone Progress by `-4.86 pp`)

1. **Passive Observability of Failures Was High (`84.1%`)**:
   - Out of `44/50` Day-1 failures, only `7/44` were silent (`84.1%` exhibited explicit tool errors, exceptions, or user corrections).
2. **Yet All 3 Overnight 4B LoRA Arms (`E2`, `E3`, `E4`) Degraded Milestone Progress Below Frozen Zero-Shot (`E0`) AND Passive Prompt Memory (`E1`)**:
   - `E0_Frozen_ZeroShot`: milestone **`0.3982`**, completion `24.0%`, minefield `6.0%`.
   - `E1_Passive_Prompt_Memory` (zero weight training, Top-3 keyword retrieved lessons): milestone **`0.4097`** (`+1.15 pp` vs `E0`), completion `24.0%`, minefield `6.0%`.
   - `E2_FullLog_Nightly_LoRA`: milestone **`0.3519`** (`-4.63 pp` vs `E0`), completion `28.0%`, minefield `2.0%`.
   - `E3_PassiveSignal_Mined_LoRA`: milestone **`0.3061`** (**`-9.21 pp` vs `E0`**, **`-10.36 pp` vs `E1`**), completion `30.0%` (`+6.0 pp`, 95% CI `[-2.0, +16.0]`), minefield `0.0%`.
   - `E4_Oracle_Milestone_LoRA`: milestone **`0.3497`** (**`-4.86 pp` vs `E0`**, **`-6.00 pp` vs `E1`**), completion `30.0%`, minefield `0.0%`.
3. **Mechanistic Root Cause — Small-Model Self-Training Refusal Collapse**:
   - Training a 4B agent overnight on its own Day-1 trajectories (even filtered by Oracle milestone success!) collapsed the agent into conservative passivity: `INSUFFICIENT_INFORMATION` refusal completion jumped `80% -> 100%` (mechanically bumping overall completion `24% -> 30%` and cutting minefields `6% -> 0%`), while active tool-use categories (`STATE_DEPENDENCY`, `CANONICALIZATION`) remained at `0%` and lost substantial intermediate milestone progress (`-4.86 pp` to `-9.21 pp`).

## Lesson Learned (Do Not Revisit)
Do NOT build overnight offline agent evolution around small-model (`3B–4B`) self-trained parametric LoRA on phone tool logs — it induces conservative refusal/passivity collapse even with Oracle filters and loses `-6` to `-10 pp` milestone progress to simple zero-training passive prompt memory (`E1`).
