#!/usr/bin/env python3
"""Initialize a standardized isolated run directory under auto-research/runs/<idea_id>/.

v2 guarantees:
  - Accepts `--stage1c-json <opus_verdict_stage1c_screen.json> --candidate-id <ID>`:
      1. Mechanically runs `check_run_guards.py --mode stage1c --idea-id <ID>` FIRST to block
         heuristic/killed or non-server-verifiable ideas from entering GPU server verification.
      2. Auto-injects `plain_language_core`, `codebook_v3_engine`, `deadliest_trivial_baseline`,
         `distinguishing_control`, `verifiability`, and `first_falsifiable_observation` directly
         into `pilot/task_spec.md` and `STATE.md` (Pilot 3-in-1 Falsification Gate).
  - Initializes `trace_ledger.json` for one-shot held-out test split enforcement.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT_DIR / "templates"
GUARD_SCRIPT = ROOT_DIR / "guardrails" / "check_run_guards.py"

ARXIV_ID_RE = re.compile(r"\b(\d{4}\.\d{4,5})(?:v\d+)?\b")
GITHUB_REPO_RE = re.compile(r"(?:https?://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.IGNORECASE)
VENUE_YEAR_RE = re.compile(
    r"\b((?:NeurIPS|ICML|ICLR|AAAI|ACL|EMNLP|CVPR|ICCV|KDD|SIGIR|WWW|ACM\s*MM|MobiCom|MobiSys|SenSys|UbiComp|OSDI|SOSP|ASPLOS|MLSys|ATC)\s*['’]?(?:20)?2[4-9](?:\s+(?:Oral|Spotlight))?)\b",
    re.IGNORECASE,
)


def _norm_arxiv(text: str) -> str:
    m = ARXIV_ID_RE.search(text or "")
    return m.group(1) if m else ""


def _norm_repo(text: str) -> str:
    cleaned = (text or "").strip().strip("`").strip()
    if not cleaned or cleaned in {"—", "-", "none", "None", "TBD"}:
        return ""
    m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", cleaned, re.IGNORECASE)
    if m:
        owner, repo = m.group(1), m.group(2)
    elif "/" in cleaned and " " not in cleaned and not cleaned.startswith("http"):
        m2 = GITHUB_REPO_RE.match(cleaned.rstrip("/"))
        if not m2:
            return ""
        owner, repo = m2.group(1), m2.group(2)
    else:
        return ""
    repo = repo.rstrip(".,);]").removesuffix(".git")
    return f"{owner}/{repo}"


def _norm_title(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def parse_source_paper_metadata(
    source_paper: str,
    source_venue: str = "",
    source_arxiv: str = "",
    source_github: str = "",
) -> dict | None:
    raw = (source_paper or "").strip()
    arxiv_id = _norm_arxiv(source_arxiv) or _norm_arxiv(raw)
    gh_repo = _norm_repo(source_github) or _norm_repo(raw)
    venue = (source_venue or "").strip()
    if not venue and raw:
        mv = VENUE_YEAR_RE.search(raw)
        if mv:
            venue = mv.group(1).strip()

    # Clean trailing metadata parentheticals like "(ICLR 2026, arXiv:..., https://github.com/...)"
    title = raw
    if title:
        title = re.sub(r"\s*\([^)]*(?:arxiv|github\.com|202[4-9])[^)]*\)\s*$", "", title, flags=re.IGNORECASE).strip()
        title = title.strip("*` ").replace("|", "/")
    if title.upper() in {"", "TBD", "NONE", "N/A"}:
        title = ""

    if not title and not arxiv_id and not gh_repo:
        return None
    return {
        "title": title or (f"arXiv:{arxiv_id}" if arxiv_id else gh_repo),
        "venue": venue or "TBD",
        "arxiv_id": arxiv_id or "—",
        "github": gh_repo or "—",
    }


def register_verified_paper(ledger_path: Path, idea_id: str, meta: dict) -> dict:
    """Idempotently register or update a source paper in VERIFIED_PAPERS.md."""
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    if not ledger_path.is_file():
        scaffold = "\n".join([
            "# FMC 已验证顶会论文去重台账（Verified Top-Venue Papers Ledger）",
            "",
            f"> **最后更新**：`{date.today().isoformat()}`",
            "",
            "## 1. Stage 2+ 已进入验证的顶会源论文（`stage2_gpu_verified`）",
            "",
            "| Paper | Venue | arXiv ID | GitHub Repo | Stage | Runs / Batch | Outcome / Notes |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            "",
        ])
        ledger_path.write_text(scaffold, encoding="utf-8")

    lines = ledger_path.read_text(encoding="utf-8").splitlines()
    target_aid = _norm_arxiv(meta.get("arxiv_id", ""))
    target_repo = _norm_repo(meta.get("github", "")).lower()
    target_ntitle = _norm_title(meta.get("title", ""))

    sec2_idx: int | None = None
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("## 2."):
            sec2_idx = idx
            break

    matched_idx: int | None = None
    matched_cells: list[str] = []
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 7:
            continue
        if cells[0].lower() in {"paper", "title"} or all(set(c) <= {"-", ":", " "} for c in cells[:3]):
            continue
        row_aid = _norm_arxiv(cells[2])
        row_repo = _norm_repo(cells[3]).lower()
        row_ntitle = _norm_title(cells[0])
        if (
            (target_aid and row_aid and target_aid == row_aid)
            or (target_repo and row_repo and target_repo == row_repo)
            or (len(target_ntitle) >= 12 and row_ntitle == target_ntitle)
        ):
            matched_idx = idx
            matched_cells = cells
            break

    def _insert_into_sec1(row_line: str) -> None:
        insert_at = len(lines)
        if sec2_idx is not None:
            # Walk back over blank lines before ## 2.
            insert_at = sec2_idx
            while insert_at > 0 and lines[insert_at - 1].strip() == "":
                insert_at -= 1
        else:
            while insert_at > 0 and lines[insert_at - 1].strip() == "":
                insert_at -= 1
        lines.insert(insert_at, row_line)

    if matched_idx is not None:
        was_in_sec2 = sec2_idx is not None and matched_idx > sec2_idx
        paper_c, venue_c, aid_c, gh_c, stage_c, runs_c, notes_c = matched_cells[:7]
        if (venue_c in {"", "TBD", "—"}) and meta.get("venue") not in {"", "TBD"}:
            venue_c = meta["venue"]
        if (aid_c.strip("` ") in {"", "TBD", "—"}) and target_aid:
            aid_c = f"`{target_aid}`"
        if (gh_c.strip("` ") in {"", "TBD", "—"}) and meta.get("github") not in {"", "—"}:
            gh_c = f"`{meta['github']}`"
        if "stage2_gpu_verified" not in stage_c.lower():
            stage_c = "`stage2_initialized`"
        run_tag = f"`{idea_id}`"
        if "stage1c" in matched_cells[4].lower() or runs_c.strip("` ").startswith(("batch_", "trial_")):
            runs_c = run_tag
            notes_c = f"Promoted from Stage 1C to Stage 2 ({date.today().isoformat()})"
        elif run_tag not in runs_c and idea_id not in runs_c:
            runs_c = f"{runs_c}, {run_tag}" if runs_c and runs_c != "—" else run_tag
        updated_line = f"| {paper_c} | {venue_c} | {aid_c} | {gh_c} | {stage_c} | {runs_c} | {notes_c} |"
        if was_in_sec2:
            lines.pop(matched_idx)
            _insert_into_sec1(updated_line)
        else:
            lines[matched_idx] = updated_line
        action = "updated"
        paper_label = paper_c
    else:
        aid_cell = f"`{target_aid}`" if target_aid else "—"
        gh_cell = f"`{meta['github']}`" if meta.get("github") not in {"", "—"} else "—"
        new_line = (
            f"| {meta['title']} | {meta['venue']} | {aid_cell} | {gh_cell} | "
            f"`stage2_initialized` | `{idea_id}` | Stage 2 initialized ({date.today().isoformat()}) |"
        )
        _insert_into_sec1(new_line)
        action = "added"
        paper_label = meta["title"]

    ledger_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return {"action": action, "ledger": str(ledger_path), "paper": paper_label}


def fill_template(template_name: str, mapping: dict[str, str]) -> str:
    text = (TEMPLATES_DIR / template_name).read_text(encoding="utf-8")
    for key, value in mapping.items():
        text = text.replace(f"{{{{{key}}}}}", value)
    return text


def load_stage1c_candidate(
    stage1c_json: Path,
    candidate_id: str,
    allow_deferred: bool,
) -> dict:
    guard_cmd = [
        sys.executable,
        str(GUARD_SCRIPT),
        "--mode",
        "stage1c",
        str(stage1c_json),
        "--idea-id",
        candidate_id,
    ]
    if allow_deferred:
        guard_cmd.append("--allow-non-server")

    proc = subprocess.run(guard_cmd, text=True, capture_output=True)
    data = json.loads(stage1c_json.read_text(encoding="utf-8"))
    by_id = {str(x.get("idea_id", "")): x for x in data.get("screened_ideas", []) if isinstance(x, dict)}
    cand = by_id.get(candidate_id)
    if cand is None:
        sys.exit(f"ERROR: candidate `{candidate_id}` not found in {stage1c_json}")

    if proc.returncode != 0:
        if allow_deferred and cand.get("verdict") == "DEFER_NOT_SERVER_VERIFIABLE":
            return cand
        sys.stderr.write(proc.stdout + "\n" + proc.stderr + "\n")
        sys.exit(f"ERROR: Stage 1C mechanical guard BLOCKED initializing `{candidate_id}`.")
    return cand


def build_state_md(
    idea_id: str,
    title: str,
    track: str,
    profile: str,
    routes: int,
    source_paper: str,
    stage1c_cand: dict | None,
) -> str:
    verif = (stage1c_cand or {}).get("verifiability", "gpu_proxy_ok")
    ev_mode = (stage1c_cand or {}).get("evidence_mode", "server_measured")
    engine = (stage1c_cand or {}).get("codebook_v3_engine", "TBD")
    deadliest = (stage1c_cand or {}).get("deadliest_trivial_baseline", "TBD")
    simple_adapt = (stage1c_cand or {}).get("simple_adaptation_baseline", "TBD")
    first_obs = (stage1c_cand or {}).get("first_falsifiable_observation", "TBD")
    supported_verif = {"gpu_proxy_ok", "offline_trace_ok", "jetson_ok"}
    cur_stage = (
        "PENDING_DEVICE_OR_USER (deferred out of server+Jetson queue)"
        if verif not in supported_verif or ev_mode == "unsupported"
        else "Stage 2 - Pilot 3-in-1 Falsification Gate"
    )
    route_rows = "\n".join(
        f"| `round1/route_{i}` | pending | — | — | — |"
        for i in range(1, routes + 1)
    )
    return f"""# Idea Run State Board: `{idea_id}`

