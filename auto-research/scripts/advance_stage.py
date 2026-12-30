#!/usr/bin/env python3
"""Unique mechanical stage-transition orchestrator for Mobile + Agent Auto-Research Harness.

Eliminates manual bypasses by binding every stage transition to deterministic guards & SHA-256 manifests:
  - `dispatch-worker`: verifies spec guard + Stage 1D scoop_check.json gate + Pilot Phase-0 bottleneck pre-gate + precheck AUDIT_PASS matching exact `spec_sha256` + one-shot held-out split lock
  - `record-negative`: logs any KILLED / DISCARD / SCOOPED route into `auto-research/negatives/` and `negatives/INDEX.md`
  - `check-gate`     : auto-discovers all stage routes, enforces promote vs. diagnose guard, writes `gate_manifest.json`
  - `run-gatekeeper` : runs `check-gate` first, then calls `agy-gatekeeper` with manifest-bound artifacts
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BRIDGE_BIN = ROOT_DIR.parent / "research-bridge" / "bin"
GUARD_SCRIPT = ROOT_DIR / "guardrails" / "check_run_guards.py"
NEGATIVES_DIR = ROOT_DIR / "negatives"
NEGATIVES_INDEX = NEGATIVES_DIR / "INDEX.md"
INVALID_RUN_STATUSES = {
    "INVALID_RUN",
    "INSUFFICIENT_EVIDENCE",
    "INCOMPLETE_NO_ADVANCE",
    "ERROR",
    "FAILED",
    "ABORTED",
    "TIMEOUT",
}
LINT_SKIP_DIRS = {"__pycache__", ".git", ".venv", "venv", "node_modules", ".bridge"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def append_call_ledger(target_dir: Path, entry: dict) -> None:
    try:
        bridge = target_dir / ".bridge"
        bridge.mkdir(parents=True, exist_ok=True)
        with (bridge / "call_ledger.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def run_guard(guard_args: list[str]) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(GUARD_SCRIPT), *guard_args],
        text=True,
        capture_output=True,
    )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        payload = {"status": "GUARD_ERROR", "stdout": proc.stdout, "stderr": proc.stderr}
    return proc.returncode, payload


def load_trace_ledger(run_dir: Path) -> tuple[Path, dict]:
    ledger_path = run_dir / "trace_ledger.json"
    if ledger_path.is_file():
        try:
            data = json.loads(ledger_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return ledger_path, data
        except json.JSONDecodeError:
            pass
    return ledger_path, {"consumed_heldout_ids": [], "rounds": []}


def find_run_root(route_dir: Path) -> Path:
    """Resolve the canonical run root, immune to stray subdirectory trace_ledger.json files."""
    cur = route_dir.resolve()
    # Pass 1: authoritative root markers (STATE.md or scoop_check.json)
    for p in [cur, *cur.parents]:
        if (p / "STATE.md").is_file() or (p / "scoop_check.json").is_file():
            return p
    # Pass 2: trace_ledger.json only if NOT inside pilot/phase0 or a route_* subdir
    for p in [cur, *cur.parents]:
        if (p / "trace_ledger.json").is_file():
            if not (p.name == "phase0" and p.parent.name == "pilot") and not p.name.startswith("route_"):
                return p
    if cur.name == "phase0" and cur.parent.name == "pilot":
        return cur.parent.parent
    if cur.parent.name in ("round1", "round2", "round3"):
        return cur.parent.parent
    return cur.parent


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


def _latest_coupling_design_utc(run_root: Path) -> datetime | None:
    candidates = [
        run_root / ".bridge" / "call_ledger.jsonl",
        run_root / "round1" / ".bridge" / "call_ledger.jsonl",
        run_root / "round2" / ".bridge" / "call_ledger.jsonl",
        run_root / "round3" / ".bridge" / "call_ledger.jsonl",
    ]
    latest: datetime | None = None
    for lp in candidates:
        if not lp.is_file():
            continue
        try:
            lines = lp.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("task_type") == "coupling_design" and rec.get("status") == "ok":
                ts = _parse_iso_utc(rec.get("timestamp_utc"))
                if ts is not None and (latest is None or ts > latest):
                    latest = ts
    return latest


def _run_has_stage1d_marker(run_root: Path) -> bool:
    state_md = run_root / "STATE.md"
    if not state_md.is_file():
        return False
    try:
        return "Stage 1D scoop_check.json" in state_md.read_text(encoding="utf-8")
    except OSError:
        return False


def cmd_dispatch_worker(args: argparse.Namespace) -> int:
    route_dir = Path(args.route_dir).expanduser().resolve()
    tf = Path(args.task_file).expanduser()
    if not tf.is_absolute() and not tf.exists():
        tf = route_dir / args.task_file
    if not tf.is_file():
        sys.exit(f"ERROR: task_spec not found: {args.task_file}")
    tf = tf.resolve()

    # 1. Mechanical spec lint
    spec_flags = ["--mode", "spec", str(tf)]
    is_pilot_dir = route_dir.name == "pilot"
    is_phase0_dir = route_dir.name == "phase0" and route_dir.parent.name == "pilot"
    is_round_dir = route_dir.name in ("round1", "round2", "round3") or route_dir.parent.name in ("round1", "round2", "round3")
    is_round23_dir = route_dir.name in ("round2", "round3") or route_dir.parent.name in ("round2", "round3")
    if is_pilot_dir or is_phase0_dir:
        spec_flags.append("--is-pilot")
    rc, spec_res = run_guard(spec_flags)
    if rc != 0:
        print(json.dumps({"stage_gate": "BLOCKED_SPEC", "guard": spec_res}, indent=2, ensure_ascii=False))
        return 1

    # 1a. Stage 1D targeted prior-art / scoop-check pre-gate (before any Stage 2 GPU work, and whenever present)
    run_root = find_run_root(route_dir)
    scoop_path = run_root / "scoop_check.json"
    allow_skip_scoop = bool(getattr(args, "allow_skip_scoop_check", False))
    legacy_compat = bool(getattr(args, "legacy_compat", False))
    if scoop_path.is_file():
        sc_args = ["--mode", "scoop_check", str(scoop_path), "--expected-idea-id", run_root.name]
        if legacy_compat:
            sc_args.append("--legacy-compat")
        sc_rc, sc_res = run_guard(sc_args)
        if sc_rc != 0:
            gate_code = (
                "BLOCKED_SCOOPED_KILL"
                if sc_res.get("schema_valid") is True and sc_res.get("verdict") == "SCOOPED_KILL"
                else "BLOCKED_SCOOP_INVALID"
            )
            print(json.dumps({
                "stage_gate": gate_code,
                "scoop_check": str(scoop_path),
                "guard": sc_res,
            }, indent=2, ensure_ascii=False))
            return 1
        age_days = sc_res.get("age_days")
        if isinstance(age_days, (int, float)) and age_days > 30:
            if is_phase0_dir or is_pilot_dir:
                print(json.dumps({
                    "stage_gate": "BLOCKED_SCOOP_STALE",
                    "scoop_check": str(scoop_path),
                    "age_days": age_days,
                    "reason": "scoop_check.json is older than 30 days; refresh Stage 1D prior-art check before Stage 2 dispatch.",
                }, indent=2, ensure_ascii=False))
                return 1
            sys.stderr.write(
                f"WARN: {scoop_path} is {age_days:.1f} days old (>30d); consider refreshing prior-art check.\n"
            )
        if is_round23_dir:
            checked_dt = _parse_iso_utc(sc_res.get("checked_utc"))
            latest_coupling = _latest_coupling_design_utc(run_root)
            if checked_dt is not None and latest_coupling is not None and latest_coupling > checked_dt:
                print(json.dumps({
                    "stage_gate": "BLOCKED_SCOOP_STALE_M2",
                    "scoop_check": str(scoop_path),
                    "checked_utc": sc_res.get("checked_utc"),
                    "latest_coupling_design_utc": latest_coupling.isoformat(),
                    "reason": (
                        "A new `coupling_design` (M2) call occurred after scoop_check.json was written. "
                        "Append M2 to `checked_modules`, add its nearest neighbours, and re-run Stage 1D before Round 2/3 dispatch."
                    ),
                }, indent=2, ensure_ascii=False))
                return 1
    else:
        scoop_required = (is_phase0_dir or is_pilot_dir) or (is_round_dir and _run_has_stage1d_marker(run_root))
        if scoop_required:
            if not allow_skip_scoop:
                print(json.dumps({
                    "stage_gate": "BLOCKED_MISSING_SCOOP_CHECK",
                    "expected_scoop_check": str(scoop_path),
                    "reason": (
                        "Stage 1D prior-art gate requires <run_root>/scoop_check.json before GPU dispatch "
                        "(pass --allow-skip-scoop-check only for legacy run compatibility)."
                    ),
                }, indent=2, ensure_ascii=False))
                return 1
            if not args.dry_run:
                append_call_ledger(run_root, {
                    "tool": "advance_stage",
                    "event": "bypass_allow_skip_scoop_check",
                    "route_dir": str(route_dir),
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                })

    # 1b. Pilot Phase-0 bottleneck pre-gate (before dispatching pilot method implementation)
    if is_pilot_dir:
        phase0_dir = route_dir / "phase0"
        phase0_metrics = phase0_dir / "metrics.json"
        if phase0_metrics.is_file():
            try:
                p0_data = json.loads(phase0_metrics.read_text(encoding="utf-8"))
                if not isinstance(p0_data, dict):
                    raise ValueError("Phase-0 metrics.json must be a JSON object")
            except (json.JSONDecodeError, OSError, ValueError) as exc:
                print(json.dumps({
                    "stage_gate": "BLOCKED_PHASE0_INVALID_METRICS",
                    "phase0_metrics": str(phase0_metrics),
                    "reason": f"Invalid JSON in {phase0_metrics}: {exc}",
                }, indent=2, ensure_ascii=False))
                return 1
            p0_status = str(p0_data.get("status", "")).strip().upper()
            p0_vstatus = str(p0_data.get("verdict_status", "")).strip().upper()
            if p0_data.get("decision_valid") is False or p0_status in INVALID_RUN_STATUSES or p0_vstatus in INVALID_RUN_STATUSES:
                print(json.dumps({
                    "stage_gate": "BLOCKED_PHASE0_INVALID_RUN",
                    "phase0_metrics": str(phase0_metrics),
                    "reason": (
                        f"Pilot Phase-0 marked invalid/incomplete (decision_valid={p0_data.get('decision_valid')}, "
                        f"status={p0_status or p0_vstatus}); fix Phase-0 before method dispatch."
                    ),
                }, indent=2, ensure_ascii=False))
                return 1
            if p0_data.get("bottleneck_exists") is not True:
                print(json.dumps({
                    "stage_gate": "BLOCKED_PHASE0_NO_BOTTLENECK",
                    "phase0_metrics": str(phase0_metrics),
                    "bottleneck_exists": p0_data.get("bottleneck_exists"),
                    "reason": (
                        "Pilot Phase-0 measured bottleneck_exists != true; method implementation is forbidden. "
                        "Only codex-auditor --phase kill_check + advance_stage.py record-negative are allowed."
                    ),
                }, indent=2, ensure_ascii=False))
                return 1
            has_evidence = any(
                bool(p0_data.get(k))
                for k in ("baseline", "delta_summary", "overhead_breakdown", "evaluated_trace_ids", "primary_metric", "evidence")
            )
            if not has_evidence and not legacy_compat:
                print(json.dumps({
                    "stage_gate": "BLOCKED_PHASE0_NO_EVIDENCE",
                    "phase0_metrics": str(phase0_metrics),
                    "reason": (
                        "Pilot Phase-0 metrics.json asserts bottleneck_exists=true without measured baseline/evidence fields "
                        "(require baseline/delta_summary/evaluated_trace_ids/primary_metric)."
                    ),
                }, indent=2, ensure_ascii=False))
                return 1
            p0_idx_path = phase0_dir / ".bridge" / "audit_index.json"
            if p0_idx_path.is_file():
                try:
                    p0_idx = json.loads(p0_idx_path.read_text(encoding="utf-8"))
                    p0_post = p0_idx.get("phases", {}).get("postcheck") or p0_idx.get("phases", {}).get("kill_check") or {}
                    if p0_post.get("verdict") == "AUDIT_REJECT" or p0_post.get("tiebreak_required") is True:
                        print(json.dumps({
                            "stage_gate": "BLOCKED_PHASE0_AUDIT_REJECT",
                            "phase0_audit": p0_post,
                            "reason": "Pilot Phase-0 audit is AUDIT_REJECT or tiebreak_required; cannot advance to method.",
                        }, indent=2, ensure_ascii=False))
                        return 1
                except (json.JSONDecodeError, OSError):
                    pass
        elif not getattr(args, "allow_skip_phase0", False):
            print(json.dumps({
                "stage_gate": "BLOCKED_MISSING_PHASE0",
                "expected_phase0_metrics": str(phase0_metrics),
                "reason": (
                    "Pilot method dispatch requires pilot/phase0/metrics.json with bottleneck_exists=true "
                    "(pass --allow-skip-phase0 only for legacy run compatibility)."
                ),
            }, indent=2, ensure_ascii=False))
            return 1
        elif not args.dry_run:
            append_call_ledger(run_root, {
                "tool": "advance_stage",
                "event": "bypass_allow_skip_phase0",
                "route_dir": str(route_dir),
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            })

    # 1c. Automatic static code_lint for any existing Python scripts in route_dir (PIT-01/02/03)
    route_py_files = [
        p for p in sorted(route_dir.glob("*.py"))
        if p.is_file() and p.name != "__init__.py"
    ]
    if route_py_files and not getattr(args, "allow_skip_code_lint", False):
        lint_errors: list[str] = []
        for pyf in route_py_files:
            l_rc, l_res = run_guard(["--mode", "code_lint", str(pyf)])
            if l_rc != 0:
                lint_errors.extend(l_res.get("errors", [f"code_lint failed on {pyf.name}"]))
        if lint_errors:
            print(json.dumps({
                "stage_gate": "BLOCKED_CODE_LINT",
                "route_dir": str(route_dir),
                "errors": lint_errors,
                "reason": "Existing script(s) in route_dir violate ENGINEERING_PITFALLS tripwires (PIT-01/02/03).",
            }, indent=2, ensure_ascii=False))
            return 1

    # 2. Enforce precheck AUDIT_PASS matching exact spec_sha256 + no tiebreak/isolation violation
    spec_sha = sha256_file(tf)
    idx_path = route_dir / ".bridge" / "audit_index.json"
    if not idx_path.is_file():
        print(json.dumps({
            "stage_gate": "BLOCKED_NO_PRECHECK",
            "reason": f"Missing {idx_path}. Run codex-auditor --phase precheck first.",
        }, indent=2, ensure_ascii=False))
        return 1
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    pre = idx.get("phases", {}).get("precheck", {})
    if (
        pre.get("verdict") != "AUDIT_PASS"
        or pre.get("spec_sha256") != spec_sha
        or pre.get("tiebreak_required") is True
        or bool(pre.get("isolation_violations"))
    ):
        print(json.dumps({
            "stage_gate": "BLOCKED_PRECHECK_NOT_PASS",
            "precheck_verdict": pre.get("verdict"),
            "tiebreak_required": pre.get("tiebreak_required"),
            "isolation_violations": pre.get("isolation_violations", []),
            "audited_spec_sha256": pre.get("spec_sha256"),
            "current_spec_sha256": spec_sha,
            "reason": "Precheck must be clean AUDIT_PASS (no tiebreak/isolation violation) for exact current task_spec.md SHA-256.",
        }, indent=2, ensure_ascii=False))
        return 1

    # 3. Enforce one-shot held-out trace ledger if heldout IDs declared
    ledger_path, ledger = load_trace_ledger(run_root)
    if args.heldout_ids:
        new_ids = [s.strip() for s in args.heldout_ids.split(",") if s.strip()]
        existing = set(str(x) for x in ledger.get("consumed_heldout_ids", []))
        overlap = sorted(existing.intersection(new_ids))
        if overlap:
            print(json.dumps({
                "stage_gate": "BLOCKED_HELDOUT_REUSE",
                "reused_ids": overlap,
                "reason": "One-shot held-out test rule violated: already evaluated trace IDs cannot be reused.",
            }, indent=2, ensure_ascii=False))
            return 1
        ledger["consumed_heldout_ids"] = sorted(existing.union(new_ids))
        ledger.setdefault("rounds", []).append({
            "route_id": str(route_dir.relative_to(run_root)) if run_root in route_dir.parents else route_dir.name,
            "spec_sha256": spec_sha,
            "heldout_ids": new_ids,
            "allocated_utc": datetime.now(timezone.utc).isoformat(),
        })
        if not args.dry_run:
            ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    worker_cmd = [
        str(BRIDGE_BIN / "codex-worker"),
        str(route_dir),
        "--task-file",
        str(tf),
        "--effort",
        args.effort,
        "--timeout",
        str(args.timeout),
        "--require-precheck-pass",
    ]
    if args.allow_network:
        worker_cmd.append("--allow-network")

    if args.dry_run:
        print(json.dumps({
            "stage_gate": "DISPATCH_APPROVED_DRY_RUN",
            "spec_sha256": spec_sha,
            "worker_cmd": worker_cmd,
        }, indent=2, ensure_ascii=False))
        return 0

    proc = subprocess.run(worker_cmd)
    return proc.returncode


def _route_has_verified_negative_audit(route_dir: Path, metrics_sha: str | None) -> tuple[bool, str]:
    idx_path = route_dir / ".bridge" / "audit_index.json"
    if not idx_path.is_file():
        return False, f"missing {idx_path} (run codex-auditor --phase kill_check first)"
    try:
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return False, f"invalid audit_index.json: {exc}"
    phases = idx.get("phases", {})
    for pname in ("kill_check", "postcheck"):
        pinfo = phases.get(pname)
        if not isinstance(pinfo, dict):
            continue
        if pinfo.get("verdict") != "AUDIT_PASS":
            continue
        if pinfo.get("tiebreak_required") is True or pinfo.get("isolation_violations"):
            continue
        bound_m = (pinfo.get("artifact_hashes") or {}).get("metrics.json")
        if metrics_sha and bound_m and bound_m != metrics_sha:
            continue
        return True, pname
    return False, "no AUDIT_PASS kill_check/postcheck matching current metrics.json SHA-256"


def cmd_record_negative(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir).expanduser().resolve()
    route_dir = Path(args.route_dir).expanduser().resolve()
    metrics_path = route_dir / "metrics.json"
    metrics: dict = {}
    metrics_sha: str | None = None
    if metrics_path.is_file():
        metrics_sha = sha256_file(metrics_path)
        try:
            raw_m = json.loads(metrics_path.read_text(encoding="utf-8"))
            if isinstance(raw_m, dict):
                metrics = raw_m
        except json.JSONDecodeError as exc:
            print(json.dumps({
                "stage_gate": "BLOCKED_INVALID_RUN_NEGATIVE",
                "reason": f"corrupt metrics.json ({exc}); engineering crash cannot enter negative knowledge bank",
            }, indent=2, ensure_ascii=False))
            return 1

    # Block invalid / incomplete engineering runs from contaminating the negative knowledge bank
    raw_status = str(metrics.get("status", "")).strip().upper()
    raw_vstatus = str(metrics.get("verdict_status", "")).strip().upper()
    if (
        metrics.get("decision_valid") is False
        or raw_status in INVALID_RUN_STATUSES
        or raw_vstatus in INVALID_RUN_STATUSES
    ):
        print(json.dumps({
            "stage_gate": "BLOCKED_INVALID_RUN_NEGATIVE",
            "reason": (
                f"Route has invalid/incomplete run state (decision_valid={metrics.get('decision_valid')}, "
                f"status={raw_status or raw_vstatus}); fix engineering crash instead of recording a false scientific negative."
            ),
        }, indent=2, ensure_ascii=False))
        return 1

    bypass_audit = bool(
        getattr(args, "from_scoop_kill", False)
        or getattr(args, "from_gatekeeper_discard", False)
        or getattr(args, "allow_unverified", False)
    )
    if metrics_path.is_file() and not bypass_audit:
        ok_aud, aud_detail = _route_has_verified_negative_audit(route_dir, metrics_sha)
        if not ok_aud:
            print(json.dumps({
                "stage_gate": "BLOCKED_UNVERIFIED_NEGATIVE",
                "route_dir": str(route_dir),
                "reason": (
                    f"Cannot record negative without verified kill_check/postcheck AUDIT_PASS: {aud_detail}. "
                    "Run `codex-auditor --phase kill_check` first (or pass --from-gatekeeper-discard / --from-scoop-kill)."
                ),
            }, indent=2, ensure_ascii=False))
            return 1

    today = date.today().isoformat()
    idea_id = metrics.get("idea_id") or run_dir.name
    route_id = metrics.get("route_id") or route_dir.name
    track = metrics.get("track") or "Unknown"
    safe_slug = f"{idea_id}_{route_id}".replace("/", "_").replace(" ", "_")
    base_neg_id = f"NEG_{today.replace('-', '')}_{safe_slug}"

    neg_dir = Path(args.negatives_dir).expanduser().resolve() if getattr(args, "negatives_dir", None) else NEGATIVES_DIR
    neg_index = neg_dir / "INDEX.md"
    neg_dir.mkdir(parents=True, exist_ok=True)
    revoked = str(getattr(args, "revoked", "false")).lower()

    # Prevent same-day silent overwrite when metrics_sha differs; keep idempotent for identical metrics_sha
    neg_id = base_neg_id
    detail_path = neg_dir / f"{neg_id}.md"
    suffix_idx = 2
    while detail_path.is_file():
        existing_text = detail_path.read_text(encoding="utf-8", errors="ignore")
        if metrics_sha and f"`{metrics_sha}`" in existing_text:
            break
        if not metrics_sha:
            break
        neg_id = f"{base_neg_id}_r{suffix_idx}"
        detail_path = neg_dir / f"{neg_id}.md"
        suffix_idx += 1

    one_line_reason = args.reason
    if not one_line_reason:
        if metrics.get("bottleneck_exists") is False:
            one_line_reason = "Pilot 实测未复现有效瓶颈（bottleneck_exists=false）"
        elif metrics.get("kill_condition_triggered") is True:
            one_line_reason = f"触发止损条件：{json.dumps(metrics.get('delta_summary', {}), ensure_ascii=False)[:120]}"
        else:
            one_line_reason = "未通过阶段证据关口，止损沉淀"

    detail_md = f"""# 负样本与失败路线沉淀：`{neg_id}`

