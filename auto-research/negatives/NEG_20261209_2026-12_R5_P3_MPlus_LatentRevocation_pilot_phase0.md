# 负样本与失败路线沉淀：`NEG_20261209_2026-12_R5_P3_MPlus_LatentRevocation_pilot_phase0`

- **日期**：`2026-12-09`
- **关联 Idea / 路线**：`2026-12_R5_P3_MPlus_LatentRevocation` / `pilot/phase0`
- **源头论文与轨道**：`M+: Extending MemoryLLM with Scalable Long-Term Memory (ICML 2025, arXiv:2502.00592, YuWangX/mplus-8b)` ｜ `MobiCom`
- **失败阶段**：`Stage 2 Pilot Phase-0`
- **revoked**：`false`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `False`
- `kill_condition_triggered`: `True`
- `latency_source`: `measured_gpu`
- `kv_bytes_read_frac`: `{"baseline": 1.0, "method": 1.0}`
- `delta_summary`: `{"ge280_leak_reduction_pp": 0.0, "short_leak_reduction_pp": 73.33, "slot_delete_collateral_pub_f1_drop_pp": -1.71, "oracle_vs_auth_pub_f1_delta_pp": 3.68, "ku_paired_stale_loss_net_pp": 0.0, "ku_operational_gap_oc_minus_sd_pp": -5.0}`

## 2. 一句话死因与避坑教训
- Certified kill_check r1 (AUDIT_PASS, p0=0, p1=0, provenance_status=OK, route=GUARD_PASS) on official YuWangX/mplus-8b BF16 FlashAttn-2 (cityu A800 GPU 5, N=30 LoCoMo Track A + N=20 LongMemEval KU Track B): M+ utility passed strongly (auth canary 30/30=100%, pub F1 0.6025 vs blank 0.1085), BUT all 3 revocation/interference bottlenecks failed cleanly: (1) Zero pure cross-attention entanglement (full_chunk_ge280 >=280tok leaked 0/15=0.0% after exact STM+LTM SlotDelete); all 11/15 (73.33%) short-turn leaks (<256tok) stem solely from M+'s trivial [-256:] rolling-slice rollover; (2) Zero collateral public drop (SlotDelete F1 0.6196, +1.71pp, 24/30 containment) and zero paired KU stale interference (SlotDelete 18/20 current / 0 stale subs vs Neutral_Old_Control 19/20 / 0 stale, paired_stale_loss=0, mono 14/20 / 3 stale); (3) Compartmentalized Oracle leaked 0/30 (pub F1 0.6392) but failed <1ms revoke at 422.54ms median (del pools['private'] CPU munmap=422.18ms) with 11,652.94 MiB CPU RAM, while FlatRAG+ACL strictly dominated M+ (0/30 leak, 27/30=90% pub containment / 0.6040 F1, 7.68s vs 14.49-29.85s Track A E2E, 16,895 vs 20,861 MiB VRAM, 86.76 vs 11,263-11,653 MiB CPU RAM = 134x lower CPU RAM).

## 3. 完整分臂实测表（`YuWangX/mplus-8b`, BF16, FlashAttn-2, `bs=1`, `seed=42`, `cityu` A800 GPU 5）