- **Title**: {title}
- **Schema Version**: `v2.0`
- **Created**: {date.today().isoformat()}
- **Target Track**: `{track}` (`UbiComp` | `MobiCom`)
- **`codebook_v3` Engine**: `{engine}`
- **Verifiability**: `{verif}` (`gpu_proxy_ok` | `offline_trace_ok` | `jetson_ok` | `needs_device` | `needs_user_study`)
- **Evidence Mode**: `{ev_mode}` (`server_measured` | `offline_trace` | `jetson_measured` | `unsupported`)
- **Mobile Proxy Profile**: `{profile}` (server GPU + Jetson-as-mobile validation mode)
- **CCF-A Source Paper**: {source_paper or "TBD"}
- **Deadliest Trivial Baseline (from Stage 1C)**: {deadliest}
- **Simple-Adaptation Baseline (from Stage 1C)**: {simple_adapt}
- **First Falsifiable Observation**: {first_obs}
- **Current Stage**: `{cur_stage}`
- **Final Tier**: `PENDING`

## Stage Checklist
- [x] Stage 1: Route A Accepted Paper Discovery + Zero-Priming Dual-Blind Brainstorm + Calibrated Stage 1C
- [ ] Stage 1D scoop_check.json (verdict: ____)
- [ ] Stage 2: Pilot 3-in-1 Gate (Baseline Hygiene -> `bottleneck_exists` on untruncated load + Equal-Budget Deadliest Trivial Baseline)
- [ ] Stage 3: Round 1 Orthogonal Multi-Route Race (Snapshot-Isolated Audit + One-Shot Held-Out Split)
- [ ] Gate `r1_to_r2`: `advance_stage.py run-gatekeeper` (Claude Opus 5.6 High)
- [ ] Stage 4: Round 2–3 Coupled Dual-Mechanism Convergence (5 Module Standards) & Strong Baseline Stress Test (`max` audit)
- [ ] Gate `final_triage`: Claude Opus 5.6 High Final Tier Verdict (`UbiComp` / `MobiCom` / `Discard`)
- [ ] Stage 5: Executive Brief (`final/EXECUTIVE_BRIEF.md`) Delivered to User

