#!/usr/bin/env python3
"""Mechanical guardrails (Error-to-Check Ratchet, v2) for Mobile + Agent Auto-Research Harness.

Zero-bypass deterministic checks across the full evidence lifecycle:
  - `--mode source_brief <source_brief.md>`: block priming/assumption sections in Stage 1B inputs
  - `--mode stage1c <opus_verdict_stage1c_screen.json>`: enforce two-question Deletion Test, MECH validity & server verifiability
  - `--mode scoop_check <scoop_check.json>`: enforce calibrated Stage 1D prior-art / per-module scoop-check gate (blocks SCOOPED_KILL, false kills, rubber-stamps, and unaddressed MEDIUM/HIGH collisions)
  - `--mode spec <task_spec.md>`: verify task spec completeness (and Pilot 3-in-1 criteria)
  - `--mode spec_fairness <opus_verdict_spec_fairness.json>`: block GPU launch on unfair budget or missing trivial baselines
  - `--mode route <route_dir>`: verify v2 metrics schema, iso-budget +-10%, latency_source, task-level metric, SHA-256 bound audits & code provenance
  - `--mode code_lint <script_or_dir>`: static AST/regex tripwire check for ENGINEERING_PITFALLS.md (PIT-01..03)
  - `--mode checkpoint <CHECKPOINT.md>`: auto-discover routes (no empty-arg bypass), block empty templates & hype words, enforce promote vs. diagnose
  - `--mode replan_constraints <strategist_output_failure_replan.json>`: verify Opus constraint inheritance & no held-out test reuse
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REQUIRED_METRICS_KEYS_COMMON = [
    "idea_id",
    "route_id",
    "track",
    "mobile_proxy_profile",
    "measurement_mode",
    "seeds",
    "overhead_included",
    "baseline",
    "method",
    "overhead_breakdown",
    "delta_summary",
    "kill_condition_triggered",
    # v2 evidence-layer required keys
    "bottleneck_exists",
    "latency_source",
    "iso_budget_axis",
    "evaluated_trace_ids",
    "split",
    "task_level_metric_included",
]
REQUIRED_METRICS_KEYS = REQUIRED_METRICS_KEYS_COMMON + ["kv_bytes_read_frac"]

VALID_PROFILES = {
    "smartphone_flagship_12gb",
    "personal_edge_laptop_24gb",
    "embedded_jetson_edge",
}

VALID_MEASUREMENT_MODES = {"mobile_proxy_emulated", "real_device", "jetson_edge", "offline_trace"}
VALID_LATENCY_SOURCES = {
    "measured_gpu",
    "measured_real_device",
    "measured_jetson",
    "offline_trace_measured",
    "analytic_proxy",
}
VALID_SPLITS = {"dev", "heldout_test"}
VALID_VERIFIABILITY = {"gpu_proxy_ok", "offline_trace_ok", "jetson_ok", "needs_device", "needs_user_study"}
SUPPORTED_SERVER_JETSON_VERIFIABILITY = {"gpu_proxy_ok", "offline_trace_ok", "jetson_ok"}
VALID_EVIDENCE_MODES = {"server_measured", "offline_trace", "jetson_measured", "unsupported"}
VALID_STAGE1C_DECISIONS = {"PROCEED", "REVISE", "DISCARD"}
INVALID_RUN_STATUSES = {
    "INVALID_RUN",
    "INSUFFICIENT_EVIDENCE",
    "INCOMPLETE_NO_ADVANCE",
    "ERROR",
    "FAILED",
    "ABORTED",
    "TIMEOUT",
}
ACC_DELTA_KEY_RE = re.compile(
    r"(?:^|[_\-\s])(acc|accuracy|em|exact_match|f1|success|success_rate|score|"
    r"pass_at_1|pass@1|recall|precision|rouge|bleu|task_score|completion_rate)(?:$|[_\-\s\d])",
    re.IGNORECASE,
)
TRACK_DECL_RE = re.compile(r"Target\s+Track[^\n`]*`(UbiComp|MobiCom)`", re.IGNORECASE)
VALID_PHD_SCOPE_FITS = {
    "core_data_collection",
    "core_memory_management",
    "core_model_adaptation",
    "adjacent_agent_systems",
    "out_of_scope",
}
VALID_CODEBOOK_V3_ENGINES = {"SET", "GOAL", "INS", "MECH", "CAP", "BOUND", "XFER", "PRIN", "INFRA"}
KEEP_VERDICTS = {"KEEP_TOP_CANDIDATE", "KEEP_WILDCARD_TEST_FIRST", "KEEP_QUICK_FALSIFY_30M"}
KILL_VERDICTS = {"KILL_HEURISTIC_OR_JARGON", "KILL_CROWDED_OR_WEAK"}
ALL_STAGE1C_VERDICTS = KEEP_VERDICTS | KILL_VERDICTS | {"DEFER_NOT_SERVER_VERIFIABLE"}

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
PRIMING_RE = re.compile(
    r"(observed\s+server[- ]centric\s+assumptions|server[- ]centric\s+assumptions|"
    r"broken\s+assumptions|suggested\s+mobile\s+angle|proposed\s+mobile\s+direction|"
    r"candidate\s+mobile\s+angles|预设移动端假设|推荐移动端方向)",
    re.IGNORECASE,
)
HYPE_PATTERNS = [
    (re.compile(r"碾压|秒杀|吊打|完美解决|革命性突破|彻底根治"), "Chinese hype word"),
    (re.compile(r"\b(crushes|obliterates|decimates|flawless|revolutionary)\b", re.IGNORECASE), "English hype word"),
    (re.compile(r"[+-]\d+(?:\.\d+)?\s*(?:pp|%|x|×)\s*!"), "celebratory exclamation on numeric delta"),
    (re.compile(r"!!"), "double exclamation mark"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_source_brief(brief_path: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    if not brief_path.is_file():
        return [f"source_brief file not found: {brief_path}"], warnings, {}

    text = brief_path.read_text(encoding="utf-8")
    placeholders = sorted(set(PLACEHOLDER_RE.findall(text)))
    if placeholders:
        errors.append(f"unfilled placeholders in source_brief: {placeholders}")

    priming_hits = sorted(set(m.group(0) for m in PRIMING_RE.finditer(text)))
    if priming_hits:
        errors.append(
            f"BLOCKED priming content in source_brief (violates zero-priming dual-blind rule): {priming_hits}"
        )

    lowered = text.lower()
    if "abstract" not in lowered and "摘要" not in text:
        errors.append("source_brief missing Abstract / 摘要 section")
    if "github.com/" not in lowered:
        warnings.append("source_brief does not include a github.com repository URL")

    return errors, warnings, {"chars": len(text)}


def check_stage1c(
    verdict_path: Path,
    selected_idea_ids: list[str],
    server_only: bool = True,
    legacy_compat: bool = False,
) -> tuple[list[str], list[str], dict]:
    """Mechanically enforce two-question Deletion Test, Macro-First checks, MECH validity & server+Jetson verifiability."""
    errors: list[str] = []
    warnings: list[str] = []
    meta: dict = {}

    if not verdict_path.is_file():
        return [f"stage1c verdict file not found: {verdict_path}"], warnings, meta

    try:
        data = json.loads(verdict_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {verdict_path}: {exc}"], warnings, meta

    if not isinstance(data, dict):
        return ["stage1c verdict top-level JSON must be an object"], warnings, meta

    if data.get("gate") != "stage1c_screen":
        errors.append(f"expected gate='stage1c_screen', got: {data.get('gate')}")

    decision = data.get("decision")
    if decision not in VALID_STAGE1C_DECISIONS:
        errors.append(f"invalid stage1c decision={decision!r} (expected {sorted(VALID_STAGE1C_DECISIONS)})")

    screened = data.get("screened_ideas")
    if not isinstance(screened, list) or not screened:
        errors.append("stage1c verdict missing non-empty `screened_ideas` array")
        return errors, warnings, meta

    by_id: dict[str, dict] = {}
    kept_ids: list[str] = []
    deferred_ids: list[str] = []
    killed_ids: list[str] = []

    def _validate_kept_item(iid: str, item: dict, prefix: str) -> None:
        verdict = item.get("verdict")
        verif = item.get("verifiability")
        ev_mode = item.get("evidence_mode")
        rec_track = str(item.get("recommended_track", "")).strip()
        if "tmc" in rec_track.lower():
            errors.append(f"BLOCKED (TMC removed in FMC v2.0): {prefix} recommended_track={rec_track!r}")
        if item.get("passes_deletion_test") is not True:
            errors.append(f"{prefix} kept as {verdict} but passes_deletion_test != true")
        if item.get("heuristic_or_routine_flag") is not False:
            errors.append(f"{prefix} kept as {verdict} but heuristic_or_routine_flag is not false")
        if item.get("codebook_v3_engine") not in VALID_CODEBOOK_V3_ENGINES:
            errors.append(f"{prefix} kept as {verdict} with invalid codebook_v3_engine={item.get('codebook_v3_engine')}")

        # Fail-closed Macro-First & mobile design space checks (legacy_compat preserves v1 optionality)
        if legacy_compat:
            if item.get("mobile_design_space_ok") is False:
                errors.append(f"BLOCKED (thin design space): {prefix} mobile_design_space_ok is false")
            if item.get("problem_significance_ok") is False:
                errors.append(f"BLOCKED (problem not meaningful/important/practical): {prefix} problem_significance_ok is false")
            if item.get("minimal_effective_design_ok") is False:
                errors.append(f"BLOCKED (fails minimal effective design): {prefix} minimal_effective_design_ok is false")
            if item.get("simple_adaptation_rebuttal_ok") is False:
                if verdict in ("KEEP_TOP_CANDIDATE", "KEEP_WILDCARD_TEST_FIRST"):
                    errors.append(
                        f"BLOCKED (simple adaptation not ruled out): {prefix} kept as {verdict} while simple_adaptation_rebuttal_ok is false"
                    )
                elif verdict == "KEEP_QUICK_FALSIFY_30M" and not str(item.get("simple_adaptation_baseline", "")).strip():
                    errors.append(
                        f"BLOCKED (missing simple_adaptation_baseline): {prefix} KEEP_QUICK_FALSIFY_30M requires concrete simple_adaptation_baseline"
                    )
            if item.get("phd_scope_fit") == "out_of_scope":
                errors.append(f"BLOCKED (out of PhD scope): {prefix} phd_scope_fit=out_of_scope")
        else:
            if item.get("mobile_design_space_ok") is not True:
                errors.append(
                    f"BLOCKED (thin design space or missing boolean): {prefix} mobile_design_space_ok={item.get('mobile_design_space_ok')!r}"
                )
            if item.get("problem_significance_ok") is not True:
                errors.append(
                    f"BLOCKED (problem significance not verified): {prefix} problem_significance_ok={item.get('problem_significance_ok')!r}"
                )
            if item.get("minimal_effective_design_ok") is not True:
                errors.append(
                    f"BLOCKED (minimal effective design not verified): {prefix} minimal_effective_design_ok={item.get('minimal_effective_design_ok')!r}"
                )
            if item.get("simple_adaptation_rebuttal_ok") is not True:
                if verdict in ("KEEP_TOP_CANDIDATE", "KEEP_WILDCARD_TEST_FIRST"):
                    errors.append(
                        f"BLOCKED (simple adaptation not ruled out): {prefix} kept as {verdict} while "
                        f"simple_adaptation_rebuttal_ok={item.get('simple_adaptation_rebuttal_ok')!r} "
                        "(must KILL or downgrade to KEEP_QUICK_FALSIFY_30M with concrete simple_adaptation_baseline)"
                    )
                elif verdict == "KEEP_QUICK_FALSIFY_30M" and not str(item.get("simple_adaptation_baseline", "")).strip():
                    errors.append(
                        f"BLOCKED (missing simple_adaptation_baseline): {prefix} KEEP_QUICK_FALSIFY_30M with "
                        "simple_adaptation_rebuttal_ok!=true must name concrete simple_adaptation_baseline"
                    )
            pfit = item.get("phd_scope_fit")
            if pfit == "out_of_scope" or pfit not in VALID_PHD_SCOPE_FITS:
                errors.append(f"BLOCKED (PhD scope): {prefix} invalid or out_of_scope phd_scope_fit={pfit!r}")

        if ev_mode is not None:
            if ev_mode not in VALID_EVIDENCE_MODES:
                errors.append(f"{prefix} invalid evidence_mode={ev_mode!r}")
            elif server_only and ev_mode == "unsupported":
                errors.append(f"BLOCKED (server+Jetson mode): {prefix} evidence_mode='unsupported'")
        if server_only and verif not in SUPPORTED_SERVER_JETSON_VERIFIABILITY:
            errors.append(
                f"BLOCKED (server+Jetson mode): {prefix} kept as {verdict} but verifiability={verif!r} "
                f"not in {sorted(SUPPORTED_SERVER_JETSON_VERIFIABILITY)}"
            )

    for idx, item in enumerate(screened):
        if not isinstance(item, dict):
            errors.append(f"screened_ideas[{idx}] is not an object")
            continue
        iid = str(item.get("idea_id", "")).strip()
        if not iid:
            errors.append(f"screened_ideas[{idx}] missing idea_id")
            continue
        if iid in by_id:
            errors.append(f"duplicate idea_id in screened_ideas: {iid!r}")
            continue
        by_id[iid] = item

        verdict = item.get("verdict")
        verif = item.get("verifiability")
        rec_track = str(item.get("recommended_track", "")).strip()
        if "tmc" in rec_track.lower() or "tmc" in str(verdict or "").lower():
            errors.append(f"BLOCKED (TMC removed in FMC v2.0): [{iid}] recommended_track={rec_track!r}, verdict={verdict!r}")

        for req_str in (
            "plain_language_core",
            "deleted_claim_loss",
            "distinguishing_control",
            "deadliest_trivial_baseline",
            "first_falsifiable_observation",
        ):
            if not str(item.get(req_str, "")).strip():
                errors.append(f"[{iid}] missing required field `{req_str}`")

        if verif not in VALID_VERIFIABILITY:
            errors.append(f"[{iid}] invalid verifiability={verif!r} (expected {sorted(VALID_VERIFIABILITY)})")

        if verdict not in ALL_STAGE1C_VERDICTS:
            errors.append(f"[{iid}] unknown verdict={verdict!r}")
        elif verdict in KEEP_VERDICTS:
            kept_ids.append(iid)
            _validate_kept_item(iid, item, f"[{iid}]")
        elif verdict == "DEFER_NOT_SERVER_VERIFIABLE":
            deferred_ids.append(iid)
        else:
            killed_ids.append(iid)

    rec_list = data.get("recommended_for_pilot", [])
    if not isinstance(rec_list, list):
        errors.append("`recommended_for_pilot` must be a list")
        rec_list = []

    for iid in rec_list:
        item = by_id.get(iid)
        if item is None:
            errors.append(f"recommended_for_pilot contains unknown idea_id: {iid}")
            continue
        if (
            item.get("verdict") not in KEEP_VERDICTS
            or item.get("passes_deletion_test") is not True
            or item.get("heuristic_or_routine_flag") is True
        ):
            errors.append(
                f"BLOCKED: recommended_for_pilot includes non-passing idea `{iid}` (verdict={item.get('verdict')})"
            )
        if server_only and item.get("verifiability") not in SUPPORTED_SERVER_JETSON_VERIFIABILITY:
            errors.append(
                f"BLOCKED (server+Jetson mode): recommended_for_pilot includes `{iid}` with verifiability={item.get('verifiability')}"
            )
        if server_only and item.get("evidence_mode") == "unsupported":
            errors.append(
                f"BLOCKED (server+Jetson mode): recommended_for_pilot includes `{iid}` with evidence_mode='unsupported'"
            )

    if decision == "PROCEED" and not rec_list:
        errors.append("decision is PROCEED but recommended_for_pilot is empty")

    for sel_id in selected_idea_ids:
        item = by_id.get(sel_id)
        if item is None:
            errors.append(f"BLOCKED: selected idea `{sel_id}` was not screened in {verdict_path.name}")
            continue
        if item.get("verdict") not in KEEP_VERDICTS:
            errors.append(
                f"BLOCKED: selected idea `{sel_id}` has verdict={item.get('verdict')} "
                f"(reason: {item.get('reason', '')})"
            )
        if item.get("passes_deletion_test") is not True:
            errors.append(f"BLOCKED: selected idea `{sel_id}` failed codebook_v3 Deletion Test")
        if item.get("heuristic_or_routine_flag") is True:
            errors.append(f"BLOCKED: selected idea `{sel_id}` flagged as heuristic/routine engineering")
        if item.get("codebook_v3_engine") not in VALID_CODEBOOK_V3_ENGINES:
            errors.append(f"BLOCKED: selected idea `{sel_id}` has non-innovation engine `{item.get('codebook_v3_engine')}`")
        if item.get("mobile_design_space_ok") is False:
            errors.append(f"BLOCKED: selected idea `{sel_id}` failed mobile_design_space_ok (thin reward tweak or rule-solvable)")
        if item.get("problem_significance_ok") is False:
            errors.append(f"BLOCKED: selected idea `{sel_id}` failed problem_significance_ok")
        if item.get("minimal_effective_design_ok") is False:
            errors.append(f"BLOCKED: selected idea `{sel_id}` failed minimal_effective_design_ok")
        if item.get("phd_scope_fit") == "out_of_scope":
            errors.append(f"BLOCKED: selected idea `{sel_id}` is out_of_scope for PhD thesis matrix")
        if server_only and item.get("verifiability") not in SUPPORTED_SERVER_JETSON_VERIFIABILITY:
            errors.append(
                f"BLOCKED (server+Jetson mode): selected idea `{sel_id}` has verifiability=`{item.get('verifiability')}` "
                "(requires non-Jetson phone hardware or live user study before exploration)"
            )

    meta = {
        "decision": decision,
        "server_only": server_only,
        "legacy_compat": legacy_compat,
        "screened_count": len(screened),
        "kept_ids": kept_ids,
        "deferred_ids": deferred_ids,
        "killed_ids": killed_ids,
        "recommended_for_pilot": rec_list,
        "selected_idea_ids": selected_idea_ids,
    }
    return errors, warnings, meta


def check_spec(spec_path: Path, is_pilot: bool = False) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    if not spec_path.is_file():
        return [f"task_spec file not found: {spec_path}"], warnings, {}

    text = spec_path.read_text(encoding="utf-8")
    placeholders = sorted(set(PLACEHOLDER_RE.findall(text)))
    if placeholders:
        errors.append(f"unfilled template placeholders in spec: {placeholders}")

    if not any(p in text for p in VALID_PROFILES):
        errors.append(f"spec does not reference any valid mobile_proxy_profile ({sorted(VALID_PROFILES)})")

    lowered = text.lower()
    if "kill condition" not in lowered and "止损" not in text:
        errors.append("spec missing explicit Kill Condition / 止损条件")
    if "overhead" not in lowered and "开销" not in text:
        errors.append("spec missing overhead accounting specification")
    if "seed" not in lowered and "随机种子" not in text:
        errors.append("spec missing fixed random seed requirement")
    if not any(tok in lowered or tok in text for tok in ("held-out", "heldout", "test split", "切分")):
        errors.append("spec missing explicit dev vs. held-out test split lock")
    if not any(tok in lowered or tok in text for tok in ("trivial baseline", "simple_heuristic", "极简基线", "极简强启发式")):
        errors.append("spec missing deadliest trivial baseline / Simple_Heuristic requirement")

    pilot_mode = (
        is_pilot
        or spec_path.parent.name == "pilot"
        or (spec_path.parent.name == "phase0" and spec_path.parent.parent.name == "pilot")
    )
    if pilot_mode:
        if "bottleneck_exists" not in lowered and "瓶颈" not in text:
            errors.append("Pilot spec missing explicit `bottleneck_exists` falsification criterion")
        if not any(tok in lowered or tok in text for tok in ("hygiene", "卫生清理", "untruncated", "不截断")):
            errors.append("Pilot spec missing baseline hygiene cleanup / untruncated workload check")

    return errors, warnings, {"spec_sha256": sha256_file(spec_path), "is_pilot": pilot_mode}


def check_spec_fairness(verdict_path: Path) -> tuple[list[str], list[str], dict]:
    """Mechanically enforce Opus pre-Round-1 fairness check (missing trivial baseline is ERROR)."""
    errors: list[str] = []
    warnings: list[str] = []
    meta: dict = {}

    if not verdict_path.is_file():
        return [f"spec_fairness verdict file not found: {verdict_path}"], warnings, meta

    try:
        data = json.loads(verdict_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {verdict_path}: {exc}"], warnings, meta

    if not isinstance(data, dict):
        return ["spec_fairness verdict top-level JSON must be an object"], warnings, meta

    if data.get("gate") != "spec_fairness":
        errors.append(f"expected gate='spec_fairness', got: {data.get('gate')}")

    decision = data.get("decision")
    iso_ok = data.get("iso_budget_fairness_ok")
    missing_baselines = data.get("missing_trivial_baselines", [])
    patches = data.get("required_spec_patches", [])

    if decision != "PROCEED":
        errors.append(
            f"BLOCKED before GPU launch: spec_fairness decision={decision} "
            f"(one_line_verdict: {data.get('one_line_verdict', '')})"
        )
    if iso_ok is not True:
        errors.append("BLOCKED before GPU launch: iso_budget_fairness_ok is not true")
    if isinstance(missing_baselines, list) and len(missing_baselines) > 0:
        errors.append(
            f"BLOCKED before GPU launch: missing deadly trivial baseline(s): {missing_baselines}"
        )
    if isinstance(patches, list) and len(patches) > 0:
        errors.append(f"BLOCKED before GPU launch: {len(patches)} unresolved required_spec_patches")

    meta = {
        "decision": decision,
        "iso_budget_fairness_ok": iso_ok,
        "missing_trivial_baselines_count": len(missing_baselines) if isinstance(missing_baselines, list) else -1,
        "required_spec_patches_count": len(patches) if isinstance(patches, list) else -1,
    }
    return errors, warnings, meta


def _is_finite_number(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def _extract_budget_values(metrics: dict) -> tuple[bool, float | None, float | None, str]:
    """Return (budget_declared, baseline_val, method_val, axis_label)."""
    kv = metrics.get("kv_bytes_read_frac")
    if isinstance(kv, dict):
        b = kv.get("baseline")
        m = kv.get("method")
        return True, (float(b) if _is_finite_number(b) else None), (float(m) if _is_finite_number(m) else None), "kv_bytes_read_frac"
    bud = metrics.get("budget")
    if isinstance(bud, dict):
        b = bud.get("baseline", bud.get("baseline_value"))
        m = bud.get("method", bud.get("method_value"))
        axis = str(bud.get("axis") or metrics.get("iso_budget_axis") or "budget")
        return True, (float(b) if _is_finite_number(b) else None), (float(m) if _is_finite_number(m) else None), axis
    base_obj = metrics.get("baseline", {})
    meth_obj = metrics.get("method", {})
    if isinstance(base_obj, dict) and isinstance(meth_obj, dict):
        if "kv_bytes_read_frac" in base_obj or "kv_bytes_read_frac" in meth_obj:
            b = base_obj.get("kv_bytes_read_frac")
            m = meth_obj.get("kv_bytes_read_frac")
            return True, (float(b) if _is_finite_number(b) else None), (float(m) if _is_finite_number(m) else None), "kv_bytes_read_frac"
    return False, None, None, ""


def _find_declared_track(route_dir: Path) -> str | None:
    spec_path = route_dir / "task_spec.md"
    if spec_path.is_file():
        try:
            m = TRACK_DECL_RE.search(spec_path.read_text(encoding="utf-8", errors="ignore"))
            if m:
                return m.group(1)
        except OSError:
            pass
    cur = route_dir.resolve()
    for p in [cur, *cur.parents]:
        st = p / "STATE.md"
        if st.is_file():
            try:
                m = TRACK_DECL_RE.search(st.read_text(encoding="utf-8", errors="ignore"))
                if m:
                    return m.group(1)
            except OSError:
                pass
            break
    return None


def _load_latest_audit_for_phase(route_dir: Path, phase: str) -> tuple[dict | None, dict | None]:
    """Return (audit_report_dict, index_phase_entry_dict)."""
    bridge = route_dir / ".bridge"
    idx_path = bridge / "audit_index.json"
    if idx_path.is_file():
        try:
            idx = json.loads(idx_path.read_text(encoding="utf-8"))
            pinfo = idx.get("phases", {}).get(phase)
            if isinstance(pinfo, dict):
                rf = Path(pinfo.get("report_file", ""))
                if not rf.is_file():
                    rf = bridge / rf.name
                if rf.is_file():
                    return json.loads(rf.read_text(encoding="utf-8")), pinfo
        except (json.JSONDecodeError, OSError):
            pass

    # Fallback to legacy single file if audit_index.json absent
    legacy = bridge / f"audit_report_{phase}.json"
    if legacy.is_file():
        try:
            return json.loads(legacy.read_text(encoding="utf-8")), None
        except json.JSONDecodeError:
            return None, None
    return None, None


def _bound_metrics_sha(rep: dict | None, idx: dict | None) -> str | None:
    if isinstance(idx, dict):
        ah = idx.get("artifact_hashes")
        if isinstance(ah, dict) and ah.get("metrics.json"):
            return str(ah["metrics.json"])
    if isinstance(rep, dict):
        ah = rep.get("_binding", {}).get("artifact_hashes")
        if isinstance(ah, dict) and ah.get("metrics.json"):
            return str(ah["metrics.json"])
    return None


def _select_post_or_kill_audit(
    route_dir: Path,
    cur_m_sha: str | None,
    allow_kill_check: bool,
) -> tuple[str, dict | None, dict | None]:
    """Select the postcheck or kill_check audit matching current metrics.json SHA-256."""
    post_rep, post_idx = _load_latest_audit_for_phase(route_dir, "postcheck")
    if not allow_kill_check:
        return "postcheck", post_rep, post_idx

    kill_rep, kill_idx = _load_latest_audit_for_phase(route_dir, "kill_check")
    if post_rep is None and kill_rep is not None:
        return "kill_check", kill_rep, kill_idx
    if kill_rep is None:
        return "postcheck", post_rep, post_idx

    # Both exist: prefer whichever matches current metrics.json SHA-256 (fixes stale postcheck masking fresh kill_check)
    post_m_sha = _bound_metrics_sha(post_rep, post_idx)
    kill_m_sha = _bound_metrics_sha(kill_rep, kill_idx)
    if cur_m_sha:
        post_matches = (post_m_sha == cur_m_sha)
        kill_matches = (kill_m_sha == cur_m_sha)
        if kill_matches and not post_matches:
            return "kill_check", kill_rep, kill_idx
        if post_matches and not kill_matches:
            return "postcheck", post_rep, post_idx

    # Both match or neither has SHA: prefer newer timestamp if kill_check is strictly newer
    post_ts = _parse_iso_utc((post_idx or {}).get("timestamp_utc") or (post_rep or {}).get("_binding", {}).get("timestamp_utc"))
    kill_ts = _parse_iso_utc((kill_idx or {}).get("timestamp_utc") or (kill_rep or {}).get("_binding", {}).get("timestamp_utc"))
    if kill_ts is not None and (post_ts is None or kill_ts > post_ts):
        return "kill_check", kill_rep, kill_idx
    return "postcheck", post_rep, post_idx


def check_route(
    route_dir: Path,
    require_xhigh: bool = False,
    allow_killed_for_diagnose: bool = False,
    trace_ledger_path: Path | None = None,
    require_provenance: bool = False,
) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"route_dir": str(route_dir)}

    if not route_dir.is_dir():
        return [f"route directory not found: {route_dir}"], warnings, info

    spec_path = route_dir / "task_spec.md"
    metrics_path = route_dir / "metrics.json"
    log_path = route_dir / "run.log"
    is_phase0 = (
        route_dir.name == "phase0"
        or (route_dir.parent.name == "pilot" and route_dir.name.startswith("phase0"))
    )
    is_pilot = (route_dir.name == "pilot") or is_phase0
    info["is_phase0"] = is_phase0
    info["is_pilot"] = is_pilot

    if not log_path.is_file() or log_path.stat().st_size == 0:
        errors.append(f"missing or empty raw execution log: {log_path}")

    metrics: dict | None = None
    cur_m_sha: str | None = None
    if not metrics_path.is_file():
        errors.append(f"missing metrics.json: {metrics_path}")
    else:
        cur_m_sha = sha256_file(metrics_path)
        try:
            raw_m = json.loads(metrics_path.read_text(encoding="utf-8"))
            if isinstance(raw_m, dict):
                metrics = raw_m
            else:
                errors.append("metrics.json top-level value must be a JSON object")
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {metrics_path}: {exc}")

    kill_triggered = False
    bottleneck_exists: bool | None = None
    if metrics is not None:
        track = metrics.get("track")
        req_keys = list(REQUIRED_METRICS_KEYS_COMMON)
        if track == "MobiCom" and "budget" not in metrics:
            req_keys.append("kv_bytes_read_frac")
        missing = [k for k in req_keys if k not in metrics]
        if missing:
            errors.append(f"metrics.json missing required v2 keys: {missing}")

        if track not in ("UbiComp", "MobiCom"):
            errors.append(f"invalid track in metrics.json: {track!r} (expected 'MobiCom' or 'UbiComp'; TMC removed in v2.0)")
        else:
            declared_track = _find_declared_track(route_dir)
            if declared_track and declared_track != track:
                errors.append(
                    f"TRACK_MISMATCH: metrics.json track={track!r} != declared Target Track={declared_track!r}"
                )

        # Invalid / incomplete / ineligible run checks (fixes INVALID_RUN / INSUFFICIENT_EVIDENCE / decision_valid=false promotion)
        raw_status = str(metrics.get("status", "")).strip().upper()
        raw_vstatus = str(metrics.get("verdict_status", "")).strip().upper()
        run_invalid_reasons: list[str] = []
        if metrics.get("decision_valid") is False:
            run_invalid_reasons.append("decision_valid=false")
        if raw_status in INVALID_RUN_STATUSES:
            run_invalid_reasons.append(f"status={raw_status}")
        if raw_vstatus in INVALID_RUN_STATUSES:
            run_invalid_reasons.append(f"verdict_status={raw_vstatus}")
        info["run_invalid"] = bool(run_invalid_reasons)
        info["run_invalid_reasons"] = run_invalid_reasons
        if run_invalid_reasons:
            errors.append(f"BLOCKED (invalid/incomplete run): {', '.join(run_invalid_reasons)}")

        elig_false = (
            metrics.get("eligible_for_promotion") is False
            or metrics.get("promotion_eligible") is False
        )
        info["promotion_ineligible"] = bool(run_invalid_reasons or elig_false or is_phase0)
        if elig_false and not allow_killed_for_diagnose:
            errors.append("BLOCKED (ineligible for promotion): metrics marks eligible_for_promotion/promotion_eligible=false")

        if metrics.get("mobile_proxy_profile") not in VALID_PROFILES:
            errors.append(f"unknown mobile_proxy_profile: {metrics.get('mobile_proxy_profile')}")

        if metrics.get("measurement_mode") not in VALID_MEASUREMENT_MODES:
            errors.append(f"invalid measurement_mode: {metrics.get('measurement_mode')}")

        seeds = metrics.get("seeds")
        if not isinstance(seeds, list) or not seeds or not all(isinstance(s, int) and not isinstance(s, bool) for s in seeds):
            errors.append("metrics.json `seeds` must be a non-empty list of integers")

        if metrics.get("overhead_included") is not True:
            errors.append("metrics.json `overhead_included` must be boolean true")

        overhead = metrics.get("overhead_breakdown")
        if not isinstance(overhead, dict) or len(overhead) == 0:
            errors.append("metrics.json `overhead_breakdown` must be a non-empty object")

        if not isinstance(metrics.get("bottleneck_exists"), bool):
            errors.append("metrics.json `bottleneck_exists` must be boolean")
        else:
            bottleneck_exists = metrics.get("bottleneck_exists")

        lat_src = metrics.get("latency_source")
        if lat_src not in VALID_LATENCY_SOURCES:
            errors.append(f"metrics.json `latency_source` must be one of {sorted(VALID_LATENCY_SOURCES)}, got {lat_src!r}")
        elif not is_pilot and track == "MobiCom" and lat_src == "analytic_proxy":
            errors.append(
                "BLOCKED: MobiCom non-pilot route has `latency_source='analytic_proxy'`; "
                "primary evidence must use `measured_gpu`, `measured_jetson`, or `measured_real_device`"
            )
        elif not is_pilot and track == "UbiComp" and lat_src == "analytic_proxy":
            warnings.append("UbiComp non-pilot route uses `analytic_proxy`; prefer `offline_trace_measured`, `measured_gpu`, or `measured_jetson`.")

        if metrics.get("split") not in VALID_SPLITS:
            errors.append(f"metrics.json `split` must be one of {sorted(VALID_SPLITS)}, got {metrics.get('split')!r}")

        eval_ids = metrics.get("evaluated_trace_ids")
        if not isinstance(eval_ids, list) or len(eval_ids) == 0:
            errors.append("metrics.json `evaluated_trace_ids` must be a non-empty list")

        if not isinstance(metrics.get("iso_budget_axis"), str) or not metrics["iso_budget_axis"].strip():
            errors.append("metrics.json `iso_budget_axis` must be a non-empty string")

        # Enforce RELATIVE +-10% iso-budget comparison rule (no self-bypass, word-boundary accuracy match)
        budget_present, base_frac, meth_frac, budget_axis = _extract_budget_values(metrics)
        delta = metrics.get("delta_summary", {})
        claims_acc_delta = isinstance(delta, dict) and any(
            bool(ACC_DELTA_KEY_RE.search(str(k))) for k in delta.keys()
        )
        if budget_present:
            if base_frac is None or meth_frac is None:
                if track == "MobiCom" and not is_pilot:
                    errors.append(f"BLOCKED (invalid budget numbers): `{budget_axis}` has non-finite or missing baseline/method value")
            elif base_frac <= 0:
                if claims_acc_delta or (track == "MobiCom" and not is_pilot):
                    errors.append(
                        f"BLOCKED (non-positive budget baseline): `{budget_axis}` baseline={base_frac} <= 0"
                    )
            else:
                rel_diff = abs(meth_frac - base_frac) / abs(base_frac)
                if rel_diff > 0.10 and claims_acc_delta:
                    errors.append(
                        f"BLOCKED (non-iso-budget comparison): baseline {budget_axis}={base_frac:.4f} vs "
                        f"method={meth_frac:.4f} (relative diff={rel_diff * 100:.1f}% > 10.0%) "
                        "while reporting accuracy/quality delta in delta_summary"
                    )

        if not is_pilot and metrics.get("task_level_metric_included") is not True:
            errors.append(
                "BLOCKED: non-pilot route has `task_level_metric_included != true` "
                "(pure teacher-forced token agreement cannot replace executable task-level metrics)"
            )

        kill_triggered = metrics.get("kill_condition_triggered") is True
        info["kill_condition_triggered"] = kill_triggered
        info["bottleneck_exists"] = metrics.get("bottleneck_exists")
        info["latency_source"] = lat_src
        info["split"] = metrics.get("split")

        if is_pilot and metrics.get("bottleneck_exists") is not True and not allow_killed_for_diagnose:
            errors.append("Pilot `bottleneck_exists` is false: bottleneck does not exceed profile threshold")

        # Check trace_ledger for held-out test contamination (corrupt ledger = ERROR; catches same-route reuse!)
        if trace_ledger_path and trace_ledger_path.is_file() and metrics.get("split") == "heldout_test" and isinstance(eval_ids, list):
            try:
                ledger = json.loads(trace_ledger_path.read_text(encoding="utf-8"))
                if not isinstance(ledger, dict):
                    raise ValueError("trace_ledger top-level JSON must be an object")
            except (json.JSONDecodeError, OSError, ValueError) as exc:
                errors.append(f"BLOCKED (corrupt trace ledger): could not parse {trace_ledger_path}: {exc}")
                ledger = None

            if ledger is not None:
                cur_route_id = str(metrics.get("route_id", "")).strip()
                cur_batch_id = str(metrics.get("eval_batch_id") or "").strip()
                cur_spec_sha = sha256_file(spec_path) if spec_path.is_file() else ""
                cur_eval_set = {str(x) for x in eval_ids}
                consumed_conflict: set[str] = set()
                same_route_hits = 0

                for entry in ledger.get("rounds", []):
                    if not isinstance(entry, dict):
                        continue
                    e_ids = {str(x) for x in entry.get("heldout_ids", [])}
                    if not (e_ids & cur_eval_set):
                        continue
                    e_batch = str(entry.get("eval_batch_id") or "").strip()
                    if cur_batch_id and e_batch and cur_batch_id == e_batch:
                        continue  # Explicitly paired ablation batch
                    e_route = str(entry.get("route_id", "")).strip()
                    e_spec = str(entry.get("spec_sha256", "")).strip()
                    if e_route == cur_route_id:
                        same_route_hits += 1
                        # Legitimate only for the single matching spec allocation; modified spec or duplicate entry = reuse!
                        if (e_spec and cur_spec_sha and e_spec != cur_spec_sha) or same_route_hits > 1:
                            consumed_conflict.update(e_ids & cur_eval_set)
                    else:
                        consumed_conflict.update(e_ids & cur_eval_set)

                if consumed_conflict:
                    errors.append(
                        f"BLOCKED (held-out test reuse): trace IDs already evaluated without shared eval_batch_id: {sorted(consumed_conflict)[:10]}"
                    )

    # 1. Verify PRECHECK binding (spec_sha256 match + AUDIT_PASS + tiebreak/isolation checks)
    pre_rep, pre_idx = _load_latest_audit_for_phase(route_dir, "precheck")
    if pre_rep is None:
        errors.append("missing precheck audit report (run codex-auditor --phase precheck first)")
    else:
        if pre_rep.get("verdict") != "AUDIT_PASS" or len(pre_rep.get("p0_blockers", [])) > 0:
            errors.append(
                f"precheck not passed: verdict={pre_rep.get('verdict')}, p0={len(pre_rep.get('p0_blockers', []))}"
            )
        if (pre_idx or {}).get("tiebreak_required") is True:
            errors.append("BLOCKED: precheck audit has tiebreak_required=true")
        pre_iso = (pre_idx or {}).get("isolation_violations") or pre_rep.get("_binding", {}).get("isolation_violations") or []
        if pre_iso:
            errors.append(f"BLOCKED: precheck sandbox isolation_violations={pre_iso}")
        pre_max = (pre_idx or {}).get("max_rounds")
        pre_lr = (pre_idx or {}).get("latest_round", 0)
        if isinstance(pre_max, int) and isinstance(pre_lr, int) and pre_lr > pre_max and not (pre_idx or {}).get("after_tiebreak"):
            errors.append(f"BLOCKED: precheck latest_round ({pre_lr}) exceeds max_rounds ({pre_max}) without tiebreak")
        if spec_path.is_file():
            cur_spec_sha = sha256_file(spec_path)
            bound_sha = (pre_idx or {}).get("spec_sha256") or pre_rep.get("_binding", {}).get("spec_sha256")
            if bound_sha and bound_sha != cur_spec_sha:
                errors.append(
                    f"precheck spec_sha256 mismatch (audited={bound_sha[:12]}, current={cur_spec_sha[:12]})"
                )

    # 2. Verify POSTCHECK (or bounded KILL_CHECK matching current metrics.json SHA-256)
    allow_kill_audit = kill_triggered or (bottleneck_exists is False) or is_phase0
    post_phase, post_rep, post_idx = _select_post_or_kill_audit(
        route_dir, cur_m_sha=cur_m_sha, allow_kill_check=allow_kill_audit
    )

    if post_rep is None:
        errors.append("missing postcheck (or kill_check) audit report")
    else:
        info["audit_phase"] = post_phase
        info["audit_verdict"] = post_rep.get("verdict")
        if post_rep.get("verdict") != "AUDIT_PASS":
            errors.append(f"route failed {post_phase} audit: verdict={post_rep.get('verdict')}")
        if len(post_rep.get("p0_blockers", [])) > 0:
            errors.append(f"route has {len(post_rep['p0_blockers'])} unresolved P0 blockers in {post_phase}")
        if (post_idx or {}).get("tiebreak_required") is True:
            errors.append(f"BLOCKED: {post_phase} audit has tiebreak_required=true")
        post_iso = (post_idx or {}).get("isolation_violations") or post_rep.get("_binding", {}).get("isolation_violations") or []
        if post_iso:
            errors.append(f"BLOCKED: {post_phase} sandbox isolation_violations={post_iso}")
        post_max = (post_idx or {}).get("max_rounds")
        post_lr = (post_idx or {}).get("latest_round", 0)
        if isinstance(post_max, int) and isinstance(post_lr, int) and post_lr > post_max and not (post_idx or {}).get("after_tiebreak"):
            errors.append(f"BLOCKED: {post_phase} latest_round ({post_lr}) exceeds max_rounds ({post_max}) without tiebreak")

        # Harness-authoritative reasoning effort check (do not trust model self-reported field when index/_binding has effort)
        harness_effort = (
            (post_idx or {}).get("effort")
            or post_rep.get("_binding", {}).get("effort")
            or post_rep.get("reasoning_effort")
        )
        info["audit_effort"] = harness_effort
        if require_xhigh and harness_effort not in ("xhigh", "max"):
            errors.append(
                f"final gate requires xhigh/max {post_phase} audit (harness-recorded effort={harness_effort!r})"
            )

        bound_hashes = (post_idx or {}).get("artifact_hashes") or post_rep.get("_binding", {}).get("artifact_hashes") or {}
        if isinstance(bound_hashes, dict):
            # Verify metrics.json, run.log, task_spec.md/task_spec whenever hashed
            if cur_m_sha and bound_hashes.get("metrics.json") and bound_hashes["metrics.json"] != cur_m_sha:
                errors.append(
                    f"{post_phase} metrics.json hash mismatch (audited={bound_hashes['metrics.json'][:12]}, current={cur_m_sha[:12]})"
                )
            if log_path.is_file() and bound_hashes.get("run.log"):
                cur_log_sha = sha256_file(log_path)
                if bound_hashes["run.log"] != cur_log_sha:
                    errors.append(
                        f"{post_phase} run.log hash mismatch (audited={bound_hashes['run.log'][:12]}, current={cur_log_sha[:12]})"
                    )
            spec_bound = bound_hashes.get("task_spec") or bound_hashes.get("task_spec.md")
            if spec_path.is_file() and spec_bound:
                cur_sp_sha = sha256_file(spec_path)
                if spec_bound != cur_sp_sha:
                    errors.append(
                        f"{post_phase} task_spec hash mismatch (audited={spec_bound[:12]}, current={cur_sp_sha[:12]})"
                    )

    # 3. Code SHA-256 provenance verification (bound to active job; ignores stale smoke jobs when full job exists)
    provenance_checked = False
    metrics_code_hashes: dict[str, str] = {}
    if metrics is not None and "code_sha256" in metrics and metrics["code_sha256"]:
        provenance_checked = True
        code_sha = metrics["code_sha256"]
        if isinstance(code_sha, dict):
            for fname, expected_sha in code_sha.items():
                exp = str(expected_sha).strip()
                metrics_code_hashes[Path(fname).name] = exp
                fp = route_dir / fname
                if not fp.is_file():
                    fp = route_dir / Path(fname).name
                if not fp.is_file():
                    errors.append(f"PROVENANCE_MISMATCH: metrics.json code_sha256 missing local script `{fname}`")
                else:
                    actual = sha256_file(fp)
                    if actual != exp:
                        errors.append(
                            f"PROVENANCE_MISMATCH: metrics.json code_sha256 mismatch for `{fname}` "
                            f"(metrics={exp[:12]}, snapshot={actual[:12]})"
                        )
        elif isinstance(code_sha, str):
            exp = code_sha.strip()
            code_file = metrics.get("code_file")
            if isinstance(code_file, str) and code_file.strip():
                metrics_code_hashes[Path(code_file.strip()).name] = exp
                fp = route_dir / code_file.strip()
                if not fp.is_file():
                    fp = route_dir / Path(code_file.strip()).name
                if not fp.is_file():
                    errors.append(f"PROVENANCE_MISMATCH: metrics.json code_file `{code_file}` not found in route_dir")
                else:
                    actual = sha256_file(fp)
                    if actual != exp:
                        errors.append(
                            f"PROVENANCE_MISMATCH: metrics.json code_sha256 mismatch for `{fp.name}` "
                            f"(metrics={exp[:12]}, snapshot={actual[:12]})"
                        )
            else:
                py_files = [p for p in sorted(route_dir.glob("*.py")) if p.is_file()]
                if not py_files:
                    errors.append("PROVENANCE_MISMATCH: metrics.json declares code_sha256 but no .py script found in route_dir")
                elif not any(sha256_file(p) == exp for p in py_files):
                    errors.append(
                        f"PROVENANCE_MISMATCH: metrics.json code_sha256 ({exp[:12]}) matches none of {[p.name for p in py_files]}"
                    )
        else:
            errors.append("PROVENANCE_MISMATCH: metrics.json `code_sha256` must be a string or {filename: sha256} dict")

    bridge_dir = route_dir / ".bridge"
    if bridge_dir.is_dir():
        parsed_jobs: list[tuple[Path, dict]] = []
        for job_fp in sorted(bridge_dir.glob("remote_job_*.json")):
            try:
                job_obj = json.loads(job_fp.read_text(encoding="utf-8"))
                if isinstance(job_obj, dict):
                    parsed_jobs.append((job_fp, job_obj))
            except (json.JSONDecodeError, OSError):
                continue

        if parsed_jobs:
            target_job_id = str((metrics or {}).get("job_id") or (metrics or {}).get("execution_id") or "").strip()
            selected_jobs: list[tuple[Path, dict]] = []
            if target_job_id:
                selected_jobs = [
                    (fp, j) for fp, j in parsed_jobs
                    if str(j.get("job_id", "")).strip() == target_job_id
                    or str(j.get("execution_id", "")).strip() == target_job_id
                ]
                if not selected_jobs:
                    errors.append(
                        f"PROVENANCE_MISMATCH: metrics.json references job_id/execution_id={target_job_id!r}, "
                        "which matches no .bridge/remote_job_*.json"
                    )
            else:
                def _is_smoke_or_dead(j: dict, fp: Path) -> bool:
                    jname = f"{j.get('job_name', '')} {fp.stem}".lower()
                    st = str(j.get("status", "")).lower()
                    return ("smoke" in jname) or (st in ("killed", "lost"))

                non_smoke = [(fp, j) for fp, j in parsed_jobs if not _is_smoke_or_dead(j, fp)]
                candidates = non_smoke if non_smoke else parsed_jobs
                if metrics_code_hashes:
                    sha_matched = [
                        (fp, j) for fp, j in candidates
                        if isinstance(j.get("bound_files"), dict)
                        and any(j["bound_files"].get(fn) == sh for fn, sh in metrics_code_hashes.items())
                    ]
                    if sha_matched:
                        candidates = sha_matched
                # Pick latest job by submitted_utc (fallback to mtime)
                candidates.sort(
                    key=lambda pair: (
                        str(pair[1].get("submitted_utc") or ""),
                        pair[0].stat().st_mtime,
                    )
                )
                selected_jobs = [candidates[-1]]

            for job_fp, job in selected_jobs:
                bound_files = job.get("bound_files")
                if not isinstance(bound_files, dict) or not bound_files:
                    msg = f"UNBOUND remote job `{job_fp.name}` has no --bind-files code SHA-256"
                    if require_provenance:
                        errors.append(f"PROVENANCE_MISMATCH: {msg}")
                    else:
                        warnings.append(msg)
                    continue
                provenance_checked = True
                prov_status = job.get("provenance_status")
                if prov_status == "PROVENANCE_MISMATCH":
                    errors.append(
                        f"PROVENANCE_MISMATCH in {job_fp.name}: {job.get('provenance_mismatches', [])}"
                    )
                remote_hashes = job.get("remote_code_hashes") or {}
                for fname, expected_sha in bound_files.items():
                    exp = str(expected_sha).strip()
                    if remote_hashes:
                        r_sha = remote_hashes.get(fname)
                        if r_sha != exp:
                            errors.append(
                                f"PROVENANCE_MISMATCH in {job_fp.name}: `{fname}` remote={str(r_sha)[:12]} != bound={exp[:12]}"
                            )
                    local_fp = route_dir / fname
                    if local_fp.is_file():
                        l_sha = sha256_file(local_fp)
                        if l_sha != exp:
                            errors.append(
                                f"PROVENANCE_MISMATCH in {job_fp.name}: `{fname}` snapshot={l_sha[:12]} != bound={exp[:12]}"
                            )
                    elif not remote_hashes:
                        errors.append(
                            f"PROVENANCE_MISMATCH in {job_fp.name}: bound file `{fname}` absent locally and unverified remotely"
                        )

    if require_provenance and not provenance_checked:
        errors.append("PROVENANCE_MISMATCH: --require-provenance enabled but route has no code_sha256 or bound remote_job")
    if provenance_checked:
        info["code_provenance_checked"] = True

    return errors, warnings, info


def discover_route_dirs(checkpoint_path: Path, stage_dir: Path | None) -> list[Path]:
    base = stage_dir if stage_dir is not None else checkpoint_path.parent
    discovered: list[Path] = []

    if (base / "metrics.json").is_file() or (base / "task_spec.md").is_file():
        discovered.append(base)

    for child in sorted(base.iterdir()):
        if child.is_dir() and not child.name.startswith("."):
            if child.name.startswith("route_") or (child / "task_spec.md").is_file() or (child / "metrics.json").is_file():
                discovered.append(child)

    # For final/CHECKPOINT.md, look at sibling round3 / round2 / round1 route dirs if final/ itself has none
    if not discovered and base.name == "final":
        run_root = base.parent
        for stage_name in ("round3", "round2", "round1"):
            sd = run_root / stage_name
            if sd.is_dir():
                found = [
                    c for c in sorted(sd.iterdir())
                    if c.is_dir() and ((c / "metrics.json").is_file() or (c / "task_spec.md").is_file())
                ]
                if found:
                    discovered.extend(found)
                    break

    return discovered


def check_checkpoint_prose_and_tables(cp_text: str) -> list[str]:
    errors: list[str] = []

    placeholders = sorted(set(PLACEHOLDER_RE.findall(cp_text)))
    if placeholders:
        errors.append(f"unfilled placeholders in CHECKPOINT.md: {placeholders}")

    # Strip headings, comments, blockquotes, and markdown table separators to detect blank templates
    non_stub_lines = []
    for line in cp_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(">") or s in ("---", "***"):
            continue
        if re.fullmatch(r"\|[\s:\-|]+\|", s):
            continue
        # Ignore empty bullet stubs like "- **Field**：" or "- "
        if re.fullmatch(r"[-*]\s*(?:\*\*[^*]+\*\*\s*[:：]?\s*)?(?:\*\([^)]*\)\*)?\s*", s):
            continue
        # Ignore table rows where all data cells after column 1 are empty
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 3 and all(c in ("", "—", "-") for c in cells[2:]):
                continue
        non_stub_lines.append(s)

    substantive_chars = sum(len(x) for x in non_stub_lines)
    if substantive_chars < 200:
        errors.append(
            f"CHECKPOINT.md appears to be an empty/unfilled template (only {substantive_chars} substantive chars; min 200)"
        )

    # Check hype / exaggeration lint on body prose only (ignore blockquotes `>` and fenced code blocks
    # so template instruction blockquotes never self-block valid checkpoints).
    body_lines: list[str] = []
    in_code_fence = False
    for line in cp_text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence or s.startswith(">"):
            continue
        body_lines.append(line)
    body_text = re.sub(r"<!--.*?-->", "", "\n".join(body_lines), flags=re.DOTALL)
    for pat, label in HYPE_PATTERNS:
        m = pat.search(body_text)
        if m:
            errors.append(f"CHECKPOINT.md hype-word lint violation ({label}): {m.group(0)!r}")

    return errors


def check_checkpoint(
    checkpoint_path: Path,
    route_dirs: list[Path],
    stage_dir: Path | None,
    artifacts: list[Path],
    max_chars: int,
    require_xhigh: bool,
    intent: str,
    trace_ledger_path: Path | None,
    require_provenance: bool = False,
) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    total_chars = 0

    if not checkpoint_path.is_file():
        return [f"checkpoint file not found: {checkpoint_path}"], warnings, {}

    cp_text = checkpoint_path.read_text(encoding="utf-8")
    total_chars += len(cp_text)
    errors.extend(check_checkpoint_prose_and_tables(cp_text))

    for ap in artifacts:
        if not ap.is_file():
            errors.append(f"attached artifact not found: {ap}")
        else:
            total_chars += len(ap.read_text(encoding="utf-8"))

    if total_chars > max_chars:
        errors.append(f"total Opus gatekeeper payload ({total_chars} chars) exceeds cap ({max_chars} chars)")

    resolved_routes = route_dirs if route_dirs else discover_route_dirs(checkpoint_path, stage_dir)
    if not resolved_routes:
        errors.append(
            "BLOCKED (zero-route bypass prevented): no route directories found or provided for checkpoint"
        )

    promotable_routes: list[str] = []
    audited_rejected_routes: list[str] = []
    killed_routes: list[str] = []

    for rd in resolved_routes:
        r_err, r_warn, r_info = check_route(
            rd,
            require_xhigh=require_xhigh,
            allow_killed_for_diagnose=(intent == "diagnose"),
            trace_ledger_path=trace_ledger_path,
            require_provenance=require_provenance,
        )
        warnings.extend([f"[{rd.name}] {w}" for w in r_warn])
        if r_info.get("kill_condition_triggered"):
            killed_routes.append(rd.name)

        if intent == "promote":
            if r_info.get("is_phase0"):
                r_err = list(r_err) + ["BLOCKED: phase0 bottleneck probe cannot promote a method stage"]
            if r_err:
                errors.extend([f"[{rd.name}] {e}" for e in r_err])
                audited_rejected_routes.append(rd.name)
            elif not r_info.get("kill_condition_triggered") and not r_info.get("promotion_ineligible"):
                promotable_routes.append(rd.name)
        else:
            # Diagnose mode: allow AUDIT_REJECT / KILLED routes for root-cause analysis,
            # but still require files to exist and checkpoint to declare diagnosis intent.
            if r_err:
                audited_rejected_routes.append(rd.name)
                warnings.extend([f"[{rd.name} (diagnose)] {e}" for e in r_err])

    if intent == "promote" and resolved_routes and not promotable_routes:
        errors.append(
            "BLOCKED (cannot promote): at least 1 route must be AUDIT_PASS with kill_condition_triggered=false "
            "(use `--intent diagnose` to run failure attribution / PIVOT / DISCARD only)"
        )
    if intent == "diagnose":
        if "diagnos" not in cp_text.lower() and "诊断" not in cp_text and "pivot" not in cp_text.lower():
            errors.append("diagnose-intent CHECKPOINT.md must explicitly declare DIAGNOSIS / 诊断 / PIVOT mode")

    meta = {
        "intent": intent,
        "checkpoint_sha256": sha256_file(checkpoint_path),
        "total_payload_chars": total_chars,
        "max_chars": max_chars,
        "discovered_routes": [str(r) for r in resolved_routes],
        "promotable_routes": promotable_routes,
        "killed_routes": killed_routes,
        "rejected_or_failed_routes": audited_rejected_routes,
    }
    return errors, warnings, meta


def check_replan_constraints(
    replan_path: Path,
    opus_verdict_path: Path,
    trace_ledger_path: Path | None,
) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    if not replan_path.is_file():
        return [f"replan JSON not found: {replan_path}"], warnings, {}
    if not opus_verdict_path.is_file():
        return [f"opus verdict JSON not found: {opus_verdict_path}"], warnings, {}

    replan = json.loads(replan_path.read_text(encoding="utf-8"))
    opus = json.loads(opus_verdict_path.read_text(encoding="utf-8"))

    expected_sha = sha256_file(opus_verdict_path)
    bound_sha = replan.get("_binding", {}).get("opus_verdict_sha256")
    if bound_sha != expected_sha:
        errors.append(
            f"BLOCKED: replan was not generated with --opus-verdict bound to {opus_verdict_path.name} "
            f"(bound={bound_sha}, expected={expected_sha[:12]})"
        )

    replan_blob = json.dumps(replan, ensure_ascii=False).lower()
    req_kills = opus.get("required_kill_thresholds", [])
    if req_kills:
        # Verify at least iso-budget / equal-budget language inherited when Opus demanded it
        opus_blob = " ".join(str(x) for x in req_kills + opus.get("hard_constraints_for_next_round", [])).lower()
        if any(k in opus_blob for k in ("iso-byte", "iso-budget", "equal budget", "等字节", "等预算")):
            if not any(k in replan_blob for k in ("iso-byte", "iso-budget", "equal budget", "equal-byte", "same byte", "等字节", "等预算")):
                errors.append("BLOCKED: Opus required iso-budget/iso-byte constraints, but replan omits them")

    if trace_ledger_path and trace_ledger_path.is_file():
        ledger = json.loads(trace_ledger_path.read_text(encoding="utf-8"))
        consumed = [str(x) for x in ledger.get("consumed_heldout_ids", [])]
        # Flag explicit range or ID reuse in proposed_routes text
        routes_text = json.dumps(replan.get("proposed_routes", []), ensure_ascii=False)
        reused = [cid for cid in consumed if re.search(rf"\b{re.escape(cid)}\b", routes_text)]
        if reused:
            errors.append(f"BLOCKED: replan proposes reusing already-consumed held-out trace IDs: {reused[:10]}")

    return errors, warnings, {"opus_verdict_sha256": expected_sha, "bound_sha256": bound_sha}


LINT_IGNORE_DIRS = {"__pycache__", ".git", ".venv", "venv", "node_modules", ".bridge"}
TIMER_FUNCS = {"perf_counter", "perf_counter_ns", "monotonic", "monotonic_ns"}
CONTEXT_SLICE_VAR_RE = re.compile(
    r"(?:^|_)(prompt|prompts|input_ids|inputs|prompt_ids|p_ids|ctx|ctx_ids|context|tokens|token_ids|"
    r"turn|turn_text|turns|content|assistant|assistant_text|history|messages|dialogue|memory_text|query_ids)(?:$|_)",
    re.IGNORECASE,
)
PREVIEW_VAR_RE = re.compile(
    r"(?:stderr|stdout|log|preview|snippet|summary|repr|err|msg|trace|pred|answer_preview|sample_str)",
    re.IGNORECASE,
)
LOGGING_CALL_NAMES = {"print", "debug", "info", "warning", "warn", "error", "exception", "critical", "write"}


def _call_name(node: ast.Call) -> tuple[str | None, str | None]:
    """Return (qualifier_or_none, attr_or_func_name) for an AST Call."""
    fn = node.func
    if isinstance(fn, ast.Attribute):
        qual = fn.value.id if isinstance(fn.value, ast.Name) else None
        return qual, fn.attr
    if isinstance(fn, ast.Name):
        return None, fn.id
    return None, None


def _collect_scope_calls(body: list[ast.stmt]) -> list[tuple[int, int, str | None, str | None]]:
    """Collect calls inside a function/module scope without descending into nested defs/classes."""
    calls: list[tuple[int, int, str | None, str | None]] = []

    def _visit(node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return
        if isinstance(node, ast.Call):
            qual, name = _call_name(node)
            calls.append((getattr(node, "lineno", 0), getattr(node, "col_offset", 0), qual, name))
        for child in ast.iter_child_nodes(node):
            _visit(child)

    for stmt in body:
        _visit(stmt)
    calls.sort(key=lambda x: (x[0], x[1]))
    return calls


def _lint_single_python_file(py_path: Path) -> list[str]:
    errors: list[str] = []
    try:
        source = py_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read {py_path}: {exc}"]
    lines = source.splitlines()

    try:
        tree = ast.parse(source, filename=str(py_path))
    except SyntaxError as exc:
        return [f"{py_path.name}:{exc.lineno}: SyntaxError: {exc.msg}"]

    def _line_ignored(lineno: int, marker: str) -> bool:
        if 1 <= lineno <= len(lines) and marker in lines[lineno - 1]:
            return True
        return False

    # PIT-01: meta -> to_empty() + load_state_dict() without rotary_emb / inv_freq reconstruction
    has_to_empty = False
    has_load_state_dict = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            _, cname = _call_name(node)
            if cname == "to_empty":
                has_to_empty = True
            elif cname == "load_state_dict":
                has_load_state_dict = True
    if (
        has_to_empty
        and has_load_state_dict
        and "rotary_emb" not in source
        and "inv_freq" not in source
        and "lint: ignore-rotary-emb" not in source
    ):
        errors.append(
            f"[PIT-01:meta_to_empty_missing_rotary_emb] {py_path.name}: calls .to_empty() and .load_state_dict() "
            "without rotary_emb / inv_freq reconstruction"
        )

    # PIT-02: tracemalloc active or interleaved inside perf_counter()/monotonic() timing scope
    scopes: list[tuple[str, list[ast.stmt]]] = [("<module>", tree.body)]
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scopes.append((node.name, node.body))

    if "lint: ignore-tracemalloc-timing" not in source:
        for scope_name, body in scopes:
            calls = _collect_scope_calls(body)
            tm_active = False
            saw_tm_start = False
            timer_lines: list[int] = []
            tm_inspect_lines: list[int] = []
            reported_scope = False
            for lineno, _, qual, cname in calls:
                if _line_ignored(lineno, "lint: ignore-tracemalloc-timing"):
                    continue
                if qual == "tracemalloc" and cname == "start":
                    tm_active = True
                    saw_tm_start = True
                elif qual == "tracemalloc" and cname == "stop":
                    tm_active = False
                elif qual == "tracemalloc" and cname in ("get_traced_memory", "reset_peak"):
                    tm_inspect_lines.append(lineno)
                elif cname in TIMER_FUNCS:
                    timer_lines.append(lineno)
                    if tm_active and not reported_scope:
                        errors.append(
                            f"[PIT-02:tracemalloc_in_latency_timing] {py_path.name}:{lineno} ({scope_name}): "
                            f"`{cname}()` called while `tracemalloc.start()` is active"
                        )
                        reported_scope = True
            if not reported_scope and not saw_tm_start and len(timer_lines) >= 2 and tm_inspect_lines:
                first_t, last_t = min(timer_lines), max(timer_lines)
                for tm_ln in tm_inspect_lines:
                    if first_t < tm_ln < last_t:
                        errors.append(
                            f"[PIT-02:tracemalloc_in_latency_timing] {py_path.name}:{tm_ln} ({scope_name}): "
                            "`tracemalloc.get_traced_memory()/reset_peak()` interleaved inside latency timing window"
                        )
                        break

    # PIT-03: implicit truncation=True or hardcoded prefix slice [:N] on prompt/turn/token/content
    # Track AST nodes inside print/logging calls so preview slicing in logs is not flagged.
    parent_map: dict[ast.AST, ast.AST] = {}
    for pnode in ast.walk(tree):
        for child in ast.iter_child_nodes(pnode):
            parent_map[child] = pnode

    def _inside_logging_call(node: ast.AST) -> bool:
        cur = parent_map.get(node)
        while cur is not None:
            if isinstance(cur, ast.Call):
                _, cname = _call_name(cur)
                if cname in LOGGING_CALL_NAMES:
                    return True
            cur = parent_map.get(cur)
        return False

    for node in ast.walk(tree):
        lineno = getattr(node, "lineno", 0)
        if _line_ignored(lineno, "lint: ignore-truncation"):
            continue
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg == "truncation" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    errors.append(
                        f"[PIT-03:implicit_truncation_or_fixed_slice] {py_path.name}:{lineno}: "
                        "implicit `truncation=True` risks silently clipping newest context"
                    )
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
            sl = node.slice
            is_prefix_slice = (
                (sl.lower is None or (isinstance(sl.lower, ast.Constant) and sl.lower.value == 0))
                and isinstance(sl.upper, ast.Constant)
                and isinstance(sl.upper.value, int)
                and not isinstance(sl.upper.value, bool)
                and 0 < sl.upper.value <= 8192
            )
            if not is_prefix_slice or _inside_logging_call(node):
                continue
            val = node.value
            if isinstance(val, ast.Call):
                _, cname = _call_name(val)
                if cname == "encode":
                    errors.append(
                        f"[PIT-03:implicit_truncation_or_fixed_slice] {py_path.name}:{lineno}: "
                        f"hardcoded prefix slice `[:{sl.upper.value}]` on `.encode(...)`"
                    )
            else:
                vname = None
                if isinstance(val, ast.Name):
                    vname = val.id
                elif isinstance(val, ast.Attribute):
                    vname = val.attr
                if vname and CONTEXT_SLICE_VAR_RE.search(vname) and not PREVIEW_VAR_RE.search(vname):
                    errors.append(
                        f"[PIT-03:implicit_truncation_or_fixed_slice] {py_path.name}:{lineno}: "
                        f"hardcoded prefix slice `{vname}[:{sl.upper.value}]` risks truncating newest context"
                    )

    return errors


def check_code_lint(target: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    if not target.exists():
        return [f"code_lint target not found: {target}"], warnings, {}

    py_files: list[Path] = []
    if target.is_file():
        if target.suffix != ".py":
            return [f"code_lint target is not a .py file: {target}"], warnings, {}
        py_files = [target]
    else:
        for p in sorted(target.rglob("*.py")):
            if any(part in LINT_IGNORE_DIRS for part in p.relative_to(target).parts):
                continue
            py_files.append(p)

    if not py_files:
        return [f"no .py files found under code_lint target: {target}"], warnings, {"checked_files": []}

    for pf in py_files:
        errors.extend(_lint_single_python_file(pf))

    return errors, warnings, {"checked_files": [str(p) for p in py_files], "file_count": len(py_files)}


VALID_SCOOP_SOURCES = {"arxiv", "scholar_web", "venue_proceedings", "own_bib", "local_library"}
EXTERNAL_SCOOP_SOURCES = {"arxiv", "scholar_web", "venue_proceedings"}
VALID_SCOOP_SEVERITIES = ("LOW", "MEDIUM", "HIGH", "FATAL")
SCOOP_SEV_RANK = {sev: idx for idx, sev in enumerate(VALID_SCOOP_SEVERITIES)}
VALID_SCOOP_VERDICTS = {"CLEAR", "DIFFERENTIATE", "SCOOPED_KILL"}
VALID_DIFF_ACTIONS = {"DELETE", "NARROW", "REFRAME"}
SCOOP_PLACEHOLDER_RE = re.compile(
    r"^(?:tbd|n/?a|none|null|unknown|todo|placeholder|xxx|\.\.\.|-+|—+)$",
    re.IGNORECASE,
)
SCOOP_CITATION_RE = re.compile(
    r"(?:\b\d{4}\.\d{4,5}(?:v\d+)?\b"
    r"|\b10\.\d{4,9}/\S+"
    r"|https?://\S+"
    r"|\b[A-Za-z][A-Za-z\-/]{1,20}(?:[\s\-]?(?:19|20)\d{2}|\s?['’\-]\d{2})\b)"
)
SCOOP_SELF_CITE_RE = re.compile(
    r"\b(?:own[_\s-]?paper|in[_\s-]?submission|under\s+review|unpublished)\b",
    re.IGNORECASE,
)


def _is_placeholder_text(text: str) -> bool:
    s = text.strip()
    return not s or bool(SCOOP_PLACEHOLDER_RE.fullmatch(s)) or bool(PLACEHOLDER_RE.search(s))


def _parse_iso_utc(raw: object) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    val = raw.strip()
    if val.endswith("Z"):
        val = val[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(val)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(timezone.utc)


def check_scoop_check(
    scoop_path: Path,
    allow_killed: bool = False,
    expected_idea_id: str | None = None,
    max_age_days: int | None = None,
    legacy_compat: bool = False,
) -> tuple[list[str], list[str], dict]:
    """Enforce calibrated Stage 1D targeted prior-art / per-module scoop-check gate.

    Severity calibration:
      - LOW: Same broad domain or shared standard substrate (never kills; CLEAR allowed).
      - MEDIUM: Same mechanism family on one module with different setting/constraint (forces DIFFERENTIATE).
      - HIGH: Same mechanism, setting, and module (forces DELETE/NARROW; HIGH on every core module forces SCOOPED_KILL).
      - FATAL: Prior work already builds the combined system (forces SCOOPED_KILL).
    """
    schema_errors: list[str] = []
    warnings: list[str] = []
    meta: dict = {"schema_valid": False}

    if not scoop_path.is_file():
        return [f"scoop_check file not found: {scoop_path}"], warnings, meta

    try:
        data = json.loads(scoop_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {scoop_path}: {exc}"], warnings, meta

    if not isinstance(data, dict):
        return ["scoop_check top-level JSON must be an object"], warnings, meta

    if data.get("schema") != "scoop_check/v1":
        schema_errors.append(f"expected schema='scoop_check/v1', got {data.get('schema')!r}")

    idea_id = str(data.get("idea_id", "")).strip()
    if _is_placeholder_text(idea_id):
        schema_errors.append("missing or placeholder `idea_id`")

    parent_dir = scoop_path.parent
    is_in_run_dir = any(
        (parent_dir / marker).exists()
        for marker in ("STATE.md", "trace_ledger.json", "stage1c_seed.json", "pilot")
    )
    req_idea_id = expected_idea_id or (parent_dir.name if is_in_run_dir and scoop_path.name == "scoop_check.json" else None)
    if req_idea_id and idea_id and idea_id != req_idea_id:
        schema_errors.append(f"`idea_id` ({idea_id!r}) must match run directory name ({req_idea_id!r})")

    seed_path = parent_dir / "stage1c_seed.json"
    cand_id = data.get("candidate_id")
    if seed_path.is_file():
        try:
            seed_data = json.loads(seed_path.read_text(encoding="utf-8"))
            seed_cid = str(seed_data.get("idea_id", "")).strip()
            if seed_cid and str(cand_id or "").strip() != seed_cid:
                schema_errors.append(
                    f"`candidate_id` ({cand_id!r}) must match stage1c_seed.json idea_id ({seed_cid!r})"
                )
        except (json.JSONDecodeError, OSError):
            warnings.append(f"could not parse {seed_path} for candidate_id binding")
    elif cand_id is not None and (not isinstance(cand_id, str) or _is_placeholder_text(cand_id)):
        schema_errors.append("`candidate_id` must be a non-empty string when provided")

    checked_dt = _parse_iso_utc(data.get("checked_utc"))
    age_days: float | None = None
    if checked_dt is None:
        schema_errors.append("`checked_utc` must be a valid ISO-8601 UTC timestamp (e.g. 2026-12-08T10:00:00Z)")
    else:
        now_utc = datetime.now(timezone.utc)
        if checked_dt > now_utc + timedelta(minutes=5):
            schema_errors.append(
                f"BLOCKED_SCOOP_FUTURE_TIMESTAMP: `checked_utc` ({data.get('checked_utc')}) is in the future"
            )
        age_days = round((now_utc - checked_dt).total_seconds() / 86400.0, 2)
        if max_age_days is not None and age_days > max_age_days:
            schema_errors.append(
                f"BLOCKED_SCOOP_STALE: scoop_check `checked_utc` is {age_days:.1f} days old (max {max_age_days} days)"
            )

    # Checked core modules (1..3 unique IDs, no standard substrates)
    raw_modules = data.get("checked_modules")
    core_ids: list[str] = []
    core_id_set: set[str] = set()
    if not isinstance(raw_modules, list) or not (1 <= len(raw_modules) <= 3):
        schema_errors.append("`checked_modules` must be a list of 1 to 3 core module objects")
    else:
        for idx, mod in enumerate(raw_modules):
            if not isinstance(mod, dict):
                schema_errors.append(f"checked_modules[{idx}] must be an object")
                continue
            mid = str(mod.get("id", "")).strip()
            mech = str(mod.get("mechanism", "")).strip()
            if _is_placeholder_text(mid) or mid == "combined_system":
                schema_errors.append(f"checked_modules[{idx}] has invalid `id`: {mid!r}")
                continue
            if mid in core_id_set:
                schema_errors.append(f"duplicate module id in `checked_modules`: {mid!r}")
                continue
            if _is_placeholder_text(mech) or len(mech) < 15:
                schema_errors.append(f"checked_modules[{idx}] (`{mid}`) `mechanism` must be >= 15 non-placeholder chars")
            core_ids.append(mid)
            core_id_set.add(mid)

    # Anti-rubber-stamp: queries_run >= len(checked_modules) + 1 distinct >=3-token queries
    raw_queries = data.get("queries_run")
    min_queries = len(core_ids) + 1 if core_ids else 2
    if not isinstance(raw_queries, list):
        schema_errors.append("`queries_run` must be a list of search query strings")
    else:
        seen_q: set[str] = set()
        valid_q = 0
        for idx, q in enumerate(raw_queries):
            if not isinstance(q, str) or _is_placeholder_text(q):
                schema_errors.append(f"queries_run[{idx}] is empty or placeholder")
                continue
            norm = " ".join(q.strip().lower().split())
            if len(norm.split()) < 3:
                schema_errors.append(f"queries_run[{idx}] must have at least 3 tokens: {q!r}")
                continue
            if norm in seen_q:
                schema_errors.append(f"duplicate query in `queries_run`: {q!r}")
                continue
            seen_q.add(norm)
            valid_q += 1
        if valid_q < min_queries:
            schema_errors.append(
                f"`queries_run` requires at least {min_queries} distinct >=3-token queries "
                f"(>= 1 per checked module + combined system), got {valid_q}"
            )

    # Anti-rubber-stamp: sources_checked must cover own_bib + >=1 live external source
    raw_sources = data.get("sources_checked")
    if not isinstance(raw_sources, list) or not raw_sources:
        schema_errors.append("`sources_checked` must be a non-empty list")
    else:
        src_set = {str(s).strip() for s in raw_sources if isinstance(s, str) and str(s).strip()}
        unknown_src = sorted(src_set - VALID_SCOOP_SOURCES)
        if unknown_src:
            schema_errors.append(
                f"`sources_checked` contains unknown sources {unknown_src} (valid: {sorted(VALID_SCOOP_SOURCES)})"
            )
        if "own_bib" not in src_set:
            schema_errors.append("`sources_checked` must include `own_bib` (check group/user bibliography for self & known collisions)")
        if not (src_set & EXTERNAL_SCOOP_SOURCES):
            schema_errors.append(
                f"`sources_checked` must include at least one external search source from {sorted(EXTERNAL_SCOOP_SOURCES)}"
            )

    # Module collisions & nearest-neighbour coverage
    valid_targets = core_id_set | {"combined_system"}
    raw_collisions = data.get("module_collisions")
    valid_collisions: list[dict] = []
    covered_targets: set[str] = set()
    if not isinstance(raw_collisions, list) or not raw_collisions:
        schema_errors.append("`module_collisions` must be a non-empty list (name nearest neighbour for every module + combined_system)")
    else:
        for idx, col in enumerate(raw_collisions):
            if not isinstance(col, dict):
                schema_errors.append(f"module_collisions[{idx}] must be an object")
                continue
            missing_keys = [
                k for k in ("module", "title", "venue_or_arxiv", "overlap_mechanism", "severity", "self_overlap")
                if k not in col
            ]
            if missing_keys:
                schema_errors.append(f"module_collisions[{idx}] missing required keys: {missing_keys}")
                continue
            mod_name = str(col["module"]).strip()
            title = str(col["title"]).strip()
            cite = str(col["venue_or_arxiv"]).strip()
            overlap = str(col["overlap_mechanism"]).strip()
            sev = col["severity"]
            self_ov = col["self_overlap"]

            if mod_name not in valid_targets:
                schema_errors.append(
                    f"module_collisions[{idx}] targets unknown module {mod_name!r} "
                    f"(must be one of {sorted(valid_targets)}; standard substrates cannot be targets)"
                )
                continue
            if _is_placeholder_text(title):
                schema_errors.append(f"module_collisions[{idx}] has missing/placeholder `title`")
            if _is_placeholder_text(cite):
                schema_errors.append(f"module_collisions[{idx}] has missing/placeholder `venue_or_arxiv`")
            if _is_placeholder_text(overlap):
                schema_errors.append(f"module_collisions[{idx}] has missing/placeholder `overlap_mechanism`")
            if sev not in SCOOP_SEV_RANK:
                schema_errors.append(
                    f"module_collisions[{idx}] invalid severity={sev!r} (expected {list(VALID_SCOOP_SEVERITIES)})"
                )
                continue
            if not isinstance(self_ov, bool):
                schema_errors.append(f"module_collisions[{idx}] `self_overlap` must be boolean")

            if sev in ("HIGH", "FATAL"):
                cite_ok = bool(SCOOP_CITATION_RE.search(cite)) or (self_ov is True and bool(SCOOP_SELF_CITE_RE.search(cite)))
                if not cite_ok:
                    schema_errors.append(
                        f"module_collisions[{idx}] ({sev} on `{mod_name}`) requires verifiable citation "
                        f"(arXiv ID, DOI, URL, or Venue+Year) in `venue_or_arxiv`, got {cite!r}"
                    )
                if len(overlap) < 40:
                    schema_errors.append(
                        f"module_collisions[{idx}] ({sev} on `{mod_name}`) `overlap_mechanism` must be >= 40 chars"
                    )

            covered_targets.add(mod_name)
            valid_collisions.append({
                "module": mod_name,
                "title": title,
                "venue_or_arxiv": cite,
                "overlap_mechanism": overlap,
                "severity": sev,
                "self_overlap": self_ov,
            })

    missing_nn = sorted(valid_targets - covered_targets)
    if missing_nn:
        schema_errors.append(
            f"missing nearest-neighbour collision entry for target(s): {missing_nn} "
            "(every checked module and `combined_system` must have >= 1 entry, even if LOW)"
        )

    # Truth-table consistency & differentiation_plan enforcement
    verdict = data.get("verdict")
    if verdict not in VALID_SCOOP_VERDICTS:
        schema_errors.append(f"invalid `verdict`={verdict!r} (expected {sorted(VALID_SCOOP_VERDICTS)})")

    has_fatal = any(c["severity"] == "FATAL" for c in valid_collisions)
    high_core_modules = {c["module"] for c in valid_collisions if c["severity"] == "HIGH" and c["module"] in core_id_set}
    all_core_high = bool(core_id_set) and (high_core_modules == core_id_set)
    must_kill = has_fatal or all_core_high
    max_rank = max((SCOOP_SEV_RANK[c["severity"]] for c in valid_collisions), default=-1)
    max_sev = VALID_SCOOP_SEVERITIES[max_rank] if max_rank >= 0 else None

    if verdict in VALID_SCOOP_VERDICTS and valid_collisions:
        if must_kill and verdict != "SCOOPED_KILL":
            schema_errors.append(
                f"inconsistent verdict={verdict!r}: must be 'SCOOPED_KILL' when any FATAL collision "
                f"or HIGH on every core module exists (has_fatal={has_fatal}, all_core_high={all_core_high})"
            )
        elif not must_kill:
            if verdict == "SCOOPED_KILL":
                schema_errors.append(
                    "false-kill guard: `SCOOPED_KILL` is forbidden unless there is >= 1 FATAL collision "
                    "or HIGH on every core module"
                )
            elif max_sev in ("MEDIUM", "HIGH") and verdict == "CLEAR":
                schema_errors.append(
                    f"inconsistent verdict='CLEAR': highest collision severity is {max_sev}, which requires 'DIFFERENTIATE'"
                )

    if verdict == "DIFFERENTIATE":
        raw_plan = data.get("differentiation_plan")
        plan_items: list[dict] = []
        if not isinstance(raw_plan, list) or not raw_plan:
            schema_errors.append("`verdict='DIFFERENTIATE'` requires a non-empty `differentiation_plan` list")
        else:
            for idx, item in enumerate(raw_plan):
                if not isinstance(item, dict):
                    schema_errors.append(f"differentiation_plan[{idx}] must be an object")
                    continue
                pmod = str(item.get("module", "")).strip()
                pagainst = str(item.get("against", "")).strip()
                paction = item.get("action")
                pdelta = str(item.get("delta", "")).strip()
                if pmod not in valid_targets:
                    schema_errors.append(f"differentiation_plan[{idx}] targets unknown module {pmod!r}")
                if _is_placeholder_text(pagainst):
                    schema_errors.append(f"differentiation_plan[{idx}] missing/placeholder `against` title")
                if paction not in VALID_DIFF_ACTIONS:
                    schema_errors.append(
                        f"differentiation_plan[{idx}] invalid action={paction!r} (allowed: {sorted(VALID_DIFF_ACTIONS)}; no REPLACE)"
                    )
                if _is_placeholder_text(pdelta) or len(pdelta) < 30:
                    schema_errors.append(f"differentiation_plan[{idx}] `delta` must be >= 30 non-placeholder chars")
                plan_items.append({
                    "module": pmod,
                    "against": pagainst.lower(),
                    "action": paction,
                    "delta": pdelta,
                })

            for col in valid_collisions:
                if col["severity"] not in ("MEDIUM", "HIGH"):
                    continue
                matches = [
                    p for p in plan_items
                    if p["module"] == col["module"] and p["against"] == col["title"].lower()
                ]
                if not matches:
                    schema_errors.append(
                        f"unaddressed {col['severity']} collision on `{col['module']}` against {col['title']!r}: "
                        "add matching entry in `differentiation_plan`"
                    )
                elif col["severity"] == "HIGH" and not any(p["action"] in ("DELETE", "NARROW") for p in matches):
                    schema_errors.append(
                        f"HIGH collision on `{col['module']}` against {col['title']!r} requires action DELETE or NARROW "
                        f"(got {[p['action'] for p in matches]})"
                    )

    # Post-literature check: why closely related work cannot be simply adapted (required in FMC v2.0; optional under --legacy-compat)
    raw_adapt = data.get("simple_adaptation_barriers")
    valid_adapt_count = 0
    if raw_adapt is None:
        msg = "missing `simple_adaptation_barriers` explaining why nearest-neighbour closely related work cannot be simply adapted"
        if legacy_compat:
            warnings.append(msg)
        else:
            schema_errors.append(f"BLOCKED: {msg}")
    elif not isinstance(raw_adapt, list) or not raw_adapt:
        schema_errors.append("`simple_adaptation_barriers` must be a non-empty list")
    else:
        for idx, ab in enumerate(raw_adapt):
            if not isinstance(ab, dict):
                schema_errors.append(f"simple_adaptation_barriers[{idx}] must be an object")
                continue
            pw = str(ab.get("prior_work", "")).strip()
            na = str(ab.get("naive_adaptation", "")).strip()
            wf = str(ab.get("why_adaptation_fails", "")).strip()
            if _is_placeholder_text(pw):
                schema_errors.append(f"simple_adaptation_barriers[{idx}] missing/placeholder `prior_work`")
            if _is_placeholder_text(na) or len(na) < 15:
                schema_errors.append(f"simple_adaptation_barriers[{idx}] `naive_adaptation` must be >= 15 non-placeholder chars")
            if _is_placeholder_text(wf) or len(wf) < 30:
                schema_errors.append(f"simple_adaptation_barriers[{idx}] `why_adaptation_fails` must be >= 30 non-placeholder chars")
            valid_adapt_count += 1

    # Summary & hype-word lint
    summary = str(data.get("summary", "")).strip()
    if _is_placeholder_text(summary):
        schema_errors.append("missing or placeholder `summary`")
    else:
        for pat, label in HYPE_PATTERNS:
            m = pat.search(summary)
            if m:
                schema_errors.append(f"scoop_check summary hype-word lint violation ({label}): {m.group(0)!r}")

    schema_valid = len(schema_errors) == 0
    errors = list(schema_errors)
    if (verdict == "SCOOPED_KILL" or must_kill) and not allow_killed:
        errors.append(
            "BLOCKED_SCOOPED_KILL: idea is scooped by cited prior art (verdict=SCOOPED_KILL / FATAL or all-core HIGH); "
            "GPU dispatch forbidden — archive with `advance_stage.py record-negative` instead"
        )

    meta = {
        "schema_valid": schema_valid,
        "idea_id": idea_id,
        "verdict": verdict,
        "max_severity": max_sev,
        "checked_utc": data.get("checked_utc"),
        "age_days": age_days,
        "checked_module_ids": core_ids,
        "collision_count": len(valid_collisions),
        "simple_adaptation_barriers_count": valid_adapt_count,
        "must_kill": must_kill,
    }
    return errors, warnings, meta


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic v2 guardrail checks for Mobile + Agent Auto-Research Harness."
    )
    parser.add_argument(
        "--mode",
        required=True,
        choices=[
            "source_brief",
            "stage1c",
            "scoop_check",
            "spec_fairness",
            "spec",
            "route",
            "code_lint",
            "checkpoint",
            "replan_constraints",
        ],
        help="Guardrail mode to run.",
    )
    parser.add_argument("target", help="Target file or route directory.")
    parser.add_argument("--idea-id", action="append", default=[], help="(stage1c) Selected idea ID(s) to verify.")
    parser.add_argument(
        "--allow-non-server",
        action="store_true",
        help="(stage1c) Allow needs_device/needs_user_study ideas (for benchmark calibration only).",
    )
    parser.add_argument(
        "--allow-killed",
        action="store_true",
        help="(scoop_check) Validate schema/consistency only without failing exit code on a well-evidenced SCOOPED_KILL.",
    )
    parser.add_argument(
        "--expected-idea-id",
        default=None,
        help="(scoop_check) Expected run directory idea_id to bind against.",
    )
    parser.add_argument(
        "--max-age-days",
        type=int,
        default=None,
        help="(scoop_check) Optional max age in days for checked_utc before flagging BLOCKED_SCOOP_STALE.",
    )
    parser.add_argument("--is-pilot", action="store_true", help="(spec) Enforce Pilot 3-in-1 falsification rules.")
    parser.add_argument("--stage-dir", help="(checkpoint) Stage directory to auto-discover route_* subdirs.")
    parser.add_argument("--route-dir", action="append", default=[], help="(checkpoint) Explicit route directories.")
    parser.add_argument("-a", "--artifact", action="append", default=[], help="(checkpoint) Extra attached artifacts.")
    parser.add_argument("--max-chars", type=int, default=120000, help="(checkpoint) Max Opus input chars (default: 120000).")
    parser.add_argument(
        "--require-xhigh",
        action="store_true",
        help="(route/checkpoint) Require xhigh or max audit effort.",
    )
    parser.add_argument(
        "--require-provenance",
        action="store_true",
        help="(route/checkpoint) Fail if code_sha256 / bound remote_job provenance is missing or UNBOUND.",
    )
    parser.add_argument(
        "--legacy-compat",
        action="store_true",
        help="(stage1c/scoop_check) Allow legacy v1 optional fields instead of v2.0 fail-closed enforcement.",
    )
    parser.add_argument(
        "--intent",
        default="promote",
        choices=["promote", "diagnose"],
        help="(checkpoint) `promote` requires >=1 AUDIT_PASS non-killed route; `diagnose` allows failures for PIVOT/DISCARD.",
    )
    parser.add_argument("--trace-ledger", help="Optional path to run trace_ledger.json to block held-out reuse.")
    parser.add_argument("--opus-verdict", help="(replan_constraints) Opus verdict JSON to verify inheritance against.")
    args = parser.parse_args()

    target = Path(args.target).expanduser().resolve()
    ledger_path = Path(args.trace_ledger).expanduser().resolve() if args.trace_ledger else None
    warnings: list[str] = []
    extra: dict = {}

    if args.mode == "source_brief":
        errors, warnings, extra = check_source_brief(target)
    elif args.mode == "stage1c":
        errors, warnings, extra = check_stage1c(
            target,
            selected_idea_ids=args.idea_id,
            server_only=not args.allow_non_server,
            legacy_compat=args.legacy_compat,
        )
    elif args.mode == "scoop_check":
        errors, warnings, extra = check_scoop_check(
            target,
            allow_killed=args.allow_killed,
            expected_idea_id=args.expected_idea_id,
            max_age_days=args.max_age_days,
            legacy_compat=args.legacy_compat,
        )
    elif args.mode == "spec_fairness":
        errors, warnings, extra = check_spec_fairness(target)
    elif args.mode == "spec":
        errors, warnings, extra = check_spec(target, is_pilot=args.is_pilot)
    elif args.mode == "route":
        errors, warnings, extra = check_route(
            target,
            require_xhigh=args.require_xhigh,
            trace_ledger_path=ledger_path,
            require_provenance=args.require_provenance,
        )
    elif args.mode == "code_lint":
        errors, warnings, extra = check_code_lint(target)
    elif args.mode == "checkpoint":
        route_dirs = [Path(p).expanduser().resolve() for p in args.route_dir]
        artifacts = [Path(p).expanduser().resolve() for p in args.artifact]
        stage_dir = Path(args.stage_dir).expanduser().resolve() if args.stage_dir else None
        errors, warnings, extra = check_checkpoint(
            target,
            route_dirs=route_dirs,
            stage_dir=stage_dir,
            artifacts=artifacts,
            max_chars=args.max_chars,
            require_xhigh=args.require_xhigh,
            intent=args.intent,
            trace_ledger_path=ledger_path,
            require_provenance=args.require_provenance,
        )
    else:
        if not args.opus_verdict:
            sys.exit("ERROR: --mode replan_constraints requires --opus-verdict <path>")
        errors, warnings, extra = check_replan_constraints(
            target, Path(args.opus_verdict).expanduser().resolve(), trace_ledger_path=ledger_path
        )

    status = "GUARD_PASS" if not errors else "GUARD_FAIL"
    print(json.dumps({
        "tool": "check_run_guards",
        "mode": args.mode,
        "target": str(target),
        "status": status,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        **extra,
    }, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