- **日期**：`{today}`
- **关联 Idea / 路线**：`{idea_id}` / `{route_id}`
- **源头论文与轨道**：`{args.source_paper or 'TBD'}` ｜ `{track}`
- **失败阶段**：`{args.stage}`
- **metrics_sha256**：`{metrics_sha or 'none'}`
- **revoked**：`{revoked}`

## 1. 关键实测数字（来自机器产物）
- `bottleneck_exists`: `{metrics.get('bottleneck_exists')}`
- `kill_condition_triggered`: `{metrics.get('kill_condition_triggered')}`
- `latency_source`: `{metrics.get('latency_source')}`
- `kv_bytes_read_frac`: `{json.dumps(metrics.get('kv_bytes_read_frac'), ensure_ascii=False)}`
- `delta_summary`: `{json.dumps(metrics.get('delta_summary', {}), ensure_ascii=False)}`

## 2. 一句话死因与避坑教训
- {one_line_reason}
"""
    detail_path.write_text(detail_md, encoding="utf-8")

    # Update INDEX.md idempotently
    if not neg_index.is_file():
        neg_index.write_text(
            "# 负样本与失败经验索引库（Negative Knowledge Bank）\n\n"
            "| Negative ID | 日期 | Idea / 路线 | 轨道 | 失败阶段 | 一句话死因与避坑教训 | 详情文件 | revoked |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n",
            encoding="utf-8",
        )
    idx_text = neg_index.read_text(encoding="utf-8")
    if f"`{neg_id}`" not in idx_text:
        lines = [ln for ln in idx_text.splitlines() if "*(暂无记录)*" not in ln]
        safe_reason = one_line_reason.replace("|", "/")
        lines.append(
            f"| `{neg_id}` | `{today}` | `{idea_id}` / `{route_id}` | `{track}` | `{args.stage}` | "
            f"{safe_reason} | `{detail_path.name}` | `{revoked}` |"
        )
        neg_index.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "tool": "advance_stage",
        "action": "record-negative",
        "negative_id": neg_id,
        "revoked": revoked,
        "metrics_sha256": metrics_sha,
        "detail_file": str(detail_path),
        "index_file": str(neg_index),
    }, ensure_ascii=False))
    return 0


def cmd_revoke_negative(args: argparse.Namespace) -> int:
    """In-place revoke an existing negative record in INDEX.md and its detail file without duplicating rows."""
    neg_dir = Path(args.negatives_dir).expanduser().resolve() if getattr(args, "negatives_dir", None) else NEGATIVES_DIR
    neg_index = neg_dir / "INDEX.md"
    if not neg_index.is_file():
        sys.exit(f"ERROR: negatives INDEX.md not found: {neg_index}")

    neg_id = args.neg_id.strip().strip("`")
    lines = neg_index.read_text(encoding="utf-8").splitlines()
    updated = False
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) >= 8 and cells[0].strip("` ") == neg_id:
            cells[7] = "`true`"
            lines[idx] = "| " + " | ".join(cells) + " |"
            updated = True
            break

    if not updated:
        print(json.dumps({
            "tool": "advance_stage",
            "action": "revoke-negative",
            "status": "NOT_FOUND",
            "negative_id": neg_id,
        }, ensure_ascii=False))
        return 1

    neg_index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    detail_path = neg_dir / f"{neg_id}.md"
    if detail_path.is_file():
        dtext = detail_path.read_text(encoding="utf-8")
        dtext = dtext.replace("- **revoked**：`false`", "- **revoked**：`true`")
        dtext += f"\n## Revocation Log ({date.today().isoformat()})\n- Revoked due to: {args.reason}\n"
        detail_path.write_text(dtext, encoding="utf-8")

    print(json.dumps({
        "tool": "advance_stage",
        "action": "revoke-negative",
        "status": "REVOKED",
        "negative_id": neg_id,
        "reason": args.reason,
        "index_file": str(neg_index),
    }, ensure_ascii=False))
    return 0


def build_gate_manifest(
    run_dir: Path,
    stage: str,
    checkpoint_path: Path,
    intent: str,
    guard_res: dict,
) -> Path:
    stage_dir = run_dir / stage
    stage_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = stage_dir / "gate_manifest.json"

    artifact_hashes: dict[str, str] = {
        checkpoint_path.name: sha256_file(checkpoint_path),
    }
    route_summaries: list[dict] = []
    for raw_rd in guard_res.get("discovered_routes", []):
        rd = Path(raw_rd)
        r_entry: dict = {"route": rd.name, "path": str(rd)}
        mp = rd / "metrics.json"
        if mp.is_file():
            artifact_hashes[f"{rd.name}/metrics.json"] = sha256_file(mp)
            r_entry["metrics_sha256"] = artifact_hashes[f"{rd.name}/metrics.json"]
        bridge_dir = rd / ".bridge"
        idx_p = bridge_dir / "audit_index.json"
        if idx_p.is_file():
            artifact_hashes[f"{rd.name}/audit_index.json"] = sha256_file(idx_p)
            r_entry["audit_index_sha256"] = artifact_hashes[f"{rd.name}/audit_index.json"]
            try:
                idx_obj = json.loads(idx_p.read_text(encoding="utf-8"))
                report_hashes: dict[str, str] = {}
                for pname, pinfo in (idx_obj.get("phases") or {}).items():
                    if not isinstance(pinfo, dict):
                        continue
                    rf = Path(pinfo.get("report_file", ""))
                    if not rf.is_file():
                        rf = bridge_dir / rf.name
                    if rf.is_file():
                        rsha = sha256_file(rf)
                        artifact_hashes[f"{rd.name}/{rf.name}"] = rsha
                        report_hashes[pname] = rsha
                if report_hashes:
                    r_entry["audit_report_hashes"] = report_hashes
            except (json.JSONDecodeError, OSError):
                pass
        route_summaries.append(r_entry)

    manifest = {
        "run_dir": str(run_dir),
        "stage": stage,
        "intent": intent,
        "guard_status": guard_res.get("status"),
        "promotable_routes": guard_res.get("promotable_routes", []),
        "killed_routes": guard_res.get("killed_routes", []),
        "rejected_or_failed_routes": guard_res.get("rejected_or_failed_routes", []),
        "artifact_hashes": artifact_hashes,
        "routes": route_summaries,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest_path


def run_check_gate(
    run_dir: Path,
    stage: str,
    checkpoint_path: Path,
    intent: str,
    require_xhigh: bool,
    extra_artifacts: list[str],
    auto_record_negatives: bool,
) -> tuple[int, dict, Path | None]:
    stage_dir = run_dir / stage
    ledger_path = run_dir / "trace_ledger.json"

    guard_args = [
        "--mode",
        "checkpoint",
        str(checkpoint_path),
        "--stage-dir",
        str(stage_dir),
        "--intent",
        intent,
    ]
    if require_xhigh:
        guard_args.append("--require-xhigh")
    if ledger_path.is_file():
        guard_args.extend(["--trace-ledger", str(ledger_path)])
    for a in extra_artifacts:
        guard_args.extend(["-a", a])

    rc, res = run_guard(guard_args)
    manifest_path = build_gate_manifest(run_dir, stage, checkpoint_path, intent, res) if checkpoint_path.is_file() else None

    # Only auto-record killed routes AFTER guard passes (prevents unverified/invalid runs polluting negatives/INDEX.md)
    if auto_record_negatives and rc == 0:
        for raw_rd in res.get("discovered_routes", []):
            rd = Path(raw_rd)
            if rd.name in res.get("killed_routes", []):
                ns = argparse.Namespace(
                    run_dir=str(run_dir),
                    route_dir=str(rd),
                    stage=stage,
                    source_paper="",
                    reason="",
                    revoked="false",
                    negatives_dir=None,
                    from_scoop_kill=False,
                    from_gatekeeper_discard=False,
                    allow_unverified=False,
                )
                cmd_record_negative(ns)

    return rc, res, manifest_path


def cmd_check_gate(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir).expanduser().resolve()
    cp = Path(args.checkpoint).expanduser()
    if not cp.is_absolute() and not cp.exists():
        cp = run_dir / args.checkpoint
    cp = cp.resolve()

    rc, res, manifest_path = run_check_gate(
        run_dir=run_dir,
        stage=args.stage,
        checkpoint_path=cp,
        intent=args.intent,
        require_xhigh=args.require_xhigh,
        extra_artifacts=args.artifact,
        auto_record_negatives=args.auto_record_negatives,
    )
    print(json.dumps({
        "tool": "advance_stage",
        "action": "check-gate",
        "stage": args.stage,
        "intent": args.intent,
        "guard_status": res.get("status"),
        "manifest_file": str(manifest_path) if manifest_path else None,
        "errors": res.get("errors", []),
        "warnings": res.get("warnings", []),
        "promotable_routes": res.get("promotable_routes", []),
        "killed_routes": res.get("killed_routes", []),
    }, indent=2, ensure_ascii=False))
    return rc


def cmd_run_gatekeeper(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir).expanduser().resolve()
    cp = Path(args.checkpoint).expanduser()
    if not cp.is_absolute() and not cp.exists():
        cp = run_dir / args.checkpoint
    cp = cp.resolve()

    if args.gate == "final_triage" and args.stage in ("pilot", "phase0"):
        print(json.dumps({
            "tool": "advance_stage",
            "action": "run-gatekeeper",
            "status": "BLOCKED_INVALID_GATE_STAGE",
            "reason": f"gate='final_triage' cannot run on stage='{args.stage}' (requires round1/round2/round3/final).",
        }, indent=2, ensure_ascii=False))
        return 1

    require_xhigh = args.gate == "final_triage"
    rc, res, manifest_path = run_check_gate(
        run_dir=run_dir,
        stage=args.stage,
        checkpoint_path=cp,
        intent=args.intent,
        require_xhigh=require_xhigh,
        extra_artifacts=args.artifact,
        auto_record_negatives=True,
    )
    if rc != 0:
        print(json.dumps({
            "tool": "advance_stage",
            "action": "run-gatekeeper",
            "status": "BLOCKED_BY_GUARD",
            "errors": res.get("errors", []),
            "manifest_file": str(manifest_path) if manifest_path else None,
        }, indent=2, ensure_ascii=False))
        return 1

    gk_cmd = [
        str(BRIDGE_BIN / "agy-gatekeeper"),
        str(run_dir),
        "--gate",
        args.gate,
        "--checkpoint",
        str(cp),
        "--verification-mode",
        "server_and_jetson",
    ]
    if args.model:
        gk_cmd.extend(["--model", args.model])
    if args.effort:
        gk_cmd.extend(["--effort", args.effort])
    if manifest_path and manifest_path.is_file():
        gk_cmd.extend(["-a", str(manifest_path)])
    for a in args.artifact:
        gk_cmd.extend(["-a", a])
    if args.extra_focus:
        gk_cmd.extend(["--extra-focus", args.extra_focus])

    if args.dry_run:
        print(json.dumps({
            "tool": "advance_stage",
            "action": "run-gatekeeper",
            "status": "APPROVED_DRY_RUN",
            "manifest_file": str(manifest_path),
            "gatekeeper_cmd": gk_cmd,
        }, indent=2, ensure_ascii=False))
        return 0

    proc = subprocess.run(gk_cmd)
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Unique mechanical stage-transition gatekeeper.")
    sub = parser.add_subparsers(dest="subcmd", required=True)

    p_dw = sub.add_parser("dispatch-worker", help="Verify spec + precheck SHA-256 + held-out split, then run worker.")
    p_dw.add_argument("route_dir")
    p_dw.add_argument("--task-file", default="task_spec.md")
    p_dw.add_argument("--effort", default="max", choices=["low", "medium", "high", "xhigh", "max"])
    p_dw.add_argument("--allow-network", action="store_true")
    p_dw.add_argument("--heldout-ids", default="", help="Comma-separated held-out trace IDs allocated to this route.")
    p_dw.add_argument("--allow-skip-phase0", action="store_true", help="Legacy compatibility switch allowing pilot dispatch when pilot/phase0/metrics.json is absent (still blocks if phase0 measured bottleneck_exists=false).")
    p_dw.add_argument("--allow-skip-scoop-check", action="store_true", help="Legacy compatibility switch allowing dispatch when scoop_check.json is absent (still blocks if scoop_check.json exists and is invalid or SCOOPED_KILL).")
    p_dw.add_argument("--allow-skip-code-lint", action="store_true", help="Skip pre-dispatch static code_lint check on existing route scripts.")
    p_dw.add_argument("--legacy-compat", action="store_true", help="Allow v1 legacy optional fields in scoop_check / phase0.")
    p_dw.add_argument("--timeout", type=int, default=2400)
    p_dw.add_argument("--dry-run", action="store_true")
    p_dw.set_defaults(func=cmd_dispatch_worker)

    p_neg = sub.add_parser("record-negative", help="Record an audited KILLED / DISCARD / SCOOPED route into negatives/INDEX.md.")
    p_neg.add_argument("run_dir")
    p_neg.add_argument("route_dir")
    p_neg.add_argument("--stage", default="round1")
    p_neg.add_argument("--source-paper", default="")
    p_neg.add_argument("--reason", default="")
    p_neg.add_argument("--revoked", default="false", choices=["false", "true"], help="Mark whether this negative result was later revoked due to a P0 bug (default: false).")
    p_neg.add_argument("--from-scoop-kill", action="store_true", help="Bypass kill_check requirement for Stage 1D SCOOPED_KILL archival.")
    p_neg.add_argument("--from-gatekeeper-discard", action="store_true", help="Bypass kill_check requirement when recording an Opus Gatekeeper DISCARD.")
    p_neg.add_argument("--allow-unverified", action="store_true", help="Legacy escape hatch to record a negative without kill_check AUDIT_PASS.")
    p_neg.add_argument("--negatives-dir", default=None, help="Optional override directory for negative records (used in isolated tests).")
    p_neg.set_defaults(func=cmd_record_negative)

    p_rev = sub.add_parser("revoke-negative", help="In-place mark an existing NEG_* entry as revoked=true in negatives/INDEX.md.")
    p_rev.add_argument("neg_id", help="Exact NEG_* identifier from negatives/INDEX.md.")
    p_rev.add_argument("--reason", required=True, help="Why this negative entry was revoked (e.g. PIT-01 rotary_emb bug).")
    p_rev.add_argument("--negatives-dir", default=None, help="Optional override directory for negative records.")
    p_rev.set_defaults(func=cmd_revoke_negative)

    p_cg = sub.add_parser("check-gate", help="Auto-discover routes, enforce promote vs. diagnose guard, emit gate_manifest.json.")
    p_cg.add_argument("run_dir")
    p_cg.add_argument("--stage", required=True, choices=["pilot", "round1", "round2", "round3", "final"])
    p_cg.add_argument("--checkpoint", required=True)
    p_cg.add_argument("--intent", default="promote", choices=["promote", "diagnose"])
    p_cg.add_argument("--require-xhigh", action="store_true")
    p_cg.add_argument("-a", "--artifact", action="append", default=[])
    p_cg.add_argument("--auto-record-negatives", action="store_true")
    p_cg.set_defaults(func=cmd_check_gate)

    p_gk = sub.add_parser("run-gatekeeper", help="Run check-gate first, then call agy-gatekeeper with manifest hashes.")
    p_gk.add_argument("run_dir")
    p_gk.add_argument("--gate", required=True, choices=["r1_to_r2", "final_triage", "tiebreak"])
    p_gk.add_argument("--stage", required=True, choices=["pilot", "round1", "round2", "round3", "final"])
    p_gk.add_argument("--checkpoint", required=True)
    p_gk.add_argument("--intent", default="promote", choices=["promote", "diagnose"])
    p_gk.add_argument(
        "--model",
        default=None,
        help="Optional Claude model override (defaults to agy-gatekeeper CLAUDE_GATEKEEPER_MODEL or claude-opus-5-6).",
    )
    p_gk.add_argument(
        "--effort",
        default=None,
        choices=["low", "medium", "high", "xhigh", "max"],
        help="Optional reasoning effort override (defaults to agy-gatekeeper CLAUDE_GATEKEEPER_EFFORT or high).",
    )
    p_gk.add_argument("-a", "--artifact", action="append", default=[])
    p_gk.add_argument("--extra-focus", default=None)
    p_gk.add_argument("--dry-run", action="store_true")
    p_gk.set_defaults(func=cmd_run_gatekeeper)

    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
