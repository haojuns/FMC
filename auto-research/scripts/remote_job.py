#!/usr/bin/env python3
"""Detached remote GPU job runner (submit / poll / fetch / kill) over SSH.

Decouples long-running GPU scripts on `cityu` / `cityu_2` from local `codex-worker`
timeouts so jobs survive disconnects, preserve exact exit codes, and can be polled
or fetched reliably without re-running completed experiments.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_bind_files(raw_items: list[str] | None) -> dict[str, dict[str, str]]:
    """Resolve --bind-files local paths into {remote_name: {'local_path': ..., 'local_sha256': ...}}."""
    if not raw_items:
        return {}
    bound: dict[str, dict[str, str]] = {}
    for raw in raw_items:
        for tok in raw.split(","):
            tok = tok.strip()
            if not tok:
                continue
            p = Path(tok).expanduser().resolve()
            if not p.is_file():
                sys.exit(f"ERROR: --bind-files path not found: {tok}")
            if p.name in bound and bound[p.name]["local_path"] != str(p):
                sys.exit(f"ERROR: duplicate basename in --bind-files: {p.name}")
            bound[p.name] = {"local_path": str(p), "local_sha256": sha256_file(p)}
    return bound


def verify_code_provenance(
    bound_files: dict[str, str],
    code_sha_text: str,
    local_dir: Path | None = None,
) -> tuple[bool, list[str], dict[str, str]]:
    """Compare bound local SHA-256 against remote `.job_<id>.code_sha` (and local_dir copy if present)."""
    remote_hashes: dict[str, str] = {}
    for line in code_sha_text.splitlines():
        s = line.strip()
        if not s:
            continue
        parts = s.split(None, 1)
        if len(parts) == 2:
            digest, fname = parts[0].strip(), Path(parts[1].strip().lstrip("*")).name
            remote_hashes[fname] = digest

    mismatches: list[str] = []
    for fname, expected_sha in bound_files.items():
        r_sha = remote_hashes.get(fname)
        if not r_sha or r_sha == "MISSING":
            mismatches.append(f"{fname}: missing in remote .code_sha (expected {expected_sha[:12]})")
        elif r_sha != expected_sha:
            mismatches.append(f"{fname}: remote={r_sha[:12]} != submitted_local={expected_sha[:12]}")
        if local_dir is not None:
            local_copy = local_dir / fname
            if local_copy.is_file():
                l_sha = sha256_file(local_copy)
                if l_sha != expected_sha:
                    mismatches.append(f"{fname}: local_dir={l_sha[:12]} != submitted_local={expected_sha[:12]}")
    return (len(mismatches) == 0), mismatches, remote_hashes


def run_ssh(host: str, remote_cmd: str, timeout: int = 60) -> subprocess.CompletedProcess[str]:
    cmd = [
        "ssh",
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=15",
        "-o",
        "ServerAliveInterval=30",
        host,
        remote_cmd,
    ]
    return subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)


JETSON_APPROVAL_THRESHOLD_HOURS = 2.5


def build_wrapper_script(
    remote_dir: str,
    cmd: str,
    remote_exit: str,
    remote_code_sha: str,
    bound_files: dict[str, str],
    gpu: str | None = None,
) -> str:
    """Build atomic remote wrapper that aborts on cd failure or pre-flight SHA-256 mismatch."""
    sha_lines: list[str] = []
    if bound_files:
        sha_lines.append(f": > {shlex.quote(remote_code_sha)}")
        sha_lines.append("_PROV_MISMATCH=0")
        for fn in sorted(bound_files.keys()):
            exp_sha = bound_files[fn]
            qfn = shlex.quote(fn)
            sha_lines.extend([
                f"if [ -f {qfn} ]; then",
                f"  if command -v sha256sum >/dev/null 2>&1; then _LINE=$(sha256sum {qfn}); else _LINE=$(shasum -a 256 {qfn}); fi",
                f"  printf '%s\\n' \"$_LINE\" >> {shlex.quote(remote_code_sha)}",
                "  _GOT=$(printf '%s' \"$_LINE\" | awk '{print $1}')",
                f"  if [ \"$_GOT\" != {shlex.quote(exp_sha)} ]; then",
                f"    echo \"PROVENANCE_PREFLIGHT_MISMATCH: {fn} remote=$_GOT expected={exp_sha}\" >&2",
                "    _PROV_MISMATCH=1",
                "  fi",
                "else",
                f"  printf 'MISSING  %s\\n' {qfn} >> {shlex.quote(remote_code_sha)}",
                f"  echo \"PROVENANCE_PREFLIGHT_MISMATCH: {fn} MISSING in {remote_dir}\" >&2",
                "  _PROV_MISMATCH=1",
                "fi",
            ])
        sha_lines.extend([
            "if [ \"$_PROV_MISMATCH\" -ne 0 ]; then",
            f"  printf '99\\n' > {shlex.quote(remote_exit)}",
            "  exit 99",
            "fi",
        ])

    sha_block = ("\n".join(sha_lines) + "\n") if sha_lines else ""
    gpu_export = f"export CUDA_VISIBLE_DEVICES={shlex.quote(str(gpu))}\n" if gpu is not None else ""
    return (
        "#!/usr/bin/env bash\n"
        "set -uo pipefail\n"
        f"{gpu_export}"
        f"cd {shlex.quote(remote_dir)} || {{ echo \"FATAL: failed to cd {remote_dir}\" >&2; printf '127\\n' > {shlex.quote(remote_exit)}; exit 127; }}\n"
        f"{sha_block}"
        f"({cmd})\n"
        "RC=$?\n"
        f"printf '%s\\n' \"$RC\" > {shlex.quote(remote_exit)}\n"
        "exit $RC\n"
    )


def cmd_submit(args: argparse.Namespace) -> int:
    # 1. Enforce Jetson > 2.5h user approval gate (server GPUs run autonomously without duration limit)
    target_device = args.target_device
    if target_device == "auto":
        target_device = "jetson" if "jetson" in args.host.lower() else "server_gpu"
    if (
        target_device == "jetson"
        and args.estimated_hours is not None
        and args.estimated_hours > JETSON_APPROVAL_THRESHOLD_HOURS
        and not args.user_approved
    ):
        print(json.dumps({
            "tool": "remote_job",
            "action": "submit",
            "status": "BLOCKED_JETSON_APPROVAL_REQUIRED",
            "target_device": target_device,
            "host": args.host,
            "estimated_hours": args.estimated_hours,
            "jetson_task_notify_hours": JETSON_APPROVAL_THRESHOLD_HOURS,
            "reason": (
                f"Jetson job estimated at {args.estimated_hours}h exceeds {JETSON_APPROVAL_THRESHOLD_HOURS}h threshold. "
                "Notify user and obtain approval before re-running with `--user-approved`."
            ),
        }, indent=2, ensure_ascii=False))
        return 2

    # 2. Require --bind-files by default to prevent silent UNBOUND code provenance
    bound_detail = parse_bind_files(getattr(args, "bind_files", None))
    bound_files = {k: v["local_sha256"] for k, v in bound_detail.items()}
    if not bound_files and not getattr(args, "allow_unbound", False):
        print(json.dumps({
            "tool": "remote_job",
            "action": "submit",
            "status": "BLOCKED_MISSING_BIND_FILES",
            "reason": (
                "FMC v2.0 requires `--bind-files <script.py>` on submit for SHA-256 code provenance "
                "(pass `--allow-unbound` only for non-experiment ad-hoc maintenance commands)."
            ),
        }, indent=2, ensure_ascii=False))
        return 2

    state_dir = Path(args.state_dir).expanduser().resolve()
    state_dir.mkdir(parents=True, exist_ok=True)
    job_id = f"{args.job_name}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    # Immutable per-job JSON filename so repeated smoke/full runs never overwrite prior provenance
    job_file = state_dir / f"remote_job_{job_id}.json"

    remote_dir = args.remote_dir.rstrip("/")
    remote_log = f"{remote_dir}/{args.log_name}"
    remote_exit = f"{remote_dir}/.job_{job_id}.exit"
    remote_pid_file = f"{remote_dir}/.job_{job_id}.pid"
    remote_script = f"{remote_dir}/.job_{job_id}.sh"
    remote_code_sha = f"{remote_dir}/.job_{job_id}.code_sha"

    wrapper_body = build_wrapper_script(
        remote_dir=remote_dir,
        cmd=args.cmd,
        remote_exit=remote_exit,
        remote_code_sha=remote_code_sha,
        bound_files=bound_files,
        gpu=args.gpu,
    )

    if getattr(args, "dry_run", False):
        print(json.dumps({
            "tool": "remote_job",
            "action": "submit",
            "status": "APPROVED_DRY_RUN",
            "job_id": job_id,
            "job_file": str(job_file),
            "target_device": target_device,
            "estimated_hours": args.estimated_hours,
            "bound_files": bound_files,
            "wrapper_script": wrapper_body,
        }, indent=2, ensure_ascii=False))
        return 0

    remote_launch = (
        f"set -e\n"
        f"mkdir -p {shlex.quote(remote_dir)}\n"
        f"cat <<'__REMOTE_JOB_EOF__' > {shlex.quote(remote_script)}\n"
        f"{wrapper_body}"
        "__REMOTE_JOB_EOF__\n"
        f"chmod +x {shlex.quote(remote_script)}\n"
        f"rm -f {shlex.quote(remote_exit)}\n"
        f"nohup {shlex.quote(remote_script)} > {shlex.quote(remote_log)} 2>&1 < /dev/null &\n"
        f"PID=$!\n"
        f"echo \"$PID\" > {shlex.quote(remote_pid_file)}\n"
        f"echo \"$PID\"\n"
    )

    proc = run_ssh(args.host, remote_launch, timeout=args.ssh_timeout)
    if proc.returncode != 0:
        sys.stderr.write(f"ERROR: failed to submit remote job on {args.host}: {proc.stderr}\n")
        return proc.returncode or 1

    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    pid_str = lines[-1] if lines else ""
    if not pid_str.isdigit():
        sys.stderr.write(f"ERROR: could not parse remote PID from stdout: {proc.stdout!r}\n")
        return 1

    job_meta = {
        "job_id": job_id,
        "job_name": args.job_name,
        "host": args.host,
        "target_device": target_device,
        "estimated_hours": args.estimated_hours,
        "user_approved": bool(args.user_approved),
        "gpu": args.gpu,
        "remote_dir": remote_dir,
        "remote_script": remote_script,
        "remote_log": remote_log,
        "remote_exit": remote_exit,
        "remote_pid_file": remote_pid_file,
        "remote_code_sha": remote_code_sha if bound_files else None,
        "bound_files": bound_files,
        "bound_local_paths": {k: v["local_path"] for k, v in bound_detail.items()},
        "pid": int(pid_str),
        "cmd": args.cmd,
        "status": "running",
        "submitted_utc": datetime.now(timezone.utc).isoformat(),
    }
    job_file.write_text(json.dumps(job_meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "tool": "remote_job",
        "action": "submit",
        "job_file": str(job_file),
        **job_meta,
    }, ensure_ascii=False))
    return 0


def poll_once(job: dict, ssh_timeout: int, tail_lines: int) -> dict:
    probe = (
        f"if [ -f {shlex.quote(job['remote_exit'])} ]; then "
        f"  echo \"STATE=DONE\"; echo \"EXIT=$(cat {shlex.quote(job['remote_exit'])})\"; "
        f"elif kill -0 {int(job['pid'])} 2>/dev/null; then "
        f"  echo \"STATE=RUNNING\"; "
        f"else "
        f"  echo \"STATE=LOST\"; "
        f"fi; "
        f"echo \"---LOG_TAIL---\"; "
        f"tail -n {int(tail_lines)} {shlex.quote(job['remote_log'])} 2>/dev/null || true"
    )
    proc = run_ssh(job["host"], probe, timeout=ssh_timeout)
    if proc.returncode != 0:
        return {
            "state": "ssh_error",
            "exit_code": None,
            "stderr": proc.stderr.strip(),
            "log_tail": "",
        }
    head, _, tail = proc.stdout.partition("---LOG_TAIL---")
    state = "unknown"
    exit_code: int | None = None
    for line in head.splitlines():
        if line.startswith("STATE="):
            state = line.split("=", 1)[1].strip().lower()
        elif line.startswith("EXIT="):
            raw_rc = line.split("=", 1)[1].strip()
            if raw_rc.lstrip("-").isdigit():
                exit_code = int(raw_rc)
    return {
        "state": state,
        "exit_code": exit_code,
        "log_tail": tail.strip(),
    }


def cmd_poll(args: argparse.Namespace) -> int:
    job_file = Path(args.job_file).expanduser().resolve()
    if not job_file.is_file():
        sys.exit(f"ERROR: job file not found: {job_file}")
    job = json.loads(job_file.read_text(encoding="utf-8"))

    deadline = time.time() + args.timeout
    res = poll_once(job, ssh_timeout=args.ssh_timeout, tail_lines=args.tail_lines)
    while args.wait and res["state"] == "running" and time.time() < deadline:
        time.sleep(args.interval)
        res = poll_once(job, ssh_timeout=args.ssh_timeout, tail_lines=args.tail_lines)

    if res["state"] == "done":
        job["status"] = "completed" if res["exit_code"] == 0 else "failed"
        job["exit_code"] = res["exit_code"]
        job["finished_utc"] = datetime.now(timezone.utc).isoformat()
    elif res["state"] == "lost":
        job["status"] = "lost"
        job["finished_utc"] = datetime.now(timezone.utc).isoformat()
    job["last_polled_utc"] = datetime.now(timezone.utc).isoformat()
    job_file.write_text(json.dumps(job, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "tool": "remote_job",
        "action": "poll",
        "job_id": job["job_id"],
        "host": job["host"],
        "pid": job["pid"],
        "state": res["state"],
        "exit_code": res["exit_code"],
        "status": job["status"],
        "log_tail": res["log_tail"],
    }, ensure_ascii=False, indent=2))

    if res["state"] == "done":
        return 0 if res["exit_code"] == 0 else (res["exit_code"] or 1)
    if res["state"] == "running":
        return 124 if args.wait else 0
    return 1


def cmd_fetch(args: argparse.Namespace) -> int:
    job_file = Path(args.job_file).expanduser().resolve()
    if not job_file.is_file():
        sys.exit(f"ERROR: job file not found: {job_file}")
    job = json.loads(job_file.read_text(encoding="utf-8"))
    local_dir = Path(args.local_dir).expanduser().resolve()
    local_dir.mkdir(parents=True, exist_ok=True)

    files = args.files or ["metrics.json", Path(job["remote_log"]).name]
    fetched: list[str] = []
    missing: list[str] = []
    for rel in files:
        remote_src = f"{job['host']}:{job['remote_dir']}/{rel}"
        dest = local_dir / Path(rel).name
        proc = subprocess.run(
            ["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", remote_src, str(dest)],
            text=True,
            capture_output=True,
            timeout=args.ssh_timeout,
        )
        if proc.returncode == 0:
            fetched.append(str(dest))
        else:
            missing.append(f"{rel}: {proc.stderr.strip()}")

    provenance_status = "UNBOUND"
    provenance_mismatches: list[str] = []
    remote_code_hashes: dict[str, str] = {}
    bound_files = job.get("bound_files") or {}
    remote_code_sha = job.get("remote_code_sha")
    if bound_files:
        sha_name = Path(remote_code_sha).name if remote_code_sha else f".job_{job['job_id']}.code_sha"
        remote_sha_src = f"{job['host']}:{remote_code_sha or (job['remote_dir'] + '/' + sha_name)}"
        local_sha_dest = job_file.parent / sha_name
        sha_proc = subprocess.run(
            ["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", remote_sha_src, str(local_sha_dest)],
            text=True,
            capture_output=True,
            timeout=args.ssh_timeout,
        )
        if sha_proc.returncode != 0 or not local_sha_dest.is_file():
            provenance_status = "PROVENANCE_MISMATCH"
            provenance_mismatches.append(f"failed to fetch remote {sha_name}: {sha_proc.stderr.strip()}")
        else:
            fetched.append(str(local_sha_dest))
            ok, mismatches, remote_code_hashes = verify_code_provenance(
                bound_files, local_sha_dest.read_text(encoding="utf-8"), local_dir=local_dir
            )
            provenance_status = "OK" if ok else "PROVENANCE_MISMATCH"
            provenance_mismatches = mismatches
        job["provenance_status"] = provenance_status
        job["remote_code_hashes"] = remote_code_hashes
        job["provenance_mismatches"] = provenance_mismatches
        job_file.write_text(json.dumps(job, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "tool": "remote_job",
        "action": "fetch",
        "job_id": job["job_id"],
        "fetched": fetched,
        "missing": missing,
        "provenance_status": provenance_status,
        "remote_code_hashes": remote_code_hashes,
        "provenance_mismatches": provenance_mismatches,
    }, ensure_ascii=False, indent=2))
    if provenance_status == "PROVENANCE_MISMATCH":
        return 2
    return 0 if not missing else 1


def cmd_kill(args: argparse.Namespace) -> int:
    job_file = Path(args.job_file).expanduser().resolve()
    if not job_file.is_file():
        sys.exit(f"ERROR: job file not found: {job_file}")
    job = json.loads(job_file.read_text(encoding="utf-8"))
    pid = int(job["pid"])
    kill_cmd = (
        f"kill -TERM -{pid} 2>/dev/null || kill -TERM {pid} 2>/dev/null || true; "
        f"sleep 1; "
        f"if kill -0 {pid} 2>/dev/null; then echo KILL_STATE=STILL_ALIVE; else echo KILL_STATE=TERMINATED; fi"
    )
    proc = run_ssh(job["host"], kill_cmd, timeout=args.ssh_timeout)
    if proc.returncode != 0:
        print(json.dumps({
            "tool": "remote_job",
            "action": "kill",
            "status": "ssh_error",
            "job_id": job["job_id"],
            "pid": pid,
            "rc": proc.returncode,
            "stderr": proc.stderr.strip(),
        }, ensure_ascii=False))
        return proc.returncode or 1

    terminated = "KILL_STATE=TERMINATED" in proc.stdout
    if terminated:
        job["status"] = "killed"
        job["killed_utc"] = datetime.now(timezone.utc).isoformat()
        job_file.write_text(json.dumps(job, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "tool": "remote_job",
        "action": "kill",
        "status": "killed" if terminated else "still_alive",
        "job_id": job["job_id"],
        "pid": pid,
        "rc": proc.returncode,
    }, ensure_ascii=False))
    return 0 if terminated else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Detached SSH GPU/Jetson job runner (submit / poll / fetch / kill).")
    sub = parser.add_subparsers(dest="subcmd", required=True)

    p_sub = sub.add_parser("submit", help="Launch a detached nohup GPU/Jetson job on a remote SSH host.")
    p_sub.add_argument("--host", required=True, help="SSH host alias (e.g. cityu, cityu_2, jetson).")
    p_sub.add_argument("--remote-dir", required=True, help="Remote working directory.")
    p_sub.add_argument("--cmd", required=True, help="Shell command to execute remotely.")
    p_sub.add_argument("--job-name", required=True, help="Short local job label (e.g. pilot, route_1).")
    p_sub.add_argument("--gpu", default=None, help="Optional CUDA_VISIBLE_DEVICES index.")
    p_sub.add_argument("--log-name", default="run.log", help="Remote log filename (default: run.log).")
    p_sub.add_argument("--state-dir", default=".bridge", help="Local directory for remote_job JSON state.")
    p_sub.add_argument(
        "--target-device",
        default="auto",
        choices=["auto", "server_gpu", "jetson"],
        help="Execution target ('jetson' enforces >2.5h user approval gate; 'server_gpu' runs autonomously).",
    )
    p_sub.add_argument(
        "--estimated-hours",
        type=float,
        default=None,
        help="Estimated wall-clock runtime in hours (required to trigger >2.5h gate on Jetson).",
    )
    p_sub.add_argument(
        "--user-approved",
        action="store_true",
        help="Acknowledge explicit user approval for a Jetson task exceeding 2.5 hours.",
    )
    p_sub.add_argument(
        "--bind-files",
        nargs="+",
        default=None,
        help="Local script/file path(s) to SHA-256 bind before execution and verify remotely before launch and on fetch.",
    )
    p_sub.add_argument(
        "--allow-unbound",
        action="store_true",
        help="Explicitly allow launching a non-experiment command without --bind-files.",
    )
    p_sub.add_argument("--dry-run", action="store_true", help="Validate gates & emit wrapper script without SSH launch.")
    p_sub.add_argument("--ssh-timeout", type=int, default=60)
    p_sub.set_defaults(func=cmd_submit)

    p_poll = sub.add_parser("poll", help="Check (or wait for) a submitted remote job.")
    p_poll.add_argument("--job-file", required=True, help="Path to remote_job_<name>.json.")
    p_poll.add_argument("--wait", action="store_true", help="Wait until job exits or --timeout expires.")
    p_poll.add_argument("--interval", type=int, default=15, help="Poll interval seconds (default: 15).")
    p_poll.add_argument("--timeout", type=int, default=1800, help="Max wait seconds (default: 1800).")
    p_poll.add_argument("--tail-lines", type=int, default=20, help="Log tail lines to return.")
    p_poll.add_argument("--ssh-timeout", type=int, default=60)
    p_poll.set_defaults(func=cmd_poll)

    p_fetch = sub.add_parser("fetch", help="Fetch output files from remote_dir to local_dir via scp.")
    p_fetch.add_argument("--job-file", required=True, help="Path to remote_job_<name>.json.")
    p_fetch.add_argument("--local-dir", required=True, help="Local destination directory.")
    p_fetch.add_argument("--files", nargs="*", default=None, help="Relative filenames in remote_dir.")
    p_fetch.add_argument("--ssh-timeout", type=int, default=120)
    p_fetch.set_defaults(func=cmd_fetch)

    p_kill = sub.add_parser("kill", help="Send SIGTERM to a submitted remote job.")
    p_kill.add_argument("--job-file", required=True, help="Path to remote_job_<name>.json.")
    p_kill.add_argument("--ssh-timeout", type=int, default=30)
    p_kill.set_defaults(func=cmd_kill)

    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
