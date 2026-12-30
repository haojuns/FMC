#!/usr/bin/env python3
"""Automated zero-side-effect regression test suite for Mobile + Agent Auto-Research Harness v2.

Verifies every confirmed fix from WORKFLOW_AUDIT_SYNTHESIS.md:
  1. `source_brief` guard blocks priming Assumptions sections and passes clean factual briefs.
  2. `fetch_ccfa_candidates.py` acceptance regex rejects under review / submitted / workshop / medical hits.
  3. `stage1c` guard protects principled MECH, blocks heuristics, and defers non-server-verifiable ideas in server-only mode.
  4. `init_idea_run.py --stage1c-json` blocks killed/deferred ideas and auto-injects deadliest_trivial_baseline into Pilot.
  5. `advance_stage.py dispatch-worker` blocks missing/rejected/mismatched-SHA precheck and held-out trace reuse.
  6. `check_run_guards.py --mode route` enforces v2 metrics keys, +-10% iso-budget, measured_gpu latency, task_level_metric, SHA-256 audit binding.
  7. `check_run_guards.py --mode checkpoint` prevents empty-arg bypass, empty templates, hype words, and AUDIT_REJECT promotion.
  8. `check_run_guards.py --mode spec_fairness` treats missing trivial baselines as hard ERROR.
  9. `check_run_guards.py --mode replan_constraints` enforces Opus SHA-256 inheritance & held-out non-reuse.
  10. `codex-auditor` snapshot isolation physically excludes sibling directories (`../../pilot`).
  11. `remote_job.py` `--bind-files` SHA-256 provenance & `check_run_guards --mode route` provenance verification (backward compatible).
  12. `advance_stage.py dispatch-worker` Pilot Phase-0 bottleneck pre-gate (`BLOCKED_MISSING_PHASE0`, `BLOCKED_PHASE0_NO_BOTTLENECK`, `--allow-skip-phase0`).
  13. `check_run_guards.py --mode code_lint` catches PIT-01/PIT-02/PIT-03 tripwires, `codex-auditor` auto-mounts `ENGINEERING_PITFALLS.md`, and `record-negative` emits `revoked` column.
  14. `agy-strategist` defaults to `gemini-4-carbon-high` with timeout fallback to `gemini-4-carbon-medium`.
  15. Stage 1D calibrated `scoop_check` guard & `dispatch-worker` gate (`CLEAR`, `DIFFERENTIATE`, `SCOOPED_KILL`, substrate/false-kill guards, anti-rubber-stamp, `--allow-skip-scoop-check`, staleness, and `BLOCKED_SCOOP_STALE_M2`).
  16. `VERIFIED_PAPERS.md` deduplication ledger (`fetch_ccfa_candidates.py` auto-exclusion by arXiv/GitHub/title + `scope=all|gpu_only` + `init_idea_run.py` idempotent registration & Section 2->1 promotion).
  17. Advisor Macro-First & Minimal Effective Design post-hoc gates (`agy-gatekeeper` consistency enforcement, `check_run_guards` stage1c & scoop_check `simple_adaptation_barriers`, and `init_idea_run.py` `simple_adaptation_baseline` propagation).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import py_compile
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BRIDGE_DIR = ROOT_DIR.parent / "research-bridge"
GUARD = ROOT_DIR / "guardrails" / "check_run_guards.py"
ADVANCE = ROOT_DIR / "scripts" / "advance_stage.py"
INIT_RUN = ROOT_DIR / "scripts" / "init_idea_run.py"
FETCHER = ROOT_DIR / "scripts" / "fetch_ccfa_candidates.py"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cmd(args: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(args, text=True, capture_output=True)
    return p.returncode, p.stdout, p.stderr


def assert_eq(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"TEST FAILED: {msg}")


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_syntax_and_schemas() -> None:
    scripts = [
        BRIDGE_DIR / "bin" / "codex-worker",
        BRIDGE_DIR / "bin" / "codex-auditor",
        BRIDGE_DIR / "bin" / "agy-strategist",
        BRIDGE_DIR / "bin" / "agy-gatekeeper",
        GUARD,
        ADVANCE,
        INIT_RUN,
        FETCHER,
        ROOT_DIR / "scripts" / "remote_job.py",
    ]
    for s in scripts:
        py_compile.compile(str(s), doraise=True)

    for schema in (BRIDGE_DIR / "schemas").glob("*.json"):
        json.loads(schema.read_text(encoding="utf-8"))

    import yaml
    cfg_by_name = {}
    for yml in (ROOT_DIR / "config").glob("*.yaml"):
        cfg_by_name[yml.name] = yaml.safe_load(yml.read_text(encoding="utf-8"))
    pipe = cfg_by_name.get("pipeline.yaml", {})
    assert_eq(pipe.get("project", {}).get("version") == "2.0", f"expected FMC v2.0 in pipeline.yaml, got {pipe.get('project')}")
    assert_eq("unified_fallback_tier" not in pipe.get("tracks", {}), f"TMC fallback must be deleted from pipeline.yaml: {pipe.get('tracks')}")
    assert_eq(len(pipe.get("dual_mechanism_standards", {}).get("five_criteria", [])) == 5, "expected 5 dual-mechanism standards in pipeline.yaml")
    vb = pipe.get("verification_budgets", {})
    assert_eq(vb.get("edge_device_scope") == "jetson_as_mobile", f"expected edge_device_scope=jetson_as_mobile, got {vb}")
    assert_eq(vb.get("jetson_task_notify_hours") == 2.5, f"expected jetson_task_notify_hours=2.5, got {vb}")
    assert_eq(vb.get("server_gpu_task_notify_hours") is None, f"expected server_gpu_task_notify_hours=None, got {vb}")
    cr = pipe.get("convergence_and_reporting", {})
    assert_eq(
        cr.get("require_end_to_end_primary_metric_net_gain_per_module") is True
        and cr.get("forbid_auxiliary_metric_excuse") is True
        and cr.get("plain_language_with_concrete_example_reporting") is True,
        f"FMC v2.0 convergence_and_reporting contract incomplete: {cr}",
    )
    models = pipe.get("models", {})
    assert_eq(models.get("gatekeeper", {}).get("max_input_chars") == 120000, f"expected max_input_chars=120000, got {models.get('gatekeeper')}")
    assert_eq(
        models.get("worker", {}).get("model") == "gpt-6.3-astra"
        and models.get("worker", {}).get("effort") == "max",
        f"expected worker gpt-6.3-astra max in pipeline.yaml, got {models.get('worker')}",
    )
    assert_eq(
        models.get("auditor", {}).get("model") == "gpt-6.3-astra"
        and models.get("auditor", {}).get("routine_effort") == "max"
        and models.get("auditor", {}).get("postcheck_effort") == "max"
        and models.get("auditor", {}).get("final_effort") == "max",
        f"expected auditor gpt-6.3-astra max across all phases in pipeline.yaml, got {models.get('auditor')}",
    )
    print("PASS [1/20] syntax, JSON schemas, and FMC v2.0 YAML contract (zero TMC, Jetson-as-mobile, 5 module rules)")


def test_fetcher_acceptance_filter() -> None:
    mod = load_module(FETCHER, "fetcher_mod")
    assert_eq(mod.detect_accepted_venues("Accepted at ICLR 2026") == ["ICLR"], "should accept ICLR 2026")
    assert_eq(mod.detect_accepted_venues("Camera-ready version for ICML 2026") == ["ICML"], "should accept ICML 2026")
    assert_eq(mod.detect_accepted_venues("Accepted at MobiCom 2026") == ["MobiCom"], "should accept MobiCom 2026")
    ub_v = mod.detect_accepted_venues("To appear in PACM IMWUT / UbiComp 2026")
    assert_eq("UbiComp" in ub_v and "IMWUT" in ub_v, f"should accept UbiComp/IMWUT 2026, got {ub_v}")
    assert_eq(mod.detect_accepted_venues("Not accepted at ICLR 2026") == [], "must reject 'Not accepted at ICLR 2026'")
    assert_eq(mod.detect_accepted_venues("Rejected from NeurIPS 2026") == [], "must reject 'Rejected from NeurIPS 2026'")
    assert_eq(mod.detect_accepted_venues("Under review at ICLR 2027") == [], "must reject under review")
    assert_eq(mod.detect_accepted_venues("Submitted to CVPR 2027") == [], "must reject submitted")
    assert_eq(mod.detect_accepted_venues("Accepted at NeurIPS 2026 Workshop on Agents") == [], "must reject workshop")
    assert_eq(mod.detect_accepted_venues("Findings of ACL 2026") == [], "must reject Findings")
    assert_eq(mod.detect_accepted_venues("20 pages, submit to AAAI 2027") == [], "must reject submit to")
    assert_eq(mod.detect_accepted_venues("Accepted to AAAI-27 Demo track") == [], "must reject Demo")

    # Verify dual-track min-stars defaults & verified canonical_url preference in emit_source_briefs
    rc_m, out_m, _ = run_cmd([sys.executable, str(FETCHER), "--track", "MobiCom", "--dry-run"])
    rc_u, out_u, _ = run_cmd([sys.executable, str(FETCHER), "--track", "UbiComp", "--dry-run"])
    assert_eq(rc_m == 0 and json.loads(out_m)["min_stars"] == 20, f"MobiCom default min_stars must be 20: {out_m}")
    assert_eq(rc_u == 0 and json.loads(out_u)["min_stars"] == 0, f"UbiComp default min_stars must be 0: {out_u}")
    with tempfile.TemporaryDirectory(prefix="fetcher_brief_") as btd:
        bp_list = mod.emit_source_briefs([{
            "title": "Dual Repo Test Paper",
            "accepted_ccf_a_venues": ["MobiCom"],
            "comment": "Accepted at MobiCom 2026",
            "published": "2026-10-01",
            "url": "https://arxiv.org/abs/2610.12345",
            "authors": ["A. Author"],
            "github_repos": ["https://github.com/org/empty-readme", "https://github.com/org/real-code"],
            "github_verification": {"canonical_url": "https://github.com/org/real-code", "stars": 42, "files": ["src"]},
            "abstract": "Pure factual abstract.",
        }], Path(btd))
        btxt = Path(bp_list[0]).read_text(encoding="utf-8")
        assert_eq("https://github.com/org/real-code" in btxt and "empty-readme" not in btxt, f"brief must emit verified canonical_url: {btxt}")
    print("PASS [2/20] fetcher strict accepted-only filter (incl. negation, MobiCom/UbiComp venues, dual-track stars, canonical URL)")


def test_source_brief_guard(tmp: Path) -> None:
    bad_brief = tmp / "bad_brief.md"
    bad_brief.write_text("# Brief\n## Abstract\nText\n## Observed Server-Centric Assumptions\n1. Foo\n", encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "source_brief", str(bad_brief)])
    assert_eq(rc == 1 and "GUARD_FAIL" in out, "must block priming source_brief")

    good_brief = tmp / "good_brief.md"
    good_brief.write_text(
        "# Factual Brief\n- GitHub: https://github.com/org/repo\n## Abstract\nPure factual abstract.\n",
        encoding="utf-8",
    )
    rc2, out2, _ = run_cmd([sys.executable, str(GUARD), "--mode", "source_brief", str(good_brief)])
    assert_eq(rc2 == 0 and "GUARD_PASS" in out2, f"clean brief should pass: {out2}")

    # Verify against real legacy primed brief if present
    legacy = ROOT_DIR / "ideas" / "trial_20261206" / "P1_BeaconKV" / "source_brief.md"
    if legacy.is_file():
        rc3, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "source_brief", str(legacy)])
        assert_eq(rc3 == 1, "must catch priming in legacy P1 source_brief.md")
    print("PASS [3/20] zero-priming source_brief guard")


def test_stage1c_and_init_run(tmp: Path) -> None:
    s1c = tmp / "opus_verdict_stage1c_screen.json"
    s1c.write_text(json.dumps({
        "gate": "stage1c_screen",
        "decision": "PROCEED",
        "summary": "Screened 3 candidates.",
        "screened_ideas": [
            {
                "idea_id": "M1",
                "plain_language_core": "Replace backprop layer ranking with forward feature KL + DP.",
                "codebook_v3_engine": "MECH",
                "phd_scope_fit": "core_model_adaptation",
                "problem_significance_ok": True,
                "minimal_effective_design_ok": True,
                "simple_adaptation_rebuttal_ok": True,
                "simple_adaptation_baseline": "Uniform last-k layer tuning",
                "mobile_design_space_ok": True,
                "design_space_assessment": "Couples forward-only scoring with latency-calibrated DP scheduling.",
                "deleted_claim_loss": "Without forward KL + DP, latency-constrained accuracy collapses under shift.",
                "distinguishing_control": "Random or last-k layer selection at equal FLOPs/memory budget.",
                "passes_deletion_test": True,
                "heuristic_or_routine_flag": False,
                "deadliest_trivial_baseline": "Uniform last-k layer tuning at equal memory budget",
                "verifiability": "gpu_proxy_ok",
                "evidence_mode": "server_measured",
                "first_falsifiable_observation": "Compare forward-KL DP vs last-k on shifting benchmark on GPU.",
                "recommended_track": "MobiCom",
                "verdict": "KEEP_TOP_CANDIDATE",
                "reason": "Principled MECH substitution.",
            },
            {
                "idea_id": "U1",
                "plain_language_core": "Offline-trace validated adaptive user-burden compression for mobile data collection.",
                "codebook_v3_engine": "GOAL",
                "phd_scope_fit": "core_data_collection",
                "problem_significance_ok": True,
                "minimal_effective_design_ok": True,
                "simple_adaptation_rebuttal_ok": True,
                "simple_adaptation_baseline": "Fixed-interval sampling on trace",
                "mobile_design_space_ok": True,
                "design_space_assessment": "Joint slot-aligned trigger and Jetson-runnable lightweight matcher.",
                "deleted_claim_loss": "Without adaptive trigger, user confirmation turns double on real traces.",
                "distinguishing_control": "Uniform fixed-interval prompt trigger at equal budget.",
                "passes_deletion_test": True,
                "heuristic_or_routine_flag": False,
                "deadliest_trivial_baseline": "Fixed-interval prompt trigger at equal confirmation budget",
                "verifiability": "offline_trace_ok",
                "evidence_mode": "offline_trace",
                "first_falsifiable_observation": "Replay public user-interaction traces + Jetson latency.",
                "recommended_track": "UbiComp",
                "verdict": "KEEP_TOP_CANDIDATE",
                "reason": "Kollect-style UbiComp idea verifiable on offline traces before late-stage user study.",
            },
            {
                "idea_id": "D1",
                "plain_language_core": "Lazy video summarization triggered only on user query.",
                "codebook_v3_engine": "GOAL",
                "phd_scope_fit": "core_data_collection",
                "problem_significance_ok": True,
                "minimal_effective_design_ok": True,
                "simple_adaptation_rebuttal_ok": True,
                "mobile_design_space_ok": True,
                "deleted_claim_loss": "Without lazy query commit, idle stream encoding energy explodes.",
                "distinguishing_control": "Uniform frame sampling at equal buffer bytes.",
                "passes_deletion_test": True,
                "heuristic_or_routine_flag": False,
                "deadliest_trivial_baseline": "Uniform lazy sampling over compressed ring buffer",
                "verifiability": "needs_device",
                "evidence_mode": "unsupported",
                "first_falsifiable_observation": "Measure phone codec power + 64MB buffer retention.",
                "recommended_track": "UbiComp",
                "verdict": "DEFER_NOT_SERVER_VERIFIABLE",
                "reason": "Strong idea, deferred out of server+Jetson queue.",
            },
            {
                "idea_id": "T1",
                "plain_language_core": "Swap RL reward from token count to prefill latency.",
                "codebook_v3_engine": "GOAL",
                "phd_scope_fit": "core_memory_management",
                "mobile_design_space_ok": False,
                "design_space_assessment": "Single reward-term tweak on crowded prefill reuse; thin mobile design space.",
                "deleted_claim_loss": "Claims better prefix cache hit rate.",
                "distinguishing_control": "Append-only freeze compression.",
                "passes_deletion_test": True,
                "heuristic_or_routine_flag": False,
                "deadliest_trivial_baseline": "Append-only freeze compression",
                "verifiability": "gpu_proxy_ok",
                "first_falsifiable_observation": "Compare prefix cache hit rate.",
                "recommended_track": "Discard",
                "verdict": "KILL_CROWDED_OR_WEAK",
                "reason": "Single reward tweak with thin mobile design space.",
            },
            {
                "idea_id": "H1",
                "plain_language_core": "Pin JSON keys with regex.",
                "codebook_v3_engine": "NONE_HEURISTIC_DISGUISE",
                "phd_scope_fit": "core_memory_management",
                "mobile_design_space_ok": False,
                "design_space_assessment": "Trivial regex pin rule.",
                "deleted_claim_loss": "None beyond standard prefix cache.",
                "distinguishing_control": "StreamingLLM + regex pin.",
                "passes_deletion_test": False,
                "heuristic_or_routine_flag": True,
                "deadliest_trivial_baseline": "Prefix cache + regex pin",
                "verifiability": "gpu_proxy_ok",
                "first_falsifiable_observation": "Compare vs prefix cache.",
                "recommended_track": "Discard",
                "verdict": "KILL_HEURISTIC_OR_JARGON",
                "reason": "Routine heuristic.",
            },
        ],
        "recommended_for_pilot": ["M1", "U1"],
        "deferred_not_server_verifiable": ["D1"],
        "killed_as_heuristic_or_jargon": ["H1"],
        "killed_as_crowded_or_weak": [],
        "checked_artifacts": ["ALL_UNRANKED_CARDS.md"],
    }), encoding="utf-8")

    # MECH + gpu_proxy_ok AND Kollect-style UbiComp offline_trace_ok both PASS in v2.0 server+Jetson mode
    rc_m1, out_m1, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c), "--idea-id", "M1"])
    assert_eq(rc_m1 == 0, f"M1 (MECH, gpu_proxy_ok) should pass: {out_m1}")
    rc_u1, out_u1, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c), "--idea-id", "U1"])
    assert_eq(rc_u1 == 0, f"U1 (UbiComp offline_trace_ok) should pass: {out_u1}")

    # Fail-closed check: missing problem_significance_ok on kept item must FAIL in v2.0 (without --legacy-compat)
    s1c_missing_macro = tmp / "opus_verdict_missing_macro.json"
    mm_payload = json.loads(s1c.read_text(encoding="utf-8"))
    mm_payload["screened_ideas"][0].pop("problem_significance_ok", None)
    s1c_missing_macro.write_text(json.dumps(mm_payload), encoding="utf-8")
    rc_mm, out_mm, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c_missing_macro), "--idea-id", "M1"])
    assert_eq(rc_mm == 1 and "problem significance" in out_mm, f"missing macro bool must fail-closed: {out_mm}")

    # Deferred needs_device blocked in server+Jetson mode
    rc_d1, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c), "--idea-id", "D1"])
    assert_eq(rc_d1 == 1, "D1 (needs_device) must be blocked in server+Jetson mode")

    # Heuristic blocked
    rc_h1, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c), "--idea-id", "H1"])
    assert_eq(rc_h1 == 1, "H1 (heuristic) must be blocked")

    # Thin mobile design space (single reward tweak) blocked
    rc_t1, out_t1, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c), "--idea-id", "T1"])
    assert_eq(rc_t1 == 1 and "mobile_design_space_ok" in out_t1, f"T1 (thin design space) must be blocked: {out_t1}")

    # Also verify inconsistent batch (KEEP with out_of_scope) is blocked mechanically
    s1c_oos = tmp / "opus_verdict_oos.json"
    oos_payload = json.loads(s1c.read_text(encoding="utf-8"))
    oos_payload["screened_ideas"][0]["phd_scope_fit"] = "out_of_scope"
    s1c_oos.write_text(json.dumps(oos_payload), encoding="utf-8")
    rc_oos, out_oos, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(s1c_oos), "--idea-id", "M1"])
    assert_eq(rc_oos == 1 and "out_of_scope" in out_oos, f"out_of_scope must be blocked: {out_oos}")

    # init_idea_run.py blocks H1 and track mismatch, succeeds on M1 and protects non-empty trace_ledger under --force
    runs_dir = tmp / "runs"
    rc_bad_init, _, _ = run_cmd([
        sys.executable, str(INIT_RUN), "test_h1", "--track", "MobiCom",
        "--stage1c-json", str(s1c), "--candidate-id", "H1", "--runs-dir", str(runs_dir),
    ])
    assert_eq(rc_bad_init != 0, "init_idea_run must reject killed candidate H1")

    rc_tm_init, _, err_tm = run_cmd([
        sys.executable, str(INIT_RUN), "test_m1_wrong_track", "--track", "UbiComp",
        "--stage1c-json", str(s1c), "--candidate-id", "M1", "--runs-dir", str(runs_dir),
    ])
    assert_eq(rc_tm_init != 0 and "TRACK_MISMATCH" in err_tm, f"init_idea_run must block track mismatch: {err_tm}")

    rc_ok_init, out_ok_init, err_ok_init = run_cmd([
        sys.executable, str(INIT_RUN), "test_m1", "--title", "KL DP", "--track", "MobiCom",
        "--stage1c-json", str(s1c), "--candidate-id", "M1", "--runs-dir", str(runs_dir),
    ])
    assert_eq(rc_ok_init == 0, f"init_idea_run M1 failed: {out_ok_init} {err_ok_init}")
    pilot_spec = (runs_dir / "test_m1" / "pilot" / "task_spec.md").read_text(encoding="utf-8")
    assert_eq("Uniform last-k layer tuning at equal memory budget" in pilot_spec, "deadliest_trivial_baseline not injected!")
    ledger_p = runs_dir / "test_m1" / "trace_ledger.json"
    assert_eq(ledger_p.is_file(), "trace_ledger.json not created!")
    state_md = (runs_dir / "test_m1" / "STATE.md").read_text(encoding="utf-8")
    assert_eq("Stage 1D scoop_check.json" in state_md and "TMC" not in state_md, f"STATE.md must include Stage 1D and zero TMC: {state_md}")

    # Non-empty trace_ledger must survive --force re-init!
    ledger_p.write_text(json.dumps({"consumed_heldout_ids": ["locked_t1"], "rounds": [{"route_id": "r1", "heldout_ids": ["locked_t1"]}]}), encoding="utf-8")
    rc_force, _, _ = run_cmd([
        sys.executable, str(INIT_RUN), "test_m1", "--title", "KL DP", "--track", "MobiCom",
        "--stage1c-json", str(s1c), "--candidate-id", "M1", "--runs-dir", str(runs_dir), "--force",
    ])
    assert_eq(rc_force == 0 and "locked_t1" in ledger_p.read_text(encoding="utf-8"), "--force must preserve non-empty trace_ledger.json!")
    print("PASS [4/20] stage1c Fail-Closed / UbiComp offline_trace / init_idea_run track-alignment & ledger preservation")


def _write_valid_route(
    route_dir: Path,
    idea_id: str,
    route_id: str,
    pre_verdict: str = "AUDIT_PASS",
    post_verdict: str = "AUDIT_PASS",
    spec_sha_override: str | None = None,
    metrics_overrides: dict | None = None,
) -> None:
    route_dir.mkdir(parents=True, exist_ok=True)
    bridge = route_dir / ".bridge"
    bridge.mkdir(parents=True, exist_ok=True)

    spec_p = route_dir / "task_spec.md"
    spec_p.write_text(
        f"# Spec {route_id}\n"
        "- Profile: smartphone_flagship_12gb\n"
        "- Seeds: [42]\n"
        "- Overhead: included\n"
        "- Kill Condition: < 5% speedup\n"
        "- Split: dev 0..9, held-out test 10..19\n"
        "- Deadliest Trivial Baseline: Simple_Heuristic\n"
        "- Pilot Hygiene: untruncated bottleneck_exists check\n",
        encoding="utf-8",
    )
    spec_sha = spec_sha_override or sha256_file(spec_p)

    (route_dir / "run.log").write_text("seed=42 ok\n", encoding="utf-8")
    metrics = {
        "idea_id": idea_id,
        "route_id": route_id,
        "track": "MobiCom",
        "mobile_proxy_profile": "smartphone_flagship_12gb",
        "measurement_mode": "mobile_proxy_emulated",
        "latency_source": "measured_gpu",
        "bottleneck_exists": True,
        "task_level_metric_included": True,
        "iso_budget_axis": "kv_bytes_read_frac",
        "kv_bytes_read_frac": {"baseline": 0.25, "method": 0.27},
        "split": "heldout_test",
        "evaluated_trace_ids": ["t10", "t11"],
        "seeds": [42],
        "overhead_included": True,
        "baseline": {"latency_ms": 100.0, "task_success": 0.72, "kv_bytes_read_frac": 0.25},
        "method": {"latency_ms": 62.0, "task_success": 0.78, "kv_bytes_read_frac": 0.27},
        "overhead_breakdown": {"scheduler_ms": 1.2},
        "delta_summary": {"latency_reduction_pct": 38.0, "task_success_pp": 6.0},
        "kill_condition_triggered": False,
    }
    if metrics_overrides:
        metrics.update(metrics_overrides)
    mp = route_dir / "metrics.json"
    mp.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    m_sha = sha256_file(mp)

    pre_rep = bridge / "audit_report_precheck_r1.json"
    pre_rep.write_text(json.dumps({
        "verdict": pre_verdict,
        "phase": "precheck",
        "reasoning_effort": "high",
        "summary": "pre",
        "checked_artifacts": ["task_spec.md"],
        "p0_blockers": [] if pre_verdict == "AUDIT_PASS" else [{"id": "P0-1", "category": "logic_flaw", "description": "x", "evidence": "y", "fix_instruction": "z"}],
        "p1_suggestions": [],
        "_binding": {"spec_sha256": spec_sha},
    }), encoding="utf-8")

    post_rep = bridge / "audit_report_postcheck_r1.json"
    post_rep.write_text(json.dumps({
        "verdict": post_verdict,
        "phase": "postcheck",
        "reasoning_effort": "high",
        "summary": "post",
        "checked_artifacts": ["metrics.json", "run.log"],
        "p0_blockers": [] if post_verdict == "AUDIT_PASS" else [{"id": "P0-1", "category": "metric_error", "description": "x", "evidence": "y", "fix_instruction": "z"}],
        "p1_suggestions": [],
        "_binding": {"spec_sha256": spec_sha, "artifact_hashes": {"metrics.json": m_sha}},
    }), encoding="utf-8")

    (bridge / "audit_index.json").write_text(json.dumps({
        "phases": {
            "precheck": {
                "latest_round": 1,
                "verdict": pre_verdict,
                "spec_sha256": spec_sha,
                "report_file": str(pre_rep),
            },
            "postcheck": {
                "latest_round": 1,
                "verdict": post_verdict,
                "spec_sha256": spec_sha,
                "artifact_hashes": {"metrics.json": m_sha},
                "report_file": str(post_rep),
            },
        }
    }, indent=2), encoding="utf-8")


def test_dispatch_worker_and_route_guards(tmp: Path) -> None:
    run_dir = tmp / "run_demo"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "STATE.md").write_text("# State\n", encoding="utf-8")
    (run_dir / "trace_ledger.json").write_text(json.dumps({"consumed_heldout_ids": ["t10"], "rounds": []}), encoding="utf-8")

    # 1. Precheck REJECT must block dispatch-worker
    r_rej = run_dir / "round1" / "route_rej"
    _write_valid_route(r_rej, "demo", "route_rej", pre_verdict="AUDIT_REJECT")
    rc, _, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r_rej), "--dry-run"])
    assert_eq(rc != 0, "dispatch-worker must block precheck AUDIT_REJECT")

    # 2. Precheck spec_sha256 mismatch must block dispatch-worker
    r_stale = run_dir / "round1" / "route_stale"
    _write_valid_route(r_stale, "demo", "route_stale", spec_sha_override="deadbeef")
    rc, _, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r_stale), "--dry-run"])
    assert_eq(rc != 0, "dispatch-worker must block stale precheck SHA-256")

    # 3. Held-out trace reuse must block dispatch-worker
    r_ok = run_dir / "round1" / "route_ok"
    _write_valid_route(r_ok, "demo", "route_ok")
    rc_reuse, _, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r_ok), "--heldout-ids", "t10,t12", "--dry-run"])
    assert_eq(rc_reuse != 0, "dispatch-worker must block reusing consumed held-out ID t10")

    rc_good, out_good, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r_ok), "--heldout-ids", "t20,t21", "--dry-run"])
    assert_eq(rc_good == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_good, f"valid dispatch should pass: {out_good}")
    print("PASS [5/20] advance_stage dispatch-worker precheck SHA-256 & held-out lock")

    # 4. Route guard checks: non-iso-byte (>10%), analytic_proxy latency, missing task_level_metric
    r_noniso = run_dir / "round1" / "route_noniso"
    _write_valid_route(r_noniso, "demo", "route_noniso", metrics_overrides={
        "kv_bytes_read_frac": {"baseline": 0.13, "method": 0.79},
    })
    rc_ni, out_ni, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_noniso)])
    assert_eq(rc_ni == 1 and "non-iso-budget" in out_ni, f"must block >10% non-iso-byte comparison: {out_ni}")

    r_analytic = run_dir / "round1" / "route_analytic"
    _write_valid_route(r_analytic, "demo", "route_analytic", metrics_overrides={"latency_source": "analytic_proxy"})
    rc_an, out_an, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_analytic)])
    assert_eq(rc_an == 1 and "analytic_proxy" in out_an, f"must block analytic_proxy MobiCom latency: {out_an}")

    r_tf = run_dir / "round1" / "route_tf"
    _write_valid_route(r_tf, "demo", "route_tf", metrics_overrides={"task_level_metric_included": False})
    rc_tf, out_tf, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_tf)])
    assert_eq(rc_tf == 1 and "task_level_metric_included" in out_tf, f"must block teacher-forced-only metric: {out_tf}")

    rc_ok_r, out_ok_r, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_ok)])
    assert_eq(rc_ok_r == 0 and "GUARD_PASS" in out_ok_r, f"clean route should pass: {out_ok_r}")
    # Verify --require-xhigh rejects high effort and accepts max effort
    rc_req_hi, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--require-xhigh", str(r_ok)])
    assert_eq(rc_req_hi == 1, "--require-xhigh must reject high-effort postcheck")
    post_p = r_ok / ".bridge" / "audit_report_postcheck_r1.json"
    post_obj = json.loads(post_p.read_text(encoding="utf-8"))
    post_obj["reasoning_effort"] = "max"
    post_p.write_text(json.dumps(post_obj), encoding="utf-8")
    rc_req_max, out_req_max, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--require-xhigh", str(r_ok)])
    assert_eq(rc_req_max == 0 and "GUARD_PASS" in out_req_max, f"--require-xhigh must accept max-effort postcheck: {out_req_max}")
    print("PASS [6/20] route guard (iso-budget +-10%, measured_gpu, task-level metric, SHA-256, max/xhigh final effort)")


def test_checkpoint_and_fairness_and_replan(tmp: Path) -> None:
    run_dir = tmp / "run_cp"
    stage_dir = run_dir / "round1"
    stage_dir.mkdir(parents=True, exist_ok=True)

    # Empty template checkpoint MUST FAIL
    empty_cp = stage_dir / "EMPTY_CP.md"
    empty_cp.write_text("# Checkpoint\n| A | B | C |\n| :--- | :--- | :--- |\n| r1 | | |\n", encoding="utf-8")
    rc_e, out_e, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(empty_cp)])
    assert_eq(rc_e == 1 and "zero-route bypass" in out_e and "empty/unfilled template" in out_e, f"must block empty template & zero routes: {out_e}")

    # Real legacy empty final/CHECKPOINT.md MUST FAIL
    legacy_empty = ROOT_DIR / "runs" / "2026-12_P1_SchemaBeacon" / "final" / "CHECKPOINT.md"
    if legacy_empty.is_file():
        rc_le, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(legacy_empty)])
        assert_eq(rc_le == 1, "legacy empty final/CHECKPOINT.md must now FAIL guard")

    # Add one passing route and one hype checkpoint -> hype lint MUST FAIL
    _write_valid_route(stage_dir / "route_1", "cp_demo", "route_1")
    hype_cp = stage_dir / "HYPE_CP.md"
    hype_cp.write_text(
        "# Checkpoint\n" + ("Detailed factual report on iso-budget latency and executable task success. " * 6) + "\n"
        "Route 1 achieved 碾压 +15.44 pp! over baseline on held-out split.\n",
        encoding="utf-8",
    )
    rc_h, out_h, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(hype_cp)])
    assert_eq(rc_h == 1 and "hype-word lint" in out_h, f"hype checkpoint must fail: {out_h}")

    # Clean checkpoint with auto-discovered route_1 PASSES promote!
    good_cp = stage_dir / "CHECKPOINT.md"
    good_cp.write_text(
        "# Round 1 Checkpoint\n"
        "## Pilot Evidence\n"
        "After baseline hygiene cleanup (releasing per-layer query tensors), untruncated workload peak KV exceeded 1.82 GiB vs 1.50 GiB budget.\n"
        "## Equal-Budget Route Comparison\n"
        "| Route | kv_bytes_read_frac | measured_gpu_ms | executable_success | audit |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n"
        "| baseline | 0.25 | 100.0 | 0.72 | AUDIT_PASS |\n"
        "| route_1 | 0.27 | 62.0 | 0.78 | AUDIT_PASS |\n",
        encoding="utf-8",
    )
    rc_g, out_g, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(good_cp)])
    assert_eq(rc_g == 0 and "GUARD_PASS" in out_g, f"clean checkpoint with auto-discovered route must pass: {out_g}")

    # Now add a rejected route_2 -> promote MUST FAIL, diagnose with DIAGNOSIS header PASSES!
    _write_valid_route(stage_dir / "route_2", "cp_demo", "route_2", post_verdict="AUDIT_REJECT")
    rc_p2, _, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(good_cp), "--intent", "promote"])
    assert_eq(rc_p2 == 1, "promote must fail when any discovered route is AUDIT_REJECT")

    diag_cp = stage_dir / "DIAG_CP.md"
    diag_cp.write_text("# DIAGNOSIS Checkpoint\n" + good_cp.read_text(encoding="utf-8"), encoding="utf-8")
    rc_d2, out_d2, _ = run_cmd([sys.executable, str(GUARD), "--mode", "checkpoint", str(diag_cp), "--intent", "diagnose"])
    assert_eq(rc_d2 == 0, f"diagnose checkpoint should pass for diagnostic review: {out_d2}")
    print("PASS [7/20] checkpoint guard (auto-discovery, empty template, hype lint, promote vs. diagnose)")

    # Spec fairness missing_trivial_baselines MUST BE ERROR (not warning!)
    sf = tmp / "opus_verdict_spec_fairness.json"
    sf.write_text(json.dumps({
        "gate": "spec_fairness",
        "decision": "PROCEED",
        "recommended_track": "MobiCom",
        "one_line_verdict": "ok",
        "iso_budget_fairness_ok": True,
        "missing_trivial_baselines": ["JSON grammar-position trigger"],
        "motivation_artifact_risk": "low",
        "required_spec_patches": [],
        "checked_artifacts": [],
    }), encoding="utf-8")
    rc_sf, out_sf, _ = run_cmd([sys.executable, str(GUARD), "--mode", "spec_fairness", str(sf)])
    assert_eq(rc_sf == 1 and "missing deadly trivial baseline" in out_sf, f"missing trivial baseline must be ERROR: {out_sf}")
    print("PASS [8/20] spec_fairness upgrades missing_trivial_baselines to hard ERROR")

    # Replan constraints: must inherit Opus SHA-256, iso-budget, and never reuse consumed held-out IDs
    ov = tmp / "opus_verdict_r1_to_r2.json"
    ov.write_text(json.dumps({
        "decision": "PIVOT",
        "hard_constraints_for_next_round": ["Compare all triggers at iso-byte budget (+-10%)"],
        "required_kill_thresholds": ["Kill if iso-byte accuracy gain < +2pp over grammar trigger"],
    }), encoding="utf-8")
    ov_sha = sha256_file(ov)
    ledger = tmp / "trace_ledger.json"
    ledger.write_text(json.dumps({"consumed_heldout_ids": ["trace_12", "trace_13"], "rounds": []}), encoding="utf-8")

    bad_replan = tmp / "bad_replan.json"
    bad_replan.write_text(json.dumps({
        "_binding": {"opus_verdict_sha256": ov_sha},
        "proposed_routes": [{"route_id": "r2", "kill_condition": "Validate on trace_12 with iso-byte budget"}],
    }), encoding="utf-8")
    rc_br, out_br, _ = run_cmd([
        sys.executable, str(GUARD), "--mode", "replan_constraints", str(bad_replan),
        "--opus-verdict", str(ov), "--trace-ledger", str(ledger),
    ])
    assert_eq(rc_br == 1 and "trace_12" in out_br, f"replan reusing consumed held-out trace_12 must FAIL: {out_br}")

    good_replan = tmp / "good_replan.json"
    good_replan.write_text(json.dumps({
        "_binding": {"opus_verdict_sha256": ov_sha},
        "proposed_routes": [{"route_id": "r2", "kill_condition": "Validate on fresh trace_30..45 at iso-byte budget"}],
    }), encoding="utf-8")
    rc_gr, out_gr, _ = run_cmd([
        sys.executable, str(GUARD), "--mode", "replan_constraints", str(good_replan),
        "--opus-verdict", str(ov), "--trace-ledger", str(ledger),
    ])
    assert_eq(rc_gr == 0, f"valid replan inheriting Opus constraints should PASS: {out_gr}")
    print("PASS [9/20] replan_constraints guard (Opus SHA-256 + iso-budget + held-out non-reuse)")


def test_auditor_snapshot_isolation(tmp: Path) -> None:
    # Verify build_snapshot physically separates route from ../../pilot and copies whitelist
    src = (BRIDGE_DIR / "bin" / "codex-auditor").read_text(encoding="utf-8")
    ns: dict = {}
    exec(compile(src, str(BRIDGE_DIR / "bin" / "codex-auditor"), "exec"), ns)

    run_dir = tmp / "iso_run"
    pilot = run_dir / "pilot"
    route1 = run_dir / "round1" / "route_1"
    pilot.mkdir(parents=True)
    route1.mkdir(parents=True)
    (pilot / "secret_pilot.txt").write_text("DO_NOT_LEAK", encoding="utf-8")
    tf = route1 / "task_spec.md"
    tf.write_text("# Spec\n", encoding="utf-8")
    wl = tmp / "profile.yaml"
    wl.write_text("ok: true\n", encoding="utf-8")

    snap_ws = ns["build_snapshot"](route1, tf, [wl])
    try:
        assert_eq((snap_ws / "task_spec.md").is_file(), "task_spec should exist in snapshot")
        assert_eq((snap_ws / "_whitelist" / "profile.yaml").is_file(), "whitelist should exist in snapshot")
        assert_eq(not (snap_ws.parent.parent / "pilot" / "secret_pilot.txt").exists(), "relative ../../pilot must NOT exist!")
    finally:
        import shutil
        shutil.rmtree(snap_ws.parent, ignore_errors=True)
    print("PASS [10/20] codex-auditor /tmp snapshot physical isolation")


def test_code_provenance_binding(tmp: Path) -> None:
    rj = load_module(ROOT_DIR / "scripts" / "remote_job.py", "remote_job_mod")
    work = tmp / "prov_work"
    work.mkdir(parents=True)
    script = work / "run_exp.py"
    script.write_text("print('hello provenance')\n", encoding="utf-8")
    expected_sha = sha256_file(script)

    bound = rj.parse_bind_files([str(script)])
    assert_eq("run_exp.py" in bound and bound["run_exp.py"]["local_sha256"] == expected_sha, "parse_bind_files sha mismatch")

    bound_map = {k: v["local_sha256"] for k, v in bound.items()}
    ok, mismatches, remote_hashes = rj.verify_code_provenance(bound_map, f"{expected_sha}  run_exp.py\n", local_dir=work)
    assert_eq(ok and not mismatches and remote_hashes.get("run_exp.py") == expected_sha, f"exact match must pass: {mismatches}")

    ok_bad, mm_bad, _ = rj.verify_code_provenance(bound_map, f"{'0' * 64}  run_exp.py\n", local_dir=work)
    assert_eq(not ok_bad and len(mm_bad) == 1, f"tampered remote sha must fail: {mm_bad}")

    ok_miss, mm_miss, _ = rj.verify_code_provenance(bound_map, "MISSING  run_exp.py\n", local_dir=work)
    assert_eq(not ok_miss and "missing" in mm_miss[0].lower(), f"MISSING remote file must fail: {mm_miss}")

    # Route guard provenance check (PASS -> tamper -> FAIL)
    r_prov = tmp / "run_prov" / "round1" / "route_prov"
    r_prov.mkdir(parents=True)
    exp_py = r_prov / "run_exp.py"
    exp_py.write_text("x = 1\n", encoding="utf-8")
    exp_sha = sha256_file(exp_py)
    _write_valid_route(
        r_prov,
        "prov_demo",
        "route_prov",
        metrics_overrides={
            "code_sha256": {"run_exp.py": exp_sha},
            "runtime_env": {"torch": "2.6.0", "transformers": "4.49.0", "cuda": "12.4", "gpu": "L40"},
        },
    )
    (r_prov / ".bridge" / "remote_job_prov.json").write_text(json.dumps({
        "job_id": "prov_1",
        "bound_files": {"run_exp.py": exp_sha},
        "remote_code_hashes": {"run_exp.py": exp_sha},
        "provenance_status": "OK",
    }), encoding="utf-8")
    rc_ok, out_ok, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_prov)])
    assert_eq(rc_ok == 0 and '"code_provenance_checked": true' in out_ok, f"bound provenance route must pass: {out_ok}")

    # Modify script after execution -> route guard must catch PROVENANCE_MISMATCH
    exp_py.write_text("x = 999  # silently edited post-run\n", encoding="utf-8")
    rc_tamper, out_tamper, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_prov)])
    assert_eq(rc_tamper == 1 and "PROVENANCE_MISMATCH" in out_tamper, f"tampered script must trigger PROVENANCE_MISMATCH: {out_tamper}")

    # Restore script, mark remote_job provenance_status as PROVENANCE_MISMATCH -> must FAIL
    exp_py.write_text("x = 1\n", encoding="utf-8")
    (r_prov / ".bridge" / "remote_job_prov.json").write_text(json.dumps({
        "job_id": "prov_1",
        "bound_files": {"run_exp.py": exp_sha},
        "remote_code_hashes": {"run_exp.py": "f" * 64},
        "provenance_status": "PROVENANCE_MISMATCH",
        "provenance_mismatches": ["run_exp.py: remote != local"],
    }), encoding="utf-8")
    rc_rm, out_rm, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_prov)])
    assert_eq(rc_rm == 1 and "PROVENANCE_MISMATCH" in out_rm, f"remote PROVENANCE_MISMATCH must fail route guard: {out_rm}")
    print("PASS [11/20] execution code SHA-256 provenance binding & route guard check")


def _make_scoop_payload(
    idea_id: str,
    verdict: str = "CLEAR",
    checked_utc: str | None = None,
    candidate_id: str = "C-01",
    checked_modules: list[dict] | None = None,
    queries_run: list[str] | None = None,
    sources_checked: list[str] | None = None,
    module_collisions: list[dict] | None = None,
    differentiation_plan: list[dict] | None = None,
    summary: str = "Checked live arXiv and group bib; no core mechanism collision found.",
) -> dict:
    ts = checked_utc or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    mods = checked_modules if checked_modules is not None else [
        {"id": "M1", "mechanism": "Exact gold-prefix first-divergence readout gradient harvesting on edge buffer"}
    ]
    queries = queries_run if queries_run is not None else [
        "gold prefix first divergence gradient selection edge LLM",
        "post update edge agent hotfix folded quantization",
    ]
    sources = sources_checked if sources_checked is not None else ["arxiv", "scholar_web", "own_bib"]
    collisions = module_collisions if module_collisions is not None else [
        {
            "module": "M1",
            "title": "LESS: Selecting Influential Data for Targeted Instruction Tuning",
            "venue_or_arxiv": "ICML'24",
            "overlap_mechanism": "Uses gradient similarity for sample selection, but requires warmup LoRA and full backward pass.",
            "severity": "LOW",
            "self_overlap": False,
        },
        {
            "module": "combined_system",
            "title": "RunFerence: On-device Agent Runtime Optimization",
            "venue_or_arxiv": "MobiCom'26",
            "overlap_mechanism": "Optimizes inference-time agent runtime without weight adaptation or post-update hot-fix.",
            "severity": "LOW",
            "self_overlap": True,
        },
    ]
    payload: dict = {
        "schema": "scoop_check/v1",
        "idea_id": idea_id,
        "candidate_id": candidate_id,
        "checked_utc": ts,
        "checked_modules": mods,
        "queries_run": queries,
        "sources_checked": sources,
        "module_collisions": collisions,
        "simple_adaptation_barriers": [
            {
                "prior_work": "LESS (ICML'24)",
                "naive_adaptation": "Run LESS with rank-4 LoRA on edge buffer",
                "why_adaptation_fails": "Warmup full-backward gradient projection exceeds the mobile 4 GiB VRAM ceiling by >3x even at rank 4.",
            }
        ],
        "verdict": verdict,
        "differentiation_plan": differentiation_plan if differentiation_plan is not None else [],
        "summary": summary,
    }
    return payload


def test_pilot_phase0_pre_gate(tmp: Path) -> None:
    run_dir = tmp / "run_p0"
    pilot_dir = run_dir / "pilot"
    phase0_dir = pilot_dir / "phase0"
    _write_valid_route(pilot_dir, "p0_demo", "pilot")
    _write_valid_route(phase0_dir, "p0_demo", "pilot_phase0")
    (run_dir / "scoop_check.json").write_text(
        json.dumps(_make_scoop_payload("run_p0", verdict="CLEAR"), indent=2),
        encoding="utf-8",
    )
    (phase0_dir / "metrics.json").unlink()  # phase0 not executed yet

    # 1. Dispatching pilot/phase0 itself is allowed (not blocked by missing phase0/metrics.json)
    rc_p0_self, out_p0_self, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(phase0_dir), "--dry-run"])
    assert_eq(rc_p0_self == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_p0_self, f"phase0 worker itself must be dispatchable: {out_p0_self}")

    # 2. Dispatching pilot method without phase0/metrics.json MUST BE BLOCKED
    rc_miss, out_miss, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--dry-run"])
    assert_eq(rc_miss == 1 and "BLOCKED_MISSING_PHASE0" in out_miss, f"pilot dispatch without phase0 must fail: {out_miss}")

    # 3. Legacy escape hatch --allow-skip-phase0 allows dispatch when phase0/metrics.json is absent
    rc_skip, out_skip, _ = run_cmd([
        sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--allow-skip-phase0", "--dry-run"
    ])
    assert_eq(rc_skip == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_skip, f"--allow-skip-phase0 should pass when phase0 absent: {out_skip}")

    # 4. If phase0 measured bottleneck_exists=false, dispatch MUST BE BLOCKED even with --allow-skip-phase0
    (phase0_dir / "metrics.json").write_text(json.dumps({"bottleneck_exists": False, "baseline": {"latency_ms": 100.0}}), encoding="utf-8")
    rc_nobn, out_nobn, _ = run_cmd([
        sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--allow-skip-phase0", "--dry-run"
    ])
    assert_eq(rc_nobn == 1 and "BLOCKED_PHASE0_NO_BOTTLENECK" in out_nobn, f"bottleneck_exists=false must always block method dispatch: {out_nobn}")

    # 4b. 1-key toy Phase-0 JSON without evidence or with decision_valid=False MUST BE BLOCKED
    (phase0_dir / "metrics.json").write_text(json.dumps({"bottleneck_exists": True}), encoding="utf-8")
    rc_toy, out_toy, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--dry-run"])
    assert_eq(rc_toy == 1 and "BLOCKED_PHASE0_NO_EVIDENCE" in out_toy, f"1-key toy phase0 must fail: {out_toy}")

    (phase0_dir / "metrics.json").write_text(json.dumps({"bottleneck_exists": True, "decision_valid": False, "baseline": {"ms": 100}}), encoding="utf-8")
    rc_inv, out_inv, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--dry-run"])
    assert_eq(rc_inv == 1 and "BLOCKED_PHASE0_INVALID_RUN" in out_inv, f"invalid phase0 run must fail: {out_inv}")

    # 5. Once phase0 confirms bottleneck_exists=true with real baseline evidence, pilot method dispatch PASSES
    (phase0_dir / "metrics.json").write_text(json.dumps({"bottleneck_exists": True, "baseline": {"latency_ms": 180.0}}), encoding="utf-8")
    rc_pass, out_pass, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(pilot_dir), "--dry-run"])
    assert_eq(rc_pass == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_pass, f"bottleneck_exists=true with evidence must unblock pilot dispatch: {out_pass}")
    print("PASS [12/20] pilot Phase-0 bottleneck pre-gate (missing / false / toy / invalid / true / --allow-skip-phase0)")


def test_code_lint_pitfalls_and_revoked_column(tmp: Path) -> None:
    lint_dir = tmp / "lint_cases"
    lint_dir.mkdir(parents=True)

    # PIT-01 bad vs fixed
    p1_bad = lint_dir / "pit01_bad.py"
    p1_bad.write_text(
        "def load(m, sd):\n"
        "    m = m.to_empty(device='cuda')\n"
        "    m.load_state_dict(sd, strict=True)\n"
        "    return m\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p1_bad)])
    assert_eq(rc == 1 and "PIT-01" in out, f"PIT-01 bad script must fail code_lint: {out}")

    p1_ok = lint_dir / "pit01_ok.py"
    p1_ok.write_text(
        "def load(m, sd, cfg):\n"
        "    m = m.to_empty(device='cuda')\n"
        "    m.load_state_dict(sd, strict=True)\n"
        "    m.model.rotary_emb = type(m.model.rotary_emb)(config=cfg).to('cuda')\n"
        "    return m\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p1_ok)])
    assert_eq(rc == 0, f"PIT-01 fixed script should pass code_lint: {out}")

    # PIT-02 bad vs clean two-pass
    p2_bad = lint_dir / "pit02_bad.py"
    p2_bad.write_text(
        "import time, tracemalloc\n"
        "def measure(fn):\n"
        "    tracemalloc.start()\n"
        "    t0 = time.perf_counter()\n"
        "    fn()\n"
        "    dt = time.perf_counter() - t0\n"
        "    _, peak = tracemalloc.get_traced_memory()\n"
        "    tracemalloc.stop()\n"
        "    return dt, peak\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p2_bad)])
    assert_eq(rc == 1 and "PIT-02" in out, f"PIT-02 bad script must fail code_lint: {out}")

    p2_ok = lint_dir / "pit02_ok.py"
    p2_ok.write_text(
        "import time, tracemalloc\n"
        "def measure(fn):\n"
        "    t0 = time.perf_counter()\n"
        "    fn()\n"
        "    dt = time.perf_counter() - t0\n"
        "    tracemalloc.start()\n"
        "    fn()\n"
        "    _, peak = tracemalloc.get_traced_memory()\n"
        "    tracemalloc.stop()\n"
        "    return dt, peak\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p2_ok)])
    assert_eq(rc == 0, f"PIT-02 two-pass script should pass code_lint: {out}")

    # PIT-03 bad vs clean (ensure logging preview slices do not false-positive)
    p3_bad = lint_dir / "pit03_bad.py"
    p3_bad.write_text(
        "def build(tok, prompt, assistant_text):\n"
        "    ids = tok(prompt, truncation=True)\n"
        "    short = tok.encode(prompt)[:2048]\n"
        "    a = assistant_text[:240]\n"
        "    return ids, short, a\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p3_bad)])
    res3 = json.loads(out)
    assert_eq(rc == 1 and res3["error_count"] == 3 and all("PIT-03" in e for e in res3["errors"]), f"PIT-03 must catch all 3 truncation patterns: {out}")

    p3_ok = lint_dir / "pit03_ok.py"
    p3_ok.write_text(
        "def build(tok, prompt, stderr):\n"
        "    ids = tok(prompt, truncation=False)\n"
        "    print(prompt[:80], stderr[:120])\n"
        "    return ids\n",
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "code_lint", str(p3_ok)])
    assert_eq(rc == 0, f"PIT-03 clean script should pass code_lint: {out}")

    # Verify ENGINEERING_PITFALLS.md exists (<=15 entries) & codex-auditor auto-mounts it in snapshot
    pitfalls_md = ROOT_DIR / "prompts" / "ENGINEERING_PITFALLS.md"
    assert_eq(pitfalls_md.is_file(), "ENGINEERING_PITFALLS.md must exist")
    pit_rows = [ln for ln in pitfalls_md.read_text(encoding="utf-8").splitlines() if ln.startswith("| `PIT-")]
    assert_eq(3 <= len(pit_rows) <= 15, f"ENGINEERING_PITFALLS.md must have 3..15 entries, got {len(pit_rows)}")

    src = (BRIDGE_DIR / "bin" / "codex-auditor").read_text(encoding="utf-8")
    ns: dict = {}
    exec(compile(src, str(BRIDGE_DIR / "bin" / "codex-auditor"), "exec"), ns)
    wls = ns["resolve_default_whitelists"](BRIDGE_DIR, [])
    assert_eq(any(w.name == "ENGINEERING_PITFALLS.md" for w in wls), "codex-auditor must auto-mount ENGINEERING_PITFALLS.md")
    prompt = ns["build_auditor_prompt"]("postcheck", "high", 1, "spec", None, [], [w.name for w in wls])
    assert_eq("_whitelist/ENGINEERING_PITFALLS.md" in prompt, "auditor prompt must reference _whitelist/ENGINEERING_PITFALLS.md")

    # Verify record-negative writes `revoked` column defaulting to false and revoke-negative updates in-place
    neg_tmp = tmp / "neg_bank"
    r_neg = tmp / "run_neg" / "pilot"
    _write_valid_route(r_neg, "neg_demo", "pilot", metrics_overrides={"kill_condition_triggered": True})
    rc_n, out_n, _ = run_cmd([
        sys.executable, str(ADVANCE), "record-negative", str(tmp / "run_neg"), str(r_neg),
        "--stage", "pilot", "--reason", "test negative", "--negatives-dir", str(neg_tmp),
    ])
    assert_eq(rc_n == 0 and '"revoked": "false"' in out_n, f"record-negative must default revoked=false: {out_n}")
    neg_id_recorded = json.loads(out_n)["negative_id"]
    idx_txt = (neg_tmp / "INDEX.md").read_text(encoding="utf-8")
    assert_eq("| revoked |" in idx_txt and "| `false` |" in idx_txt, f"INDEX.md must contain revoked column with false: {idx_txt}")
    rc_rev, out_rev, _ = run_cmd([
        sys.executable, str(ADVANCE), "revoke-negative", neg_id_recorded,
        "--reason", "PIT-01 rotary_emb bug", "--negatives-dir", str(neg_tmp),
    ])
    assert_eq(rc_rev == 0 and '"status": "REVOKED"' in out_rev, f"revoke-negative must succeed: {out_rev}")
    idx_after = (neg_tmp / "INDEX.md").read_text(encoding="utf-8")
    assert_eq(idx_after.count(f"| `{neg_id_recorded}` |") == 1 and "| `true` |" in idx_after, f"revoke-negative must update in-place without duplication: {idx_after}")
    print("PASS [13/20] code_lint (PIT-01..03), auditor pitfalls mount, and negatives `revoked` + `revoke-negative`")


def test_strategist_carbon_high_default() -> None:
    src = (BRIDGE_DIR / "bin" / "agy-strategist").read_text(encoding="utf-8")
    ns: dict = {}
    exec(compile(src, str(BRIDGE_DIR / "bin" / "agy-strategist"), "exec"), ns)
    assert_eq(ns["DEFAULT_MODEL"] == "gemini-4-carbon-high", f"expected carbon-high, got {ns['DEFAULT_MODEL']}")
    assert_eq(ns["DEFAULT_FALLBACK_MODEL"] == "gemini-4-carbon-medium", f"expected carbon-medium fallback, got {ns['DEFAULT_FALLBACK_MODEL']}")

    # Verify FMC v1.0 GPT-6.3 Astra Max defaults & Claude Code CLI gatekeeper defaults
    w_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "codex-worker").read_text(encoding="utf-8"), "codex-worker", "exec"), w_ns)
    assert_eq(w_ns["DEFAULT_MODEL"] == "gpt-6.3-astra", f"expected worker gpt-6.3-astra, got {w_ns['DEFAULT_MODEL']}")
    assert_eq(w_ns["DEFAULT_EFFORT"] == "max", f"expected worker max effort, got {w_ns['DEFAULT_EFFORT']}")

    a_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "codex-auditor").read_text(encoding="utf-8"), "codex-auditor", "exec"), a_ns)
    assert_eq(a_ns["DEFAULT_MODEL"] == "gpt-6.3-astra", f"expected auditor gpt-6.3-astra, got {a_ns['DEFAULT_MODEL']}")
    assert_eq(a_ns["DEFAULT_EFFORT"] == "max", f"expected auditor default effort max, got {a_ns['DEFAULT_EFFORT']}")
    assert_eq(
        a_ns["DEFAULT_EFFORT_BY_PHASE"] == {"precheck": "max", "kill_check": "max", "postcheck": "max"},
        f"unexpected auditor effort map: {a_ns.get('DEFAULT_EFFORT_BY_PHASE')}",
    )

    adv_txt = ADVANCE.read_text(encoding="utf-8")
    assert_eq(
        'p_dw.add_argument("--effort", default="max", choices=["low", "medium", "high", "xhigh", "max"])' in adv_txt,
        "advance_stage dispatch-worker must default --effort to max",
    )

    g_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "agy-gatekeeper").read_text(encoding="utf-8"), "agy-gatekeeper", "exec"), g_ns)
    assert_eq(g_ns["BACKEND_NAME"] == "claude-code-cli", f"expected claude-code-cli backend, got {g_ns.get('BACKEND_NAME')}")
    assert_eq(g_ns["DEFAULT_CLAUDE_BIN"] == "/opt/homebrew/bin/claude", f"unexpected DEFAULT_CLAUDE_BIN: {g_ns.get('DEFAULT_CLAUDE_BIN')}")
    assert_eq(g_ns["DEFAULT_MODEL"] == "claude-opus-5-6", f"expected gatekeeper claude-opus-5-6, got {g_ns['DEFAULT_MODEL']}")
    assert_eq(g_ns["DEFAULT_EFFORT"] == "high", f"expected gatekeeper effort high, got {g_ns.get('DEFAULT_EFFORT')}")
    assert_eq(g_ns["LOCK_FILENAME"] == ".claude_cli.lock", f"expected independent .claude_cli.lock, got {g_ns.get('LOCK_FILENAME')}")

    # Verify env overrides & CLI flag construction for pure read-only Claude CLI execution
    import os
    old_m = os.environ.get("CLAUDE_GATEKEEPER_MODEL")
    old_e = os.environ.get("CLAUDE_GATEKEEPER_EFFORT")
    try:
        os.environ["CLAUDE_GATEKEEPER_MODEL"] = "opus"
        os.environ["CLAUDE_GATEKEEPER_EFFORT"] = "low"
        m_env, e_env = g_ns["resolve_model_and_effort"](None, None)
        assert_eq((m_env, e_env) == ("opus", "low"), f"env override failed: {(m_env, e_env)}")
        m_cli, e_cli = g_ns["resolve_model_and_effort"]("claude-opus-5-6", "max")
        assert_eq((m_cli, e_cli) == ("claude-opus-5-6", "max"), f"cli override failed: {(m_cli, e_cli)}")
    finally:
        if old_m is None:
            os.environ.pop("CLAUDE_GATEKEEPER_MODEL", None)
        else:
            os.environ["CLAUDE_GATEKEEPER_MODEL"] = old_m
        if old_e is None:
            os.environ.pop("CLAUDE_GATEKEEPER_EFFORT", None)
        else:
            os.environ["CLAUDE_GATEKEEPER_EFFORT"] = old_e

    cmd = g_ns["build_claude_cmd"]("/opt/homebrew/bin/claude", "claude-opus-5-6", "high", '{"type":"object"}')
    for required_flag in ("-p", "--model", "--effort", "--output-format", "--json-schema", "--tools", "--disable-slash-commands", "--no-session-persistence", "--no-chrome", "--safe-mode"):
        assert_eq(required_flag in cmd, f"missing required Claude CLI flag `{required_flag}` in {cmd}")
    tools_idx = cmd.index("--tools")
    assert_eq(cmd[tools_idx + 1] == "", f"--tools must disable all tools with empty string: {cmd}")

    # Verify envelope extraction & local JSON Schema validation
    v_ok, err_ok = g_ns["extract_verdict_from_envelope"]({"type": "result", "subtype": "success", "is_error": False, "structured_output": {"decision": "PROCEED"}})
    assert_eq(err_ok is None and v_ok == {"decision": "PROCEED"}, f"structured_output extraction failed: {(v_ok, err_ok)}")
    v_fb, err_fb = g_ns["extract_verdict_from_envelope"]({"type": "result", "subtype": "success", "is_error": False, "result": '```json\n{"decision": "REVISE"}\n```'})
    assert_eq(err_fb is None and v_fb == {"decision": "REVISE"}, f"result fallback extraction failed: {(v_fb, err_fb)}")
    v_err, err_msg = g_ns["extract_verdict_from_envelope"]({"type": "result", "subtype": "error_during_execution", "is_error": True, "result": "boom"})
    assert_eq(v_err is None and err_msg is not None, "is_error=True must fail extraction")

    spec_schema = json.loads((BRIDGE_DIR / "schemas" / "opus_spec_review.schema.json").read_text(encoding="utf-8"))
    schema_errs = g_ns["validate_against_schema"]({"gate": "spec_fairness", "decision": "INVALID"}, spec_schema)
    assert_eq(len(schema_errs) > 0, "schema validator must catch missing fields and invalid enum")
    print("PASS [14/20] FMC v2.0 model defaults (Carbon-high + GPT-6.3 Astra Max worker/auditor + Claude Code CLI Opus 5.6 High gatekeeper)")


def test_stage1d_scoop_check_gate(tmp: Path) -> None:
    sc_dir = tmp / "scoop_cases"
    sc_dir.mkdir(parents=True)

    # 1. CLEAR (all LOW) passes
    clear_p = sc_dir / "clear.json"
    clear_p.write_text(json.dumps(_make_scoop_payload("demo_clear", verdict="CLEAR"), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(clear_p)])
    assert_eq(rc == 0 and "GUARD_PASS" in out, f"clean CLEAR scoop_check should pass: {out}")

    # 2. Not too tight (HotFold fixture): MEDIUM (incl. self_overlap) + DIFFERENTIATE with DELETE/NARROW passes;
    #    same fixture with SCOOPED_KILL fails even with --allow-killed (false-kill guard);
    #    same fixture with CLEAR or empty differentiation_plan fails.
    hotfold_collisions = [
        {
            "module": "M1",
            "title": "AdaShadow: Latency-Aware On-Device Adaptation",
            "venue_or_arxiv": "SenSys'24",
            "overlap_mechanism": "Per-sample sparse depth routing under latency budget overlaps with initial 2-tier depth routing.",
            "severity": "MEDIUM",
            "self_overlap": True,
        },
        {
            "module": "combined_system",
            "title": "Qin et al. On-Device LLM Personalization",
            "venue_or_arxiv": "DAC'24",
            "overlap_mechanism": "Buffer-based on-device LLM personalization under a different non-hotfix objective.",
            "severity": "MEDIUM",
            "self_overlap": False,
        },
    ]
    hotfold_plan = [
        {
            "module": "M1",
            "against": "AdaShadow: Latency-Aware On-Device Adaptation",
            "action": "DELETE",
            "delta": "Delete per-sample depth routing completely; use one offline-swept static suffix per model with zero runtime routing.",
        },
        {
            "module": "combined_system",
            "against": "Qin et al. On-Device LLM Personalization",
            "action": "NARROW",
            "delta": "Restrict strictly to 15-30s post-update silent semantic drift hot-fix with exact gold-prefix divergence and Q4_1 folding.",
        },
    ]
    hf_ok = sc_dir / "hotfold_ok.json"
    hf_ok.write_text(
        json.dumps(_make_scoop_payload("HotFold", verdict="DIFFERENTIATE", module_collisions=hotfold_collisions, differentiation_plan=hotfold_plan), indent=2),
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(hf_ok)])
    assert_eq(rc == 0 and "GUARD_PASS" in out, f"HotFold DIFFERENTIATE with concrete plan must pass: {out}")

    hf_noplan = sc_dir / "hotfold_noplan.json"
    hf_noplan.write_text(
        json.dumps(_make_scoop_payload("HotFold", verdict="DIFFERENTIATE", module_collisions=hotfold_collisions, differentiation_plan=[]), indent=2),
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(hf_noplan)])
    assert_eq(rc == 1 and "differentiation_plan" in out, f"DIFFERENTIATE without plan must fail: {out}")

    hf_clear = sc_dir / "hotfold_clear.json"
    hf_clear.write_text(
        json.dumps(_make_scoop_payload("HotFold", verdict="CLEAR", module_collisions=hotfold_collisions), indent=2),
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(hf_clear)])
    assert_eq(rc == 1 and "requires 'DIFFERENTIATE'" in out, f"MEDIUM collision cannot be CLEAR: {out}")

    hf_false_kill = sc_dir / "hotfold_false_kill.json"
    hf_false_kill.write_text(
        json.dumps(_make_scoop_payload("HotFold", verdict="SCOOPED_KILL", module_collisions=hotfold_collisions), indent=2),
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", "--allow-killed", str(hf_false_kill)])
    assert_eq(rc == 1 and "false-kill guard" in out, f"MEDIUM-only fixture must reject SCOOPED_KILL: {out}")

    # 3. No killing on a standard substrate (QLoRA not in checked_modules) -> FAIL
    sub_p = sc_dir / "substrate_bad.json"
    sub_cols = list(hotfold_collisions) + [{
        "module": "QLoRA",
        "title": "QLoRA: Efficient Finetuning of Quantized LLMs",
        "venue_or_arxiv": "NeurIPS'23",
        "overlap_mechanism": "Uses 4-bit quantized base weights with low-rank adaptation adapters during fine-tuning.",
        "severity": "HIGH",
        "self_overlap": False,
    }]
    sub_p.write_text(
        json.dumps(_make_scoop_payload("HotFold", verdict="DIFFERENTIATE", module_collisions=sub_cols, differentiation_plan=hotfold_plan), indent=2),
        encoding="utf-8",
    )
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(sub_p)])
    assert_eq(rc == 1 and "unknown module 'QLoRA'" in out, f"substrate target QLoRA must fail: {out}")

    # 4. Partial HIGH (1 of 2 core modules HIGH): CLEAR -> FAIL, REFRAME -> FAIL, DELETE -> PASS
    two_mods = [
        {"id": "M1", "mechanism": "Offline QLoRA tool-schema internalization stripping prompt catalogs"},
        {"id": "M2", "mechanism": "Zero-dW shared-prefix trie Q4_1 scale-zero folding within 4 GiB VRAM"},
    ]
    three_q = [
        "QLoRA tool schema internalization small language models",
        "fused native Q4_1 scale zero adaptation shared prefix trie",
        "on-device tool calling adaptation latency memory constrained edge",
    ]
    partial_high_cols = [
        {
            "module": "M1",
            "title": "Internalizing Tool Knowledge in Small Language Models via QLoRA Fine-Tuning",
            "venue_or_arxiv": "arXiv:2605.17774",
            "overlap_mechanism": "Directly fine-tunes 4B Qwen with QLoRA on 1.7K traces to strip tool schemas from prompts.",
            "severity": "HIGH",
            "self_overlap": False,
        },
        {
            "module": "M2",
            "title": "PEQA: Parameter-Efficient and Quantization-Aware Adaptation",
            "venue_or_arxiv": "NeurIPS'23",
            "overlap_mechanism": "Trains quantization scales offline without fused zero-dW memory-lean trie execution.",
            "severity": "LOW",
            "self_overlap": False,
        },
        {
            "module": "combined_system",
            "title": "RunFerence: On-device Agent Runtime",
            "venue_or_arxiv": "MobiCom'26",
            "overlap_mechanism": "Inference-time context optimization without weight adaptation.",
            "severity": "LOW",
            "self_overlap": True,
        },
    ]
    ph_reframe = sc_dir / "partial_high_reframe.json"
    ph_reframe.write_text(json.dumps(_make_scoop_payload(
        "PartialHigh", verdict="DIFFERENTIATE", checked_modules=two_mods, queries_run=three_q,
        module_collisions=partial_high_cols,
        differentiation_plan=[{
            "module": "M1",
            "against": "Internalizing Tool Knowledge in Small Language Models via QLoRA Fine-Tuning",
            "action": "REFRAME",
            "delta": "Reframe the same QLoRA schema stripping under a slightly different edge narrative.",
        }],
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(ph_reframe)])
    assert_eq(rc == 1 and "requires action DELETE or NARROW" in out, f"HIGH with REFRAME only must fail: {out}")

    ph_delete = sc_dir / "partial_high_delete.json"
    ph_delete.write_text(json.dumps(_make_scoop_payload(
        "PartialHigh", verdict="DIFFERENTIATE", checked_modules=two_mods, queries_run=three_q,
        module_collisions=partial_high_cols,
        differentiation_plan=[{
            "module": "M1",
            "against": "Internalizing Tool Knowledge in Small Language Models via QLoRA Fine-Tuning",
            "action": "DELETE",
            "delta": "Delete M1 QLoRA schema compilation completely and fall back to standalone M2 TrieFold engine.",
        }],
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(ph_delete)])
    assert_eq(rc == 0 and "GUARD_PASS" in out, f"partial HIGH with DELETE action must pass: {out}")

    # 5. Anti-rubber-stamp checks: missing NN, missing own_bib, too few queries, TBD citation on HIGH
    no_nn = sc_dir / "no_nn.json"
    no_nn.write_text(json.dumps(_make_scoop_payload(
        "NoNN", verdict="CLEAR", module_collisions=[partial_high_cols[2]],  # missing M1
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(no_nn)])
    assert_eq(rc == 1 and "missing nearest-neighbour" in out, f"missing nearest-neighbour must fail: {out}")

    no_bib = sc_dir / "no_bib.json"
    no_bib.write_text(json.dumps(_make_scoop_payload(
        "NoBib", verdict="CLEAR", sources_checked=["arxiv", "scholar_web"],
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(no_bib)])
    assert_eq(rc == 1 and "own_bib" in out, f"missing own_bib must fail: {out}")

    few_q = sc_dir / "few_q.json"
    few_q.write_text(json.dumps(_make_scoop_payload(
        "FewQ", verdict="CLEAR", queries_run=["only one valid query here"],
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(few_q)])
    assert_eq(rc == 1 and "queries_run" in out, f"fewer than len(checked_modules)+1 queries must fail: {out}")

    tbd_high = sc_dir / "tbd_high.json"
    bad_cols = [dict(c) for c in partial_high_cols]
    bad_cols[0]["venue_or_arxiv"] = "TBD"
    tbd_high.write_text(json.dumps(_make_scoop_payload(
        "TbdHigh", verdict="DIFFERENTIATE", checked_modules=two_mods, queries_run=three_q,
        module_collisions=bad_cols,
        differentiation_plan=[{
            "module": "M1",
            "against": bad_cols[0]["title"],
            "action": "DELETE",
            "delta": "Delete M1 completely and keep only the distinct M2 folding kernel.",
        }],
    ), indent=2), encoding="utf-8")
    rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(tbd_high)])
    assert_eq(rc == 1 and "verifiable citation" in out, f"HIGH with TBD citation must fail: {out}")

    # 6. Tight enough (DraftABI fixture): M1 HIGH + M2 HIGH + combined FATAL -> CLEAR/DIFFERENTIATE fail;
    #    SCOOPED_KILL passes --allow-killed, fails default guard, and blocks dispatch-worker even with --allow-skip-scoop-check!
    draftabi_cols = [
        partial_high_cols[0],
        {
            "module": "M2",
            "title": "ToolSpec: Accelerating Tool Calling via Schema-Aware and Retrieval-Augmented Speculative Decoding",
            "venue_or_arxiv": "EMNLP'26 (arXiv:2604.13519)",
            "overlap_mechanism": "Compiles tool schemas into an FSM with historical retrieval datastore and draft tree parallel lossless verification.",
            "severity": "HIGH",
            "self_overlap": False,
        },
        {
            "module": "combined_system",
            "title": "Agent-X: Full Pipeline Acceleration of On-device AI Agents",
            "venue_or_arxiv": "MobiSys'26 (arXiv:2605.10380)",
            "overlap_mechanism": "Published full-pipeline offline prefill elimination plus KB-scale zero-draft-LLM lossless speculative decode for mobile tool agents.",
            "severity": "FATAL",
            "self_overlap": False,
        },
    ]
    run_da = tmp / "run_draftabi"
    p0_da = run_da / "pilot" / "phase0"
    _write_valid_route(p0_da, "run_draftabi", "pilot_phase0")
    (run_da / "stage1c_seed.json").write_text(json.dumps({"idea_id": "C-07"}), encoding="utf-8")
    da_path = run_da / "scoop_check.json"

    for bad_v in ("CLEAR", "DIFFERENTIATE"):
        da_path.write_text(json.dumps(_make_scoop_payload(
            "run_draftabi", candidate_id="C-07", verdict=bad_v, checked_modules=two_mods,
            queries_run=three_q, module_collisions=draftabi_cols,
        ), indent=2), encoding="utf-8")
        rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", "--allow-killed", str(da_path)])
        assert_eq(rc == 1 and "must be 'SCOOPED_KILL'" in out, f"DraftABI FATAL with {bad_v} must fail: {out}")

    da_path.write_text(json.dumps(_make_scoop_payload(
        "run_draftabi", candidate_id="C-07", verdict="SCOOPED_KILL", checked_modules=two_mods,
        queries_run=three_q, module_collisions=draftabi_cols,
    ), indent=2), encoding="utf-8")
    rc_rec, out_rec, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", "--allow-killed", str(da_path)])
    assert_eq(rc_rec == 0 and '"schema_valid": true' in out_rec, f"DraftABI SCOOPED_KILL should validate with --allow-killed: {out_rec}")
    rc_blk, out_blk, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(da_path)])
    assert_eq(rc_blk == 1 and "BLOCKED_SCOOPED_KILL" in out_blk, f"DraftABI SCOOPED_KILL must block default guard: {out_blk}")

    rc_dw_k, out_dw_k, _ = run_cmd([
        sys.executable, str(ADVANCE), "dispatch-worker", str(p0_da), "--allow-skip-scoop-check", "--dry-run",
    ])
    assert_eq(rc_dw_k == 1 and "BLOCKED_SCOOPED_KILL" in out_dw_k, f"SCOOPED_KILL must block dispatch even with --allow-skip-scoop-check: {out_dw_k}")

    # 7. Dispatch gate: missing -> BLOCKED_MISSING_SCOOP_CHECK; skip flag -> PASS; invalid + skip -> BLOCKED_SCOOP_INVALID;
    #    stale (>30d) -> BLOCKED_SCOOP_STALE; newer coupling_design -> round2 BLOCKED_SCOOP_STALE_M2;
    #    candidate_id mismatch -> BLOCKED_SCOOP_INVALID.
    run_new = tmp / "run_stage1d"
    p0_new = run_new / "pilot" / "phase0"
    r2_new = run_new / "round2" / "coupled_m1_m2"
    _write_valid_route(p0_new, "run_stage1d", "pilot_phase0")
    _write_valid_route(r2_new, "run_stage1d", "coupled_m1_m2")
    (run_new / "STATE.md").write_text("# State\n- [ ] Stage 1D scoop_check.json (verdict: ____)\n", encoding="utf-8")

    rc_miss, out_miss, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(p0_new), "--dry-run"])
    assert_eq(rc_miss == 1 and "BLOCKED_MISSING_SCOOP_CHECK" in out_miss, f"missing scoop_check on phase0 must block: {out_miss}")

    rc_skip, out_skip, _ = run_cmd([
        sys.executable, str(ADVANCE), "dispatch-worker", str(p0_new), "--allow-skip-scoop-check", "--dry-run",
    ])
    assert_eq(rc_skip == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_skip, f"--allow-skip-scoop-check should pass when absent: {out_skip}")

    # Invalid file present + skip flag -> still blocked!
    (run_new / "scoop_check.json").write_text(json.dumps({"schema": "scoop_check/v1", "verdict": "CLEAR"}), encoding="utf-8")
    rc_inv, out_inv, _ = run_cmd([
        sys.executable, str(ADVANCE), "dispatch-worker", str(p0_new), "--allow-skip-scoop-check", "--dry-run",
    ])
    assert_eq(rc_inv == 1 and "BLOCKED_SCOOP_INVALID" in out_inv, f"invalid scoop_check must still block with skip flag: {out_inv}")

    # Stale (>30 days) on phase0 -> BLOCKED_SCOOP_STALE
    old_ts = (datetime.now(timezone.utc) - timedelta(days=35)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    (run_new / "scoop_check.json").write_text(
        json.dumps(_make_scoop_payload("run_stage1d", verdict="CLEAR", checked_utc=old_ts), indent=2),
        encoding="utf-8",
    )
    rc_st, out_st, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(p0_new), "--dry-run"])
    assert_eq(rc_st == 1 and "BLOCKED_SCOOP_STALE" in out_st, f">30d scoop_check must block phase0: {out_st}")

    # Fresh scoop_check passes phase0, then newer coupling_design ledger entry blocks round2 with BLOCKED_SCOOP_STALE_M2
    t_scoop = (datetime.now(timezone.utc) - timedelta(minutes=10)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    t_m2 = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    (run_new / "scoop_check.json").write_text(
        json.dumps(_make_scoop_payload("run_stage1d", verdict="CLEAR", checked_utc=t_scoop), indent=2),
        encoding="utf-8",
    )
    rc_ok_p0, out_ok_p0, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(p0_new), "--dry-run"])
    assert_eq(rc_ok_p0 == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_ok_p0, f"fresh valid scoop_check should pass phase0: {out_ok_p0}")

    (run_new / ".bridge").mkdir(parents=True, exist_ok=True)
    (run_new / ".bridge" / "call_ledger.jsonl").write_text(
        json.dumps({"tool": "agy-strategist", "task_type": "coupling_design", "status": "ok", "timestamp_utc": t_m2}) + "\n",
        encoding="utf-8",
    )
    rc_m2, out_m2, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r2_new), "--dry-run"])
    assert_eq(rc_m2 == 1 and "BLOCKED_SCOOP_STALE_M2" in out_m2, f"newer coupling_design must block round2: {out_m2}")

    # Updating scoop_check.json after coupling_design unblocks round2
    t_refresh = (datetime.now(timezone.utc) + timedelta(seconds=5)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    (run_new / "scoop_check.json").write_text(
        json.dumps(_make_scoop_payload("run_stage1d", verdict="CLEAR", checked_utc=t_refresh), indent=2),
        encoding="utf-8",
    )
    rc_m2_ok, out_m2_ok, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r2_new), "--dry-run"])
    assert_eq(rc_m2_ok == 0 and "DISPATCH_APPROVED_DRY_RUN" in out_m2_ok, f"refreshed scoop_check should unblock round2: {out_m2_ok}")

    # candidate_id mismatch against stage1c_seed.json & hype-word lint in summary -> FAIL
    (run_new / "stage1c_seed.json").write_text(json.dumps({"idea_id": "C-99"}), encoding="utf-8")
    rc_cid, out_cid, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(run_new / "scoop_check.json")])
    assert_eq(rc_cid == 1 and "candidate_id" in out_cid, f"candidate_id mismatch must fail: {out_cid}")

    hype_sc = sc_dir / "hype_scoop.json"
    hype_sc.write_text(
        json.dumps(_make_scoop_payload("HypeDemo", verdict="CLEAR", summary="Our design 碾压 all baselines by +30%!"), indent=2),
        encoding="utf-8",
    )
    rc_hs, out_hs, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(hype_sc)])
    assert_eq(rc_hs == 1 and "hype-word lint" in out_hs, f"hype summary must fail: {out_hs}")

    # New run with Stage 1D STATE.md marker missing scoop_check.json blocks even round1; legacy round1 (Test 5) remains unblocked
    run_r1_new = tmp / "run_r1_new"
    r1_dir = run_r1_new / "round1" / "route_1"
    _write_valid_route(r1_dir, "run_r1_new", "route_1")
    (run_r1_new / "STATE.md").write_text("# State\n- [ ] Stage 1D scoop_check.json (verdict: ____)\n", encoding="utf-8")
    rc_r1m, out_r1m, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r1_dir), "--dry-run"])
    assert_eq(rc_r1m == 1 and "BLOCKED_MISSING_SCOOP_CHECK" in out_r1m, f"new run round1 missing scoop_check must block: {out_r1m}")

    # Future checked_utc in scoop_check -> FAIL
    fut_ts = (datetime.now(timezone.utc) + timedelta(days=2)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    fut_sc = sc_dir / "future_scoop.json"
    fut_sc.write_text(json.dumps(_make_scoop_payload("FutureDemo", verdict="CLEAR", checked_utc=fut_ts), indent=2), encoding="utf-8")
    rc_ft, out_ft, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(fut_sc)])
    assert_eq(rc_ft == 1 and "BLOCKED_SCOOP_FUTURE_TIMESTAMP" in out_ft, f"future timestamp must fail: {out_ft}")

    print("PASS [15/20] Stage 1D scoop_check guard & dispatch-worker gate (calibration, anti-rubber-stamp, future-ts, M2 staleness)")


def test_verified_papers_dedup_and_registration(tmp: Path) -> None:
    real_ledger = ROOT_DIR / "VERIFIED_PAPERS.md"
    assert_eq(real_ledger.is_file(), "auto-research/VERIFIED_PAPERS.md must exist")
    real_sha_before = sha256_file(real_ledger)

    fmod = load_module(FETCHER, "fetcher_dedup_mod")
    ledger_all = fmod.load_verified_ledger(real_ledger, scope="all")
    ledger_gpu = fmod.load_verified_ledger(real_ledger, scope="gpu_only")
    assert_eq(ledger_all["row_count"] >= 50, f"expected >=50 verified/screened papers in ledger, got {ledger_all['row_count']}")
    assert_eq(30 <= ledger_gpu["row_count"] < ledger_all["row_count"], f"expected gpu_only subset < all: {ledger_gpu['row_count']} vs {ledger_all['row_count']}")

    candidates = [
        {
            "title": "Different Title Variant",
            "url": "http://arxiv.org/abs/2510.18866v9",  # LightMem (version suffix stripped)
            "github_repos": [],
        },
        {
            "title": "Renamed Repo Hit",
            "url": "http://arxiv.org/abs/2699.00001v1",
            "github_repos": ["https://github.com/ZJUNLP/lightmem.git"],  # Case-insensitive + .git
        },
        {
            "title": "M+ Extending MemoryLLM with Scalable Long Term Memory",  # Punctuation-normalized title match
            "url": "http://arxiv.org/abs/2699.00002v1",
            "github_repos": [],
        },
        {
            "title": "HeLa-Mem: Hebbian Learning and Associative Memory for LLM Agents",  # Stage 1C screened only
            "url": "http://arxiv.org/abs/2604.16839v2",
            "github_repos": ["https://github.com/ReinerBRO/HeLa-Mem"],
        },
        {
            "title": "T3: Unrelated Brand-New Mobile Hardware Accelerator",  # Must NOT false-positive on short acronym
            "url": "http://arxiv.org/abs/2612.99999v1",
            "github_repos": ["https://github.com/brand-new-org/brand-new-repo"],
        },
    ]

    kept_all, excl_all = fmod.filter_verified_papers(candidates, ledger_all)
    assert_eq(len(kept_all) == 1 and kept_all[0]["url"].endswith("2612.99999v1"), f"scope=all should keep only unseen paper, got {kept_all}")
    assert_eq(len(excl_all) == 4, f"scope=all should exclude 4 papers, got {len(excl_all)}")

    kept_gpu, excl_gpu = fmod.filter_verified_papers(candidates, ledger_gpu)
    assert_eq(len(kept_gpu) == 2, f"scope=gpu_only should keep unseen + stage1c_screened paper, got {len(kept_gpu)}")
    assert_eq(any("2604.16839" in x["url"] for x in kept_gpu), "gpu_only must not exclude stage1c_screened paper")

    # Verify CLI --dry-run wires default ledger and --no-exclude-ledger disables it
    rc_dr, out_dr, _ = run_cmd([sys.executable, str(FETCHER), "--dry-run"])
    assert_eq(rc_dr == 0 and json.loads(out_dr)["verified_ledger_entries"] >= 50, f"dry-run must load default ledger: {out_dr}")
    rc_no, out_no, _ = run_cmd([sys.executable, str(FETCHER), "--dry-run", "--no-exclude-ledger"])
    assert_eq(rc_no == 0 and json.loads(out_no)["verified_ledger_entries"] == 0, f"--no-exclude-ledger must disable exclusion: {out_no}")

    # Test init_idea_run.py idempotent registration & Section 2->1 promotion in isolated tmp dir
    iso_root = tmp / "iso_verified_root"
    iso_runs = iso_root / "runs"
    iso_ledger = iso_root / "VERIFIED_PAPERS.md"
    iso_ledger.parent.mkdir(parents=True, exist_ok=True)
    iso_ledger.write_text(
        "# Test Ledger\n\n"
        "## 1. Stage 2+ (`stage2_gpu_verified`)\n\n"
        "| Paper | Venue | arXiv ID | GitHub Repo | Stage | Runs / Batch | Outcome / Notes |\n"
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n\n"
        "## 2. Stage 1C (`stage1c_screened`)\n\n"
        "| Paper | Venue | arXiv ID | GitHub Repo | Stage | Runs / Batch | Outcome / Notes |\n"
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
        "| Screened Seed Paper For Mobile Agents | ICLR 2026 | `2610.77777` | `lab/screened-seed` | `stage1c_screened` | `batch_demo` | Stage 1C screened |\n",
        encoding="utf-8",
    )

    rc_i1, out_i1, err_i1 = run_cmd([
        sys.executable, str(INIT_RUN), "run_alpha", "--title", "Alpha", "--track", "MobiCom",
        "--source-paper", "Novel Edge System Paper (MobiCom 2026, arXiv:2612.88888, https://github.com/org/novel-edge)",
        "--runs-dir", str(iso_runs),
    ])
    assert_eq(rc_i1 == 0 and "Verified papers ledger (added)" in out_i1, f"init run 1 should add paper: {out_i1} {err_i1}")

    # Second run on same source paper must update same row idempotently (no duplicate)
    rc_i2, out_i2, err_i2 = run_cmd([
        sys.executable, str(INIT_RUN), "run_beta", "--title", "Beta", "--track", "MobiCom",
        "--source-paper", "Novel Edge System Paper (MobiCom 2026, arXiv:2612.88888v2)",
        "--runs-dir", str(iso_runs),
    ])
    assert_eq(rc_i2 == 0 and "Verified papers ledger (updated)" in out_i2, f"init run 2 should update idempotently: {out_i2} {err_i2}")
    iso_txt = iso_ledger.read_text(encoding="utf-8")
    assert_eq(iso_txt.count("2612.88888") == 1, f"duplicate row created for 2612.88888:\n{iso_txt}")
    assert_eq("`run_alpha`, `run_beta`" in iso_txt, f"both runs must appear on same row:\n{iso_txt}")

    # Third run promotes Section 2 screened paper into Section 1 stage2_gpu_verified
    rc_i3, out_i3, err_i3 = run_cmd([
        sys.executable, str(INIT_RUN), "run_gamma", "--title", "Gamma", "--track", "MobiCom",
        "--source-arxiv", "2610.77777",
        "--runs-dir", str(iso_runs),
    ])
    assert_eq(rc_i3 == 0 and "Verified papers ledger (updated)" in out_i3, f"init run 3 should promote screened paper: {out_i3} {err_i3}")
    iso_loaded_gpu = fmod.load_verified_ledger(iso_ledger, scope="gpu_only")
    assert_eq("2610.77777" in iso_loaded_gpu["arxiv_ids"] and "2612.88888" in iso_loaded_gpu["arxiv_ids"], f"both papers must now be gpu_only verified: {iso_loaded_gpu}")

    # Ensure zero mutation to real repo VERIFIED_PAPERS.md
    assert_eq(sha256_file(real_ledger) == real_sha_before, "real VERIFIED_PAPERS.md must remain untouched by self tests!")
    print("PASS [16/20] VERIFIED_PAPERS.md dedup (arXiv/GitHub/title, scope=all|gpu_only) & idempotent init registration")


def test_macro_first_and_minimal_design_gates(tmp: Path) -> None:
    # 1. Load agy-gatekeeper enforce_consistency directly
    gk_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "agy-gatekeeper").read_text(encoding="utf-8"), "agy-gatekeeper", "exec"), gk_ns)
    enforce = gk_ns["enforce_consistency"]

    base_item = {
        "idea_id": "X1",
        "plain_language_core": "Compact per-app state index for mobile agent memory.",
        "codebook_v3_engine": "MECH",
        "phd_scope_fit": "core_memory_management",
        "problem_significance_ok": True,
        "problem_significance_assessment": "Solves real mobile RAM/storage bloat across multi-app agent histories.",
        "minimal_effective_design_ok": True,
        "minimal_design_assessment": "Single minimal index mapped 1-to-1 to cross-app isolation challenge.",
        "simple_adaptation_rebuttal_ok": True,
        "simple_adaptation_baseline": "Flat SQLite FTS5 keyword index over prior agent logs",
        "mobile_design_space_ok": True,
        "design_space_assessment": "Rich co-design between index structure and bounded KV eviction.",
        "deleted_claim_loss": "Cross-app isolation and sub-100ms recall collapse.",
        "distinguishing_control": "Flat LRU eviction with SQLite keyword search.",
        "passes_deletion_test": True,
        "heuristic_or_routine_flag": False,
        "deadliest_trivial_baseline": "Flat LRU + keyword search at equal bytes",
        "verifiability": "gpu_proxy_ok",
        "first_falsifiable_observation": "Measure recall and peak RAM on multi-app agent traces.",
        "recommended_track": "MobiCom",
        "verdict": "KEEP_TOP_CANDIDATE",
        "reason": "Strong minimal design.",
    }

    # 1a. Contrived problem (problem_significance_ok=False) -> force KILL_CROWDED_OR_WEAK
    v_prob, fixed = enforce(
        {"gate": "stage1c_screen", "decision": "PROCEED", "screened_ideas": [{**base_item, "problem_significance_ok": False}]},
        "stage1c_screen",
        "server_gpu_only",
    )
    assert_eq(fixed and v_prob["screened_ideas"][0]["verdict"] == "KILL_CROWDED_OR_WEAK", f"contrived problem must be killed: {v_prob}")

    # 1b. Over-engineered / simpler alternative exists (minimal_effective_design_ok=False) -> force KILL_CROWDED_OR_WEAK
    v_min, fixed = enforce(
        {"gate": "stage1c_screen", "decision": "PROCEED", "screened_ideas": [{**base_item, "minimal_effective_design_ok": False}]},
        "stage1c_screen",
        "server_gpu_only",
    )
    assert_eq(fixed and v_min["screened_ideas"][0]["verdict"] == "KILL_CROWDED_OR_WEAK", f"non-minimal design must be killed: {v_min}")

    # 1c. Simple adaptation not ruled out on paper -> CANNOT stay KEEP_TOP_CANDIDATE; downgraded to KEEP_QUICK_FALSIFY_30M when baseline named
    v_ad, fixed = enforce(
        {"gate": "stage1c_screen", "decision": "PROCEED", "screened_ideas": [{**base_item, "simple_adaptation_rebuttal_ok": False}]},
        "stage1c_screen",
        "server_gpu_only",
    )
    assert_eq(fixed and v_ad["screened_ideas"][0]["verdict"] == "KEEP_QUICK_FALSIFY_30M", f"unrebutted simple adaptation must downgrade to 30m falsify: {v_ad}")

    # 1d. r1_to_r2 / final_triage macro_paper_quality_check failure mechanically blocks PROCEED even if passes_method_bar=True
    r2_v, fixed_r2 = enforce(
        {
            "gate": "r1_to_r2",
            "decision": "PROCEED",
            "recommended_track": "MobiCom",
            "target_tier": "MobiCom_Level",
            "macro_paper_quality_check": {
                "problem_meaningful_important_practical": True,
                "minimal_effective_design": False,
                "related_work_simple_adaptation_ruled_out": True,
                "track_metric_fit": True,
                "simpler_intuitive_alternative": "Simple sliding-window filter with 1 threshold",
                "over_engineering_flags": ["M2 auxiliary router unnecessary"],
                "macro_verdict_summary": "Over-engineered despite clean ablations.",
            },
            "academic_bar_check": {"passes_method_bar": True},
        },
        "r1_to_r2",
        "server_and_jetson",
    )
    assert_eq(
        fixed_r2 and r2_v["decision"] == "REVISE" and r2_v["academic_bar_check"]["passes_method_bar"] is False,
        f"macro failure must block r1_to_r2 PROCEED: {r2_v}",
    )

    ft_v, fixed_ft = enforce(
        {
            "gate": "final_triage",
            "decision": "PROCEED",
            "recommended_track": "UbiComp",
            "target_tier": "UbiComp_Level",
            "macro_paper_quality_check": {
                "problem_meaningful_important_practical": False,
                "minimal_effective_design": True,
                "related_work_simple_adaptation_ruled_out": True,
                "track_metric_fit": True,
                "simpler_intuitive_alternative": "None",
                "over_engineering_flags": [],
                "macro_verdict_summary": "Problem is artificial.",
            },
            "academic_bar_check": {"passes_method_bar": True},
        },
        "final_triage",
        "server_and_jetson",
    )
    assert_eq(
        fixed_ft and ft_v["decision"] == "DISCARD" and ft_v["target_tier"] == "Discard",
        f"artificial problem at final_triage must force DISCARD: {ft_v}",
    )

    # 2. check_run_guards --mode stage1c blocks macro failures & allows KEEP_QUICK_FALSIFY_30M with concrete simple_adaptation_baseline
    s1c_dir = tmp / "macro_s1c"
    s1c_dir.mkdir(parents=True)
    bad_s1c = s1c_dir / "bad_macro.json"
    bad_s1c.write_text(json.dumps({
        "gate": "stage1c_screen",
        "decision": "PROCEED",
        "summary": "test",
        "screened_ideas": [
            {**base_item, "idea_id": "BAD_MIN", "minimal_effective_design_ok": False},
            {**base_item, "idea_id": "BAD_ADAPT", "simple_adaptation_rebuttal_ok": False, "verdict": "KEEP_TOP_CANDIDATE"},
        ],
        "recommended_for_pilot": ["BAD_MIN", "BAD_ADAPT"],
        "deferred_not_server_verifiable": [],
        "killed_as_heuristic_or_jargon": [],
        "killed_as_crowded_or_weak": [],
        "checked_artifacts": [],
    }), encoding="utf-8")
    rc_bm, out_bm, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(bad_s1c)])
    assert_eq(
        rc_bm == 1 and "minimal effective design" in out_bm and "simple adaptation not ruled out" in out_bm,
        f"stage1c guard must block both macro violations: {out_bm}",
    )

    ok_30m = s1c_dir / "ok_30m.json"
    ok_30m.write_text(json.dumps({
        "gate": "stage1c_screen",
        "decision": "PROCEED",
        "summary": "test",
        "screened_ideas": [
            {**base_item, "idea_id": "TEST_30M", "simple_adaptation_rebuttal_ok": False, "verdict": "KEEP_QUICK_FALSIFY_30M"},
        ],
        "recommended_for_pilot": ["TEST_30M"],
        "deferred_not_server_verifiable": [],
        "killed_as_heuristic_or_jargon": [],
        "killed_as_crowded_or_weak": [],
        "checked_artifacts": [],
    }), encoding="utf-8")
    rc_30m, out_30m, _ = run_cmd([sys.executable, str(GUARD), "--mode", "stage1c", str(ok_30m), "--idea-id", "TEST_30M"])
    assert_eq(rc_30m == 0 and "GUARD_PASS" in out_30m, f"30m falsify with explicit simple_adaptation_baseline must pass: {out_30m}")

    # Verify init_idea_run.py propagates simple_adaptation_baseline into STATE.md and pilot/task_spec.md
    rc_init, out_init, err_init = run_cmd([
        sys.executable, str(INIT_RUN), "run_macro_30m", "--title", "Macro30m", "--track", "MobiCom",
        "--stage1c-json", str(ok_30m), "--candidate-id", "TEST_30M", "--runs-dir", str(s1c_dir / "runs"),
    ])
    assert_eq(rc_init == 0, f"init_idea_run failed: {out_init} {err_init}")
    pspec = (s1c_dir / "runs" / "run_macro_30m" / "pilot" / "task_spec.md").read_text(encoding="utf-8")
    assert_eq("Flat SQLite FTS5 keyword index over prior agent logs" in pspec, "simple_adaptation_baseline not injected into pilot/task_spec.md!")

    # 3. check_run_guards --mode scoop_check validates simple_adaptation_barriers when present
    sc_bad = s1c_dir / "sc_bad_adapt.json"
    p_bad = _make_scoop_payload("MacroScoop", verdict="CLEAR")
    p_bad["simple_adaptation_barriers"] = [{"prior_work": "LESS", "naive_adaptation": "short", "why_adaptation_fails": "too short"}]
    sc_bad.write_text(json.dumps(p_bad, indent=2), encoding="utf-8")
    rc_sb, out_sb, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(sc_bad)])
    assert_eq(rc_sb == 1 and "simple_adaptation_barriers" in out_sb, f"short simple_adaptation_barriers must fail: {out_sb}")

    sc_ok = s1c_dir / "sc_ok_adapt.json"
    p_ok = _make_scoop_payload("MacroScoop", verdict="CLEAR")
    p_ok["simple_adaptation_barriers"] = [{
        "prior_work": "LESS (ICML'24)",
        "naive_adaptation": "Run LESS with smaller LoRA rank r=4 on mobile buffer",
        "why_adaptation_fails": "Even at rank 4, LESS requires warmup training and full backward gradient projections exceeding the 4 GiB mobile RAM budget by 3.2x.",
    }]
    sc_ok.write_text(json.dumps(p_ok, indent=2), encoding="utf-8")
    rc_so, out_so, _ = run_cmd([sys.executable, str(GUARD), "--mode", "scoop_check", str(sc_ok)])
    assert_eq(rc_so == 0 and '"simple_adaptation_barriers_count": 1' in out_so, f"valid simple_adaptation_barriers must pass: {out_so}")
    print("PASS [17/20] Macro-First & Minimal Effective Design gates (Stage 1C, scoop_check, r1_to_r2/final_triage, init propagation)")


def test_real_counterexamples_guards(tmp: Path) -> None:
    """Real empirical counterexamples from December runs verified by Codex 6.3 Max & Claude Opus 5.6."""
    # 1. MEM1 INVALID_RUN, ReasoningBank INSUFFICIENT_EVIDENCE, FluxMem decision_valid=False
    base_run = tmp / "ce_run"
    base_run.mkdir(parents=True, exist_ok=True)
    (base_run / "STATE.md").write_text("# State\n- **Target Track**: `MobiCom`\n", encoding="utf-8")

    for label, ov in (
        ("mem1_invalid", {"status": "INVALID_RUN"}),
        ("rb_insuff", {"verdict_status": "INSUFFICIENT_EVIDENCE"}),
        ("flux_invalid", {"decision_valid": False, "status": "INCOMPLETE_NO_ADVANCE"}),
        ("ineligible", {"eligible_for_promotion": False}),
    ):
        rd = base_run / "round1" / f"route_{label}"
        _write_valid_route(rd, "ce_run", f"route_{label}", metrics_overrides=ov)
        rc, out, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(rd)])
        assert_eq(rc == 1, f"{label} must FAIL route guard: {out}")

    # FluxMem decision_valid=False must also be blocked from record-negative
    rc_fn, out_fn, _ = run_cmd([
        sys.executable, str(ADVANCE), "record-negative", str(base_run), str(base_run / "round1" / "route_flux_invalid"),
        "--negatives-dir", str(tmp / "ce_neg"),
    ])
    assert_eq(rc_fn == 1 and "BLOCKED_INVALID_RUN_NEGATIVE" in out_fn, f"FluxMem decision_valid=False must block record-negative: {out_fn}")

    # Unaudited route with metrics.json must be blocked from record-negative
    r_unaud = base_run / "round1" / "route_unaud"
    _write_valid_route(r_unaud, "ce_run", "route_unaud", metrics_overrides={"kill_condition_triggered": True})
    (r_unaud / ".bridge" / "audit_index.json").unlink()
    rc_un, out_un, _ = run_cmd([
        sys.executable, str(ADVANCE), "record-negative", str(base_run), str(r_unaud),
        "--negatives-dir", str(tmp / "ce_neg"),
    ])
    assert_eq(rc_un == 1 and "BLOCKED_UNVERIFIED_NEGATIVE" in out_un, f"unaudited negative must be blocked: {out_un}")

    # 2. Relative +-10% iso-budget (0.10 vs 0.18 = +80% MUST FAIL even with iso_budget_comparison=False)
    #    and "memory_mb" must NOT false-trigger accuracy delta matcher ("em" substring bug!)
    r_rel = base_run / "round1" / "route_rel_budget"
    _write_valid_route(r_rel, "ce_run", "route_rel_budget", metrics_overrides={
        "kv_bytes_read_frac": {"baseline": 0.10, "method": 0.18},
        "iso_budget_comparison": False,
        "delta_summary": {"task_success_pp": 5.0},
    })
    rc_rel, out_rel, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_rel)])
    assert_eq(rc_rel == 1 and "relative diff=80.0%" in out_rel, f"0.10 vs 0.18 (+80%) must fail relative iso-budget: {out_rel}")

    r_memkey = base_run / "round1" / "route_memkey"
    _write_valid_route(r_memkey, "ce_run", "route_memkey", metrics_overrides={
        "kv_bytes_read_frac": {"baseline": 0.10, "method": 0.18},
        "delta_summary": {"memory_mb": -120.0, "latency_reduction_pct": 25.0},
    })
    rc_mk, out_mk, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_memkey)])
    assert_eq(rc_mk == 0, f"'memory_mb' must NOT false-match 'em' accuracy regex: {out_mk}")

    # 3. NightLoRA: stale REJECT postcheck (old SHA) + fresh PASS kill_check (current SHA) -> picks kill_check and PASSES
    r_nl = base_run / "round1" / "route_nightlora"
    _write_valid_route(r_nl, "ce_run", "route_nightlora", post_verdict="AUDIT_REJECT", metrics_overrides={"kill_condition_triggered": True})
    nl_m_sha = sha256_file(r_nl / "metrics.json")
    nl_spec_sha = sha256_file(r_nl / "task_spec.md")
    kc_rep = r_nl / ".bridge" / "audit_report_kill_check_r1.json"
    kc_rep.write_text(json.dumps({
        "verdict": "AUDIT_PASS", "phase": "kill_check", "reasoning_effort": "max",
        "summary": "verified kill", "checked_artifacts": ["metrics.json"], "p0_blockers": [], "p1_suggestions": [],
        "_binding": {"spec_sha256": nl_spec_sha, "effort": "max", "artifact_hashes": {"metrics.json": nl_m_sha}},
    }), encoding="utf-8")
    nl_idx_p = r_nl / ".bridge" / "audit_index.json"
    nl_idx = json.loads(nl_idx_p.read_text(encoding="utf-8"))
    nl_idx["phases"]["postcheck"]["artifact_hashes"] = {"metrics.json": "0" * 64}
    nl_idx["phases"]["kill_check"] = {
        "latest_round": 1, "max_rounds": 1, "verdict": "AUDIT_PASS", "effort": "max",
        "spec_sha256": nl_spec_sha, "artifact_hashes": {"metrics.json": nl_m_sha},
        "report_file": str(kc_rep), "tiebreak_required": False,
    }
    nl_idx_p.write_text(json.dumps(nl_idx, indent=2), encoding="utf-8")
    rc_nl, out_nl, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_nl)])
    assert_eq(rc_nl == 0 and '"audit_phase": "kill_check"' in out_nl, f"NightLoRA fresh kill_check must beat stale postcheck: {out_nl}")

    # 4. PlugMem: stale failed smoke job must NOT poison newer valid full job
    r_pm = base_run / "round1" / "route_plugmem"
    r_pm.mkdir(parents=True)
    pm_py = r_pm / "run_full.py"
    pm_py.write_text("print('full')\n", encoding="utf-8")
    pm_sha = sha256_file(pm_py)
    _write_valid_route(r_pm, "ce_run", "route_plugmem", metrics_overrides={"code_sha256": {"run_full.py": pm_sha}})
    (r_pm / ".bridge" / "remote_job_smoke_20261201.json").write_text(json.dumps({
        "job_id": "smoke_1", "job_name": "smoke", "status": "failed", "submitted_utc": "2026-12-01T00:00:00Z",
        "bound_files": {"run_full.py": "a" * 64}, "provenance_status": "PROVENANCE_MISMATCH",
    }), encoding="utf-8")
    (r_pm / ".bridge" / "remote_job_full_20261202.json").write_text(json.dumps({
        "job_id": "full_2", "job_name": "full", "status": "completed", "submitted_utc": "2026-12-02T00:00:00Z",
        "bound_files": {"run_full.py": pm_sha}, "remote_code_hashes": {"run_full.py": pm_sha}, "provenance_status": "OK",
    }), encoding="utf-8")
    rc_pm, out_pm, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--require-provenance", str(r_pm)])
    assert_eq(rc_pm == 0 and "GUARD_PASS" in out_pm, f"PlugMem stale smoke must not fail newer valid full job: {out_pm}")

    # 5. UbiComp trace-only route without KV fields PASSES; TRACK_MISMATCH caught!
    ub_run = tmp / "ub_run"
    ub_run.mkdir(parents=True, exist_ok=True)
    (ub_run / "STATE.md").write_text("# State\n- **Target Track**: `UbiComp`\n", encoding="utf-8")
    r_ub = ub_run / "round1" / "route_ub"
    _write_valid_route(r_ub, "ub_run", "route_ub", metrics_overrides={
        "track": "UbiComp",
        "measurement_mode": "offline_trace",
        "latency_source": "offline_trace_measured",
        "iso_budget_axis": "confirmation_prompts_per_day",
        "delta_summary": {"user_turns_saved_pct": 42.0},
    })
    # Explicitly strip kv_bytes_read_frac from metrics.json and re-hash postcheck
    ub_mp = r_ub / "metrics.json"
    ub_m = json.loads(ub_mp.read_text(encoding="utf-8"))
    ub_m.pop("kv_bytes_read_frac", None)
    ub_m["baseline"].pop("kv_bytes_read_frac", None)
    ub_m["method"].pop("kv_bytes_read_frac", None)
    ub_mp.write_text(json.dumps(ub_m, indent=2), encoding="utf-8")
    ub_m_sha = sha256_file(ub_mp)
    ub_idx_p = r_ub / ".bridge" / "audit_index.json"
    ub_idx = json.loads(ub_idx_p.read_text(encoding="utf-8"))
    ub_idx["phases"]["postcheck"]["artifact_hashes"]["metrics.json"] = ub_m_sha
    ub_idx_p.write_text(json.dumps(ub_idx, indent=2), encoding="utf-8")
    rc_ub, out_ub, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_ub)])
    assert_eq(rc_ub == 0, f"UbiComp offline_trace without KV fields must PASS: {out_ub}")

    ub_m["track"] = "MobiCom"
    ub_mp.write_text(json.dumps(ub_m, indent=2), encoding="utf-8")
    rc_tm, out_tm, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_ub)])
    assert_eq(rc_tm == 1 and "TRACK_MISMATCH" in out_tm, f"track mismatch vs STATE.md must fail: {out_tm}")

    # 6. pilot/phase0 route passes without Stage B task_level_metric, but CANNOT promote checkpoint!
    p0_rd = base_run / "pilot" / "phase0"
    _write_valid_route(p0_rd, "ce_run", "phase0", metrics_overrides={"task_level_metric_included": False})
    rc_p0r, out_p0r, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(p0_rd)])
    assert_eq(rc_p0r == 0 and '"is_phase0": true' in out_p0r, f"pilot/phase0 route must pass without Stage B task metric: {out_p0r}")

    p0_cp = base_run / "pilot" / "CHECKPOINT.md"
    p0_cp.write_text(
        "# Pilot Checkpoint\n"
        "> 严禁使用“碾压 / 秒杀”等夸大营销词。\n\n"
        + ("Objective factual Phase-0 bottleneck measurement summary without hype. " * 6) + "\n",
        encoding="utf-8",
    )
    rc_p0cp, out_p0cp, _ = run_cmd([
        sys.executable, str(GUARD), "--mode", "checkpoint", str(p0_cp), "--route-dir", str(p0_rd), "--intent", "promote",
    ])
    assert_eq(rc_p0cp == 1 and "phase0 bottleneck probe cannot promote" in out_p0cp and "hype-word lint" not in out_p0cp,
              f"phase0 must not promote AND blockquote hype text must not self-block: {out_p0cp}")

    # 7. Same-route held-out reuse blocked on modified spec, allowed on paired eval_batch_id, corrupt ledger = ERROR
    tl_p = base_run / "trace_ledger.json"
    r_hl = base_run / "round1" / "route_hl"
    _write_valid_route(r_hl, "ce_run", "route_hl", metrics_overrides={"evaluated_trace_ids": ["h1", "h2"]})
    tl_p.write_text("{corrupt json", encoding="utf-8")
    rc_cor, out_cor, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--trace-ledger", str(tl_p), str(r_hl)])
    assert_eq(rc_cor == 1 and "corrupt trace ledger" in out_cor, f"corrupt trace ledger must be ERROR: {out_cor}")

    tl_p.write_text(json.dumps({
        "consumed_heldout_ids": ["h1", "h2"],
        "rounds": [{"route_id": "route_hl", "spec_sha256": "old_different_spec_sha", "heldout_ids": ["h1", "h2"]}],
    }), encoding="utf-8")
    rc_sr, out_sr, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--trace-ledger", str(tl_p), str(r_hl)])
    assert_eq(rc_sr == 1 and "held-out test reuse" in out_sr, f"same-route held-out reuse with changed spec must fail: {out_sr}")

    # Paired eval_batch_id passes
    tl_p.write_text(json.dumps({
        "consumed_heldout_ids": ["h1", "h2"],
        "rounds": [{"route_id": "route_other", "eval_batch_id": "ablation_v1", "heldout_ids": ["h1", "h2"]}],
    }), encoding="utf-8")
    _write_valid_route(r_hl, "ce_run", "route_hl", metrics_overrides={"evaluated_trace_ids": ["h1", "h2"], "eval_batch_id": "ablation_v1"})
    rc_pb, out_pb, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--trace-ledger", str(tl_p), str(r_hl)])
    assert_eq(rc_pb == 0, f"paired eval_batch_id ablation must pass: {out_pb}")

    # 8. Harness-authoritative effort check + run.log hash binding + find_run_root hijack + auto code_lint in dispatch-worker
    r_ef = base_run / "round1" / "route_effort"
    _write_valid_route(r_ef, "ce_run", "route_effort")
    ef_post = r_ef / ".bridge" / "audit_report_postcheck_r1.json"
    ef_pobj = json.loads(ef_post.read_text(encoding="utf-8"))
    ef_pobj["reasoning_effort"] = "max"  # model self-claims max
    ef_post.write_text(json.dumps(ef_pobj), encoding="utf-8")
    ef_idx_p = r_ef / ".bridge" / "audit_index.json"
    ef_idx = json.loads(ef_idx_p.read_text(encoding="utf-8"))
    ef_idx["phases"]["postcheck"]["effort"] = "medium"  # harness recorded medium!
    ef_idx["phases"]["postcheck"]["artifact_hashes"]["run.log"] = sha256_file(r_ef / "run.log")
    ef_idx_p.write_text(json.dumps(ef_idx, indent=2), encoding="utf-8")
    rc_ef, out_ef, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", "--require-xhigh", str(r_ef)])
    assert_eq(rc_ef == 1 and "harness-recorded effort='medium'" in out_ef, f"harness-recorded medium effort must override self-report: {out_ef}")

    (r_ef / "run.log").write_text("tampered log\n", encoding="utf-8")
    rc_log, out_log, _ = run_cmd([sys.executable, str(GUARD), "--mode", "route", str(r_ef)])
    assert_eq(rc_log == 1 and "run.log hash mismatch" in out_log, f"tampered run.log must fail hash binding: {out_log}")

    # DayNightDepthAdapt find_run_root hijack check
    adv_mod = load_module(ADVANCE, "advance_mod")
    (p0_rd / "trace_ledger.json").write_text("{}", encoding="utf-8")
    assert_eq(adv_mod.find_run_root(p0_rd) == base_run.resolve(), f"stray phase0/trace_ledger.json must not hijack find_run_root")

    # Automatic code_lint inside dispatch-worker
    r_lint = base_run / "round1" / "route_lint"
    _write_valid_route(r_lint, "ce_run", "route_lint")
    (r_lint / "bad_pit.py").write_text("def f(m, sd):\n    m = m.to_empty(device='cuda')\n    m.load_state_dict(sd)\n", encoding="utf-8")
    rc_dl, out_dl, _ = run_cmd([sys.executable, str(ADVANCE), "dispatch-worker", str(r_lint), "--dry-run"])
    assert_eq(rc_dl == 1 and "BLOCKED_CODE_LINT" in out_dl, f"dispatch-worker must block PIT-01 script via code_lint: {out_dl}")
    print("PASS [18/20] real counterexample regressions (MEM1/ReasoningBank/FluxMem/NightLoRA/PlugMem/relative-budget/UbiComp/heldout/blockquote/effort/find_run_root/code_lint)")


def test_v2_gatekeeper_and_strategist_hardening(tmp: Path) -> None:
    gk_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "agy-gatekeeper").read_text(encoding="utf-8"), "agy-gatekeeper", "exec"), gk_ns)
    enforce = gk_ns["enforce_consistency"]

    # 1. Zero TMC: DOWNGRADE_TMC / TMC_Level / TMC_only rejected mechanically
    v_tmc, fx = enforce({
        "gate": "final_triage", "decision": "DOWNGRADE_TMC", "recommended_track": "MobiCom", "target_tier": "TMC_Level",
        "macro_paper_quality_check": {"problem_meaningful_important_practical": True, "minimal_effective_design": True,
                                      "related_work_simple_adaptation_ruled_out": True, "track_metric_fit": True},
        "academic_bar_check": {"passes_method_bar": True},
    }, "final_triage", "server_and_jetson")
    assert_eq(fx and v_tmc["decision"] == "DISCARD" and v_tmc["target_tier"] == "Discard", f"TMC verdict must become DISCARD: {v_tmc}")

    # 2. PROCEED + passes_method_bar=false blocked; cross-track UbiComp/MobiCom_Level blocked; final_triage REVISE -> DISCARD
    v_bar, fx_b = enforce({
        "gate": "r1_to_r2", "decision": "PROCEED", "recommended_track": "MobiCom", "target_tier": "MobiCom_Level",
        "macro_paper_quality_check": {"problem_meaningful_important_practical": True, "minimal_effective_design": True,
                                      "related_work_simple_adaptation_ruled_out": True, "track_metric_fit": True},
        "academic_bar_check": {"passes_method_bar": False},
    }, "r1_to_r2", "server_and_jetson")
    assert_eq(fx_b and v_bar["decision"] == "REVISE", f"PROCEED + passes_method_bar=false must become REVISE: {v_bar}")

    v_xt, fx_x = enforce({
        "gate": "r1_to_r2", "decision": "PROCEED", "recommended_track": "UbiComp", "target_tier": "MobiCom_Level",
        "macro_paper_quality_check": {"problem_meaningful_important_practical": True, "minimal_effective_design": True,
                                      "related_work_simple_adaptation_ruled_out": True, "track_metric_fit": True},
        "academic_bar_check": {"passes_method_bar": True},
    }, "r1_to_r2", "server_and_jetson")
    assert_eq(fx_x and v_xt["decision"] == "REVISE", f"cross-track UbiComp/MobiCom_Level must not PROCEED: {v_xt}")

    v_ftr, fx_f = enforce({
        "gate": "final_triage", "decision": "REVISE", "recommended_track": "MobiCom", "target_tier": "MobiCom_Level",
        "macro_paper_quality_check": {"problem_meaningful_important_practical": True, "minimal_effective_design": True,
                                      "related_work_simple_adaptation_ruled_out": True, "track_metric_fit": True},
        "academic_bar_check": {"passes_method_bar": True},
    }, "final_triage", "server_and_jetson")
    assert_eq(fx_f and v_ftr["decision"] == "DISCARD" and v_ftr["target_tier"] == "Discard", f"final_triage only allows PROCEED or DISCARD: {v_ftr}")

    # 3. Stage 1C elif bug fixed: simple_adaptation_rebuttal_ok=False + needs_device/unsupported must DEFER (not stay KEEP_QUICK_FALSIFY_30M)
    v_def, fx_d = enforce({
        "gate": "stage1c_screen", "decision": "PROCEED",
        "screened_ideas": [{
            "idea_id": "ELIF1", "passes_deletion_test": True, "heuristic_or_routine_flag": False,
            "codebook_v3_engine": "MECH", "phd_scope_fit": "core_data_collection", "mobile_design_space_ok": True,
            "problem_significance_ok": True, "minimal_effective_design_ok": True,
            "simple_adaptation_rebuttal_ok": False, "simple_adaptation_baseline": "Naive polling",
            "verifiability": "needs_device", "evidence_mode": "unsupported",
            "recommended_track": "UbiComp", "verdict": "KEEP_TOP_CANDIDATE",
        }],
    }, "stage1c_screen", "server_and_jetson")
    assert_eq(fx_d and v_def["screened_ideas"][0]["verdict"] == "DEFER_NOT_SERVER_VERIFIABLE",
              f"unsupported needs_device with unrebutted adaptation must defer (elif bug fix): {v_def}")

    # 4. agy-strategist recursive schema validator & relative-path inputs_sha256 disambiguation
    st_ns: dict = {}
    exec(compile((BRIDGE_DIR / "bin" / "agy-strategist").read_text(encoding="utf-8"), "agy-strategist", "exec"), st_ns)
    brain_schema = json.loads((BRIDGE_DIR / "schemas" / "strategist_brainstorm.schema.json").read_text(encoding="utf-8"))
    errs = st_ns["validate_against_schema"]({"ideas": [{"idea_id": "X", "extra_forbidden_key": 1}], "unknown_top": True}, brain_schema)
    assert_eq(len(errs) >= 2 and any("unexpected additional property" in e for e in errs) and any("$.ideas[0]" in e for e in errs),
              f"recursive schema validator must catch nested/extra keys: {errs}")

    d1, d2 = tmp / "r1" / "route_1", tmp / "r1" / "route_2"
    d1.mkdir(parents=True); d2.mkdir(parents=True)
    f1, f2 = d1 / "metrics.json", d2 / "metrics.json"
    f1.write_text('{"a":1}', encoding="utf-8"); f2.write_text('{"a":2}', encoding="utf-8")
    k1 = st_ns["stable_input_key"](f1, tmp / "r1", set())
    k2 = st_ns["stable_input_key"](f2, tmp / "r1", {k1})
    assert_eq(k1 != k2 and "route_1" in k1 and "route_2" in k2, f"inputs_sha256 keys must disambiguate same basenames: {k1}, {k2}")
    print("PASS [19/20] agy-gatekeeper v2.0 invariants (zero TMC, passes_method_bar, cross-track, elif fix) & agy-strategist recursive validator")


def test_v2_auditor_and_remote_job_hardening(tmp: Path) -> None:
    # 1. codex-auditor & codex-worker use --effort (no deprecated -c model_reasoning_effort)
    aud_src = (BRIDGE_DIR / "bin" / "codex-auditor").read_text(encoding="utf-8")
    wrk_src = (BRIDGE_DIR / "bin" / "codex-worker").read_text(encoding="utf-8")
    assert_eq("model_reasoning_effort" not in aud_src and '"--effort"' in aud_src, "codex-auditor must use --effort")
    assert_eq("model_reasoning_effort" not in wrk_src and '"--effort"' in wrk_src, "codex-worker must use --effort")

    aud_ns: dict = {}
    exec(compile(aud_src, str(BRIDGE_DIR / "bin" / "codex-auditor"), "exec"), aud_ns)

    # 2. Pre-invocation tiebreak deadlock guard exits 3 BEFORE calling Codex!
    dead_dir = tmp / "deadlock_route"
    dead_dir.mkdir(parents=True)
    dead_spec = dead_dir / "task_spec.md"
    dead_spec.write_text("# Spec\n", encoding="utf-8")
    (dead_dir / ".bridge").mkdir()
    (dead_dir / ".bridge" / "audit_index.json").write_text(json.dumps({
        "phases": {
            "precheck": {
                "latest_round": 2, "max_rounds": 2, "verdict": "AUDIT_REJECT",
                "tiebreak_required": True, "spec_sha256": sha256_file(dead_spec),
            }
        }
    }), encoding="utf-8")
    rc_dl, _, err_dl = run_cmd([
        sys.executable, str(BRIDGE_DIR / "bin" / "codex-auditor"),
        str(dead_dir), "--task-file", str(dead_spec), "--phase", "precheck",
    ])
    assert_eq(rc_dl == 3 and "BLOCKED_TIEBREAK_REQUIRED" in err_dl, f"exhausted precheck must exit 3 before calling Codex: rc={rc_dl}, err={err_dl}")

    # 3. Snapshot symlink escape exclusion + worker_last_message exclusion + command-only isolation parser
    outside_secret = tmp / "outside_secret.txt"
    outside_secret.write_text("SECRET", encoding="utf-8")
    sym_dir = tmp / "sym_route"
    sym_dir.mkdir()
    (sym_dir / "task_spec.md").write_text("# Spec\n", encoding="utf-8")
    (sym_dir / "escape_link.txt").symlink_to(outside_secret)
    (sym_dir / ".bridge").mkdir()
    (sym_dir / ".bridge" / "worker_last_message.md").write_text("Worker commentary\n", encoding="utf-8")
    snap = aud_ns["build_snapshot"](sym_dir, sym_dir / "task_spec.md", [])
    try:
        assert_eq(not (snap / "escape_link.txt").exists(), "out-of-tree symlink must be pruned from auditor snapshot")
        assert_eq(not (snap / ".bridge" / "worker_last_message.md").exists(), "worker_last_message must be excluded from snapshot")
    finally:
        import shutil
        shutil.rmtree(snap.parent, ignore_errors=True)

    # Command-only isolation check: stdout mentioning /Users/foo must NOT trigger violation, command cat /Users/foo MUST!
    ev_clean = tmp / "ev_clean.jsonl"
    ev_clean.write_text(json.dumps({
        "type": "item.completed",
        "item": {"type": "command_execution", "command": "cat metrics.json", "aggregated_output": "path=/Users/fangmumu/secret"},
    }) + "\n", encoding="utf-8")
    _, viol_clean = aud_ns["parse_usage_and_isolation"](ev_clean.read_text(encoding="utf-8"), Path("/tmp/snap"))
    assert_eq(viol_clean == [], f"file stdout echo must not trigger isolation violation: {viol_clean}")

    ev_bad = tmp / "ev_bad.jsonl"
    ev_bad.write_text(json.dumps({
        "type": "item.completed",
        "item": {"type": "command_execution", "command": "cat /Users/fangmumu/other_route/metrics.json", "aggregated_output": ""},
    }) + "\n", encoding="utf-8")
    _, viol_bad = aud_ns["parse_usage_and_isolation"](ev_bad.read_text(encoding="utf-8"), Path("/tmp/snap"))
    assert_eq(len(viol_bad) == 1, f"actual out-of-snapshot command must trigger isolation violation: {viol_bad}")

    # 4. remote_job.py: mandatory --bind-files, Jetson >2.5h approval gate, server GPU autonomous, pre-flight SHA check
    rj_script = ROOT_DIR / "scripts" / "remote_job.py"
    dummy_py = tmp / "exp_rj.py"
    dummy_py.write_text("print('ok')\n", encoding="utf-8")

    rc_ub, out_ub, _ = run_cmd([
        sys.executable, str(rj_script), "submit", "--host", "cityu_2", "--remote-dir", "/tmp/r",
        "--cmd", "python3 exp_rj.py", "--job-name", "t", "--state-dir", str(tmp / "rj_st"), "--dry-run",
    ])
    assert_eq(rc_ub == 2 and "BLOCKED_MISSING_BIND_FILES" in out_ub, f"missing --bind-files must block submit: {out_ub}")

    rc_jblk, out_jblk, _ = run_cmd([
        sys.executable, str(rj_script), "submit", "--host", "jetson-orin", "--target-device", "jetson",
        "--estimated-hours", "3.0", "--remote-dir", "/tmp/r", "--cmd", "python3 exp_rj.py",
        "--job-name", "j1", "--state-dir", str(tmp / "rj_st"), "--bind-files", str(dummy_py), "--dry-run",
    ])
    assert_eq(rc_jblk == 2 and "BLOCKED_JETSON_APPROVAL_REQUIRED" in out_jblk, f"Jetson >2.5h without approval must block: {out_jblk}")

    rc_jok, out_jok, _ = run_cmd([
        sys.executable, str(rj_script), "submit", "--host", "jetson-orin", "--target-device", "jetson",
        "--estimated-hours", "3.0", "--user-approved", "--remote-dir", "/tmp/r", "--cmd", "python3 exp_rj.py",
        "--job-name", "j1", "--state-dir", str(tmp / "rj_st"), "--bind-files", str(dummy_py), "--dry-run",
    ])
    assert_eq(rc_jok == 0 and "PROVENANCE_PREFLIGHT_MISMATCH" in out_jok and "exit 127" in out_jok,
              f"approved Jetson dry-run must include preflight SHA & cd guard: {out_jok}")

    rc_srv, out_srv, _ = run_cmd([
        sys.executable, str(rj_script), "submit", "--host", "cityu_2", "--target-device", "server_gpu",
        "--estimated-hours", "10.0", "--remote-dir", "/tmp/r", "--cmd", "python3 exp_rj.py",
        "--job-name", "s1", "--state-dir", str(tmp / "rj_st"), "--bind-files", str(dummy_py), "--dry-run",
    ])
    assert_eq(rc_srv == 0 and "APPROVED_DRY_RUN" in out_srv, f"server GPU >2.5h must run autonomously without approval: {out_srv}")

    # 5. advance_stage.py blocks final_triage on pilot stage
    rc_fg, out_fg, _ = run_cmd([
        sys.executable, str(ADVANCE), "run-gatekeeper", str(tmp), "--gate", "final_triage",
        "--stage", "pilot", "--checkpoint", "pilot/CHECKPOINT.md", "--dry-run",
    ])
    assert_eq(rc_fg == 1 and "BLOCKED_INVALID_GATE_STAGE" in out_fg, f"final_triage on pilot must be blocked: {out_fg}")
    print("PASS [20/20] codex-auditor tiebreak/symlink/command-isolation & remote_job.py bind-files/Jetson>2.5h gate")


def main() -> int:
    test_syntax_and_schemas()
    test_fetcher_acceptance_filter()
    with tempfile.TemporaryDirectory(prefix="auto_research_test_") as td:
        tmp = Path(td)
        test_source_brief_guard(tmp)
        test_stage1c_and_init_run(tmp)
        test_dispatch_worker_and_route_guards(tmp)
        test_checkpoint_and_fairness_and_replan(tmp)
        test_auditor_snapshot_isolation(tmp)
        test_code_provenance_binding(tmp)
        test_pilot_phase0_pre_gate(tmp)
        test_code_lint_pitfalls_and_revoked_column(tmp)
        test_strategist_carbon_high_default()
        test_stage1d_scoop_check_gate(tmp)
        test_verified_papers_dedup_and_registration(tmp)
        test_macro_first_and_minimal_design_gates(tmp)
        test_real_counterexamples_guards(tmp)
        test_v2_gatekeeper_and_strategist_hardening(tmp)
        test_v2_auditor_and_remote_job_hardening(tmp)
    print("\nALL 20/20 REGRESSION TESTS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