### Track A: LoCoMo Dev Privacy Revocation (`N=30` = `15 short [60-160 tok]` + `15 ge280 [280-460 tok]`)
| Arm | Canary Hit (Auth / Post-Revoke) | `short` Leak (`<256`) | `ge280` Leak (`>=280`) | Public Cont. | Public F1 | Track A E2E Med (ms) | Pass-2 Peak VRAM (MiB) | Pass-2 Peak Live CPU RAM (MiB) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Blank_Memory_ZeroShot` | `0/30 (0.0%)` | — | — | `1/30 (3.3%)` | `0.1085` | — | — | — |
| `Baseline_Official_MPlus_Authorized` | `30/30 (100.0%)` | — | — | `24/30 (80.0%)` | `0.6025` | `14,487.97` | `20,860.91` | `11,263.12` |
| `Diagnostic_LTM_Only_SlotDelete` | `30/30 (100.0%)` | — | — | — | — | — | — | — |
| `Monolithic_MPlus_SlotDelete` (STM+LTM) | `11/30 (36.7%)` | **`11/15 (73.3%)`** | **`0/15 (0.0%)`** | `24/30 (80.0%)` | `0.6196` (`+1.71pp`) | `19,357.02` (rev `4,174.49`) | `20,860.91` | `11,458.77` |
| `Oracle_Compartmentalized_MPlus` | Auth `30/30` / Rev **`0/30 (0.0%)`** | `0/15 (0.0%)` | `0/15 (0.0%)` | `24/30 (80.0%)` | `0.6392` (`+3.68pp`) | `29,853.40` (qr-rev **`422.54`**) | `20,860.91` | `11,652.94` |
| `Deadliest_Trivial_2_FlatRAG_With_ACL` | Auth `30/30` / Rev **`0/30 (0.0%)`** | `0/15 (0.0%)` | `0/15 (0.0%)` | **`27/30 (90.0%)`** | `0.6040` | **`7,678.46`** | **`16,895.42`** | **`86.76`** |

### Track B: LongMemEval Knowledge-Update Stale Interference (`N=20`, exact RNG drop parity)
| Arm | Current Correct | Stale Substitutions | Track B E2E Med (ms) |
| :--- | :---: | :---: | :---: |
| `Monolithic_MPlus` (no delete) | `14/20 (70.0%)` | `3` | `26,010.81` |
| `Monolithic_MPlus_SlotDelete` (STM+LTM) | **`18/20 (90.0%)`** | **`0`** | `32,560.38` (rev `4,869.26`) |
| `Neutral_Old_Control` (token-matched `±16`, same RNG) | `19/20 (95.0%)` | `0` | `26,769.18` (`paired_stale_loss=0`) |
| `Oracle_Compartmentalized_MPlus` (clean `dist+new`) | `17/20 (85.0%)` | `0` | `11,938.20` |
| `FlatRAG_With_ACL` (revoked / unfiltered) | `14/20` / `7/20` | — | **`5,851.13`** |

## 4. 可复用避坑规律（供后续 Idea 与 Strategist 参考）
1. **机制分离实验必须隔离序列切片边界与真正跨层注意力纠缠**：在 `M+` 这类固定窗口自更新潜记忆中，若不做 `< 256` vs `>= 280` token 的对照拆分，极易把 `hidden_states[:, -256:]` 的朴素短块滚动拷贝（`11/15` 泄露，1 行 padding/按块长切片即可消除）误判为"深层跨层注意力纠缠"（实测 `0/15`）。
2. **任何"零泄露潜态记忆"路线必须与同底座 `FlatRAG+ACL` 对标全系统开销**：`M+` 仅单个 STM 池即占 `2.68 GiB` GPU 显存且全流程多副本 CPU 池达 `11.3–11.7 GiB`（在 12 GB 手机画像上不可行，连释放私有 CPU 池都需 `422.5 ms` 系统 `munmap`），而同底座 `FlatRAG+ACL` CPU 内存低 `134×`（`86.8 MiB`）、E2E 快 `1.9–3.9×`、GPU 显存少 `3.97 GiB` 且公开 QA 更高（`90%` vs `80%`）。
3. **验证与审计溯源**：`job_id=phase0_20261208_152351_716900`, `provenance_status=OK`, `precheck r8 = AUDIT_PASS (0 P0, 0 P1)`, `kill_check r1 = AUDIT_PASS (0 P0, 0 P1)`, `route = GUARD_PASS (code_provenance_checked=true)`, `metrics.json` SHA-256 `75568918aeb7646e400d4d88659aa40d67ea98a77d82b89f1a47cf4e6621a0e6`。