## Route Tracker
| Stage / Route | Status | Primary Metric (Measured) | Audit Verdict | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `pilot` | pending | — | — | 3-in-1 falsification gate before Round 1 |
{route_rows}
| `round2/coupled_m1_m2` | pending | — | — | Populated only after `r1_to_r2` PROCEED |
| `round3/final_eval` | pending | — | — | Full ablation + strong baselines + `max` audit |

## Decision Log
- `{date.today().isoformat()}`: Run initialized by `init_idea_run.py` (FMC v2.0).
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize an isolated Mobile + Agent auto-research run directory (v2)."
    )
    parser.add_argument("idea_id", help="Short slug, e.g. 2026-12_example_idea")
    parser.add_argument("--title", default="Untitled Mobile+Agent Idea", help="Short descriptive title.")
    parser.add_argument(
        "--track",
        required=True,
        choices=["UbiComp", "MobiCom"],
        help="Initial track tag (UbiComp=human-centric UX, MobiCom=mobile/agent system efficiency).",
    )
    parser.add_argument(
        "--profile",
        default="smartphone_flagship_12gb",
        choices=[
            "smartphone_flagship_12gb",
            "personal_edge_laptop_24gb",
            "embedded_jetson_edge",
        ],
        help="Default mobile constraint proxy profile from config/mobile_proxy_profiles.yaml.",
    )
    parser.add_argument("--routes", type=int, default=3, help="Number of Round 1 route directories (default: 3).")
    parser.add_argument("--source-paper", default="", help="Optional CCF-A source paper title/URL.")
    parser.add_argument("--source-venue", default="", help="Optional source paper venue (e.g., ICLR 2026).")
    parser.add_argument("--source-arxiv", default="", help="Optional source paper arXiv ID or URL.")
    parser.add_argument("--source-github", default="", help="Optional source paper GitHub repo URL or owner/repo.")
    parser.add_argument(
        "--verified-ledger",
        default="",
        help="Path to VERIFIED_PAPERS.md ledger (default: <runs-dir>/../VERIFIED_PAPERS.md).",
    )
    parser.add_argument(
        "--skip-register-verified",
        action="store_true",
        help="Do not auto-register the source paper in VERIFIED_PAPERS.md.",
    )
    parser.add_argument("--stage1c-json", default="", help="Path to opus_verdict_stage1c_screen.json.")
    parser.add_argument("--candidate-id", default="", help="Candidate ID inside --stage1c-json.")
    parser.add_argument(
        "--allow-deferred",
        action="store_true",
        help="Allow scaffolding a DEFER_NOT_SERVER_VERIFIABLE idea in PENDING_DEVICE_OR_USER status.",
    )
    parser.add_argument(
        "--allow-track-override",
        action="store_true",
        help="Allow --track to differ from stage1c recommended_track.",
    )
    parser.add_argument("--runs-dir", default=str(ROOT_DIR / "runs"), help="Parent directory for runs.")
    parser.add_argument("--force", action="store_true", help="Allow overwriting an existing run directory (preserves non-empty trace_ledger.json).")
    args = parser.parse_args()

    stage1c_cand: dict | None = None
    if args.stage1c_json:
        if not args.candidate_id:
            sys.exit("ERROR: --stage1c-json requires --candidate-id")
        s1c_path = Path(args.stage1c_json).expanduser().resolve()
        stage1c_cand = load_stage1c_candidate(s1c_path, args.candidate_id, allow_deferred=args.allow_deferred)
        rec_track = str(stage1c_cand.get("recommended_track", "")).strip()
        if rec_track in ("UbiComp", "MobiCom") and rec_track != args.track and not args.allow_track_override:
            sys.exit(
                f"ERROR: TRACK_MISMATCH: --track {args.track} != Stage 1C recommended_track {rec_track} "
                "(pass --allow-track-override to override explicitly)."
            )

    run_dir = Path(args.runs_dir).expanduser().resolve() / args.idea_id
    if run_dir.exists() and not args.force:
        sys.exit(f"ERROR: run directory already exists: {run_dir} (pass --force to overwrite)")

    today = date.today().isoformat()
    deadliest = (stage1c_cand or {}).get("deadliest_trivial_baseline", "{{DEADLIEST_TRIVIAL_BASELINE}}")
    simple_adapt_spec = (
        (stage1c_cand.get("simple_adaptation_baseline") or "TBD (name simplest obvious adaptation of closest prior work)")
        if stage1c_cand is not None
        else "{{SIMPLE_ADAPTATION_BASELINE}}"
    )
    first_obs = (stage1c_cand or {}).get("first_falsifiable_observation", "{{FIRST_FALSIFIABLE_OBSERVATION}}")
    plain_core = (stage1c_cand or {}).get("plain_language_core", "{{PLAIN_LANGUAGE_CORE}}")
    engine = (stage1c_cand or {}).get("codebook_v3_engine", "{{CODEBOOK_V3_ENGINE}}")
    dist_ctrl = (stage1c_cand or {}).get("distinguishing_control", "{{DISTINGUISHING_CONTROL}}")
    verif = (stage1c_cand or {}).get("verifiability", "gpu_proxy_ok")

    base_map = {
        "IDEA_ID": args.idea_id,
        "SHORT_TITLE": args.title,
        "TRACK": args.track,
        "MOBILE_PROXY_PROFILE": args.profile,
        "DATE": today,
        "SERVER_AND_GPU": "TBD (e.g. cityu:GPU0)",
        "DECISION": "PENDING",
        "CONFIDENCE": "PENDING",
        "CODEBOOK_V3_ENGINE": engine,
        "PLAIN_LANGUAGE_CORE": plain_core,
        "DEADLIEST_TRIVIAL_BASELINE": deadliest,
        "SIMPLE_ADAPTATION_BASELINE": simple_adapt_spec,
        "DISTINGUISHING_CONTROL": dist_ctrl,
        "FIRST_FALSIFIABLE_OBSERVATION": first_obs,
        "VERIFIABILITY": verif,
    }

    dirs = [
        run_dir / "pilot",
        run_dir / "round1",
        run_dir / "round2",
        run_dir / "round3",
        run_dir / "final",
    ]
    for i in range(1, args.routes + 1):
        dirs.append(run_dir / "round1" / f"route_{i}")
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    (run_dir / "STATE.md").write_text(
        build_state_md(args.idea_id, args.title, args.track, args.profile, args.routes, args.source_paper, stage1c_cand),
        encoding="utf-8",
    )
    ledger_path = run_dir / "trace_ledger.json"
    preserve_ledger = False
    if ledger_path.is_file():
        try:
            existing_ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            if isinstance(existing_ledger, dict) and (
                existing_ledger.get("consumed_heldout_ids") or existing_ledger.get("rounds")
            ):
                preserve_ledger = True
        except (json.JSONDecodeError, OSError):
            preserve_ledger = False
    if not preserve_ledger:
        ledger_path.write_text(
            json.dumps({
                "idea_id": args.idea_id,
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "consumed_heldout_ids": [],
                "rounds": [],
            }, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    if stage1c_cand is not None:
        (run_dir / "stage1c_seed.json").write_text(
            json.dumps(stage1c_cand, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    pilot_map = {**base_map, "STAGE_ROUTE": "pilot"}
    (run_dir / "pilot" / "task_spec.md").write_text(
        fill_template("02_task_spec.md", pilot_map),
        encoding="utf-8",
    )

    for i in range(1, args.routes + 1):
        rmap = {**base_map, "STAGE_ROUTE": f"round1/route_{i}"}
        (run_dir / "round1" / f"route_{i}" / "task_spec.md").write_text(
            fill_template("02_task_spec.md", rmap),
            encoding="utf-8",
        )

    r1_cp_map = {**base_map, "GATE": "r1_to_r2"}
    (run_dir / "round1" / "CHECKPOINT.md").write_text(
        fill_template("03_checkpoint_opus.md", r1_cp_map),
        encoding="utf-8",
    )

    final_cp_map = {**base_map, "GATE": "final_triage"}
    (run_dir / "final" / "CHECKPOINT.md").write_text(
        fill_template("03_checkpoint_opus.md", final_cp_map),
        encoding="utf-8",
    )
    (run_dir / "final" / "EXECUTIVE_BRIEF.md").write_text(
        fill_template("04_final_executive_brief.md", base_map),
        encoding="utf-8",
    )

    print(f"Initialized run directory: {run_dir}")
    print(f"  - Track: {args.track} | Engine: {engine} | Verifiability: {verif} | Routes: {args.routes}")
    if stage1c_cand is not None:
        print(f"  - Injected deadliest_trivial_baseline: {deadliest}")

    if not args.skip_register_verified:
        src_meta = parse_source_paper_metadata(
            args.source_paper,
            source_venue=args.source_venue,
            source_arxiv=args.source_arxiv,
            source_github=args.source_github,
        )
        if src_meta is not None:
            ledger_p = (
                Path(args.verified_ledger).expanduser().resolve()
                if args.verified_ledger
                else run_dir.parent.parent / "VERIFIED_PAPERS.md"
            )
            reg = register_verified_paper(ledger_p, args.idea_id, src_meta)
            print(f"  - Verified papers ledger ({reg['action']}): {reg['ledger']} [{reg['paper']}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
