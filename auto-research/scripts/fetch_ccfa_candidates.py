#!/usr/bin/env python3
"""Zero-LLM-cost Route A candidate fetcher (v2: strict accepted-only filter + GitHub code check + zero-priming briefs).

Fixes v1 defects:
  - Rejects `submitted`, `under review`, `workshop`, `findings`, `preprint`, and non-CS medical false positives.
  - Only accepts papers whose arXiv `comment` explicitly indicates acceptance at one of the 11 CCF-A venues.
  - Optional `--verify-github` verifies the GitHub repository exists and contains actual source code (not README-only).
  - Optional `--emit-source-briefs <dir>` emits zero-priming factual `source_brief.md` files passing `check_run_guards --mode source_brief`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = ROOT_DIR / "ideas" / "raw"
DEFAULT_VERIFIED_LEDGER = ROOT_DIR / "VERIFIED_PAPERS.md"

ARXIV_ID_RE = re.compile(r"\b(\d{4}\.\d{4,5})(?:v\d+)?\b")
OWNER_REPO_RE = re.compile(r"^(?:https?://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$", re.IGNORECASE)

CCF_A_VENUES = [
    "NeurIPS",
    "ICML",
    "ICLR",
    "AAAI",
    "ACL",
    "CVPR",
    "ICCV",
    "KDD",
    "SIGIR",
    "WWW",
    "ACM MM",
    "MobiCom",
    "MobiSys",
    "SenSys",
    "UbiComp",
    "IMWUT",
    "CHI",
]

GITHUB_URL_RE = re.compile(r"https?://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
VENUE_PATTERNS = {
    v: re.compile(rf"\b{re.escape(v)}\b", re.IGNORECASE) for v in CCF_A_VENUES
}
VENUE_PATTERNS["ACM MM"] = re.compile(r"\b(ACM\s*MM|ACM\s+Multimedia)\b", re.IGNORECASE)
VENUE_PATTERNS["WWW"] = re.compile(r"\b(WWW|TheWebConf|Web\s+Conference)\b", re.IGNORECASE)
VENUE_PATTERNS["IMWUT"] = re.compile(r"\b(?:PACM\s+)?IMWUT\b", re.IGNORECASE)

REJECT_COMMENT_RE = re.compile(
    r"\b(not\s+accepted|rejected|withdrawn|desk\s+reject(?:ed)?|"
    r"under\s+review|submit(?:ted)?\s+to|submission\s+to|workshop|findings\b|"
    r"preprint|extended\s+abstract|demo\b|competition|challenge|tech(?:nical)?\s+report)\b",
    re.IGNORECASE,
)
ACCEPT_SIGNAL_RE = re.compile(
    r"\b(accepted|to\s+appear|published\s+(?:at|in)|camera[- ]ready|main\s+conference|"
    r"proceedings|oral|spotlight|poster)\b|"
    r"\b(?:NeurIPS|ICML|ICLR|AAAI|ACL|CVPR|ICCV|KDD|SIGIR|WWW|TheWebConf|ACM\s*MM|ACM\s+Multimedia|"
    r"MobiCom|MobiSys|SenSys|UbiComp|IMWUT|CHI)\s*['’]?(?:20)?2[4-9]\b",
    re.IGNORECASE,
)
MEDICAL_FALSE_POS_RE = re.compile(
    r"\b(clinical|radiology|pathology|mri|ct\s+scan|tumor|lesion|biomedical|histopathology|ecg|ultrasound|medical\s+image)\b",
    re.IGNORECASE,
)
CODE_EXTENSIONS = {".py", ".cpp", ".cc", ".c", ".cu", ".h", ".rs", ".ts", ".js", ".go", ".java", ".sh"}
CODE_DIRS = {"src", "scripts", "models", "eval", "evaluation", "agents", "core", "lib", "experiments", "benchmark", "benchmarks"}
CODE_FILES = {"setup.py", "pyproject.toml", "requirements.txt", "makefile", "dockerfile", "cargo.toml"}


def detect_accepted_venues(comment: str) -> list[str]:
    if not comment or REJECT_COMMENT_RE.search(comment):
        return []
    if not ACCEPT_SIGNAL_RE.search(comment):
        return []
    return [v for v, pat in VENUE_PATTERNS.items() if pat.search(comment)]


def normalize_arxiv_id(text: str) -> str:
    m = ARXIV_ID_RE.search(text or "")
    return m.group(1) if m else ""


def normalize_github_repo(text: str) -> str:
    cleaned = (text or "").strip().strip("`").strip()
    if not cleaned or cleaned in {"—", "-", "none", "None", "TBD"}:
        return ""
    m = GITHUB_URL_RE.search(cleaned)
    if m:
        owner, repo = m.group(1), m.group(2)
    else:
        m2 = OWNER_REPO_RE.match(cleaned.rstrip("/"))
        if not m2:
            return ""
        owner, repo = m2.group(1), m2.group(2)
    repo = repo.rstrip(".,);]").removesuffix(".git")
    return f"{owner}/{repo}".lower()


def normalize_title(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def load_verified_ledger(ledger_path: Path, scope: str = "all") -> dict:
    """Parse auto-research/VERIFIED_PAPERS.md into normalized lookup sets."""
    ledger: dict = {
        "path": str(ledger_path),
        "exists": False,
        "scope": scope,
        "row_count": 0,
        "arxiv_ids": {},
        "github_repos": {},
        "titles": {},
    }
    if not ledger_path.is_file():
        return ledger
    ledger["exists"] = True

    for raw_line in ledger_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip("|").split("|")]
        if len(cells) < 5:
            continue
        # Skip header and markdown separator lines
        if cells[0].lower() in {"paper", "title"} or all(set(c) <= {"-", ":", " "} for c in cells[:3]):
            continue
        paper_title, _venue, arxiv_cell, gh_cell, stage_cell = cells[:5]
        stage_low = stage_cell.lower()
        if scope == "gpu_only" and "stage2" not in stage_low and "gpu" not in stage_low:
            continue

        ledger["row_count"] += 1
        aid = normalize_arxiv_id(arxiv_cell)
        if aid:
            ledger["arxiv_ids"][aid] = paper_title
        repo = normalize_github_repo(gh_cell)
        if repo:
            ledger["github_repos"][repo] = paper_title
        ntitle = normalize_title(paper_title)
        if len(ntitle) >= 12:
            ledger["titles"][ntitle] = paper_title
    return ledger


def is_already_verified(item: dict, ledger: dict) -> tuple[bool, str]:
    """Return (True, reason) if item matches any entry in the verified ledger."""
    if not ledger or not ledger.get("row_count"):
        return False, ""

    aid = normalize_arxiv_id(str(item.get("url", ""))) or normalize_arxiv_id(str(item.get("arxiv_id", "")))
    if aid and aid in ledger["arxiv_ids"]:
        return True, f"arxiv:{aid} ({ledger['arxiv_ids'][aid][:60]})"

    repos_to_check = list(item.get("github_repos") or [])
    canon = (item.get("github_verification") or {}).get("canonical_url")
    if canon:
        repos_to_check.append(canon)
    for rurl in repos_to_check:
        nrepo = normalize_github_repo(str(rurl))
        if nrepo and nrepo in ledger["github_repos"]:
            return True, f"github:{nrepo} ({ledger['github_repos'][nrepo][:60]})"

    ntitle = normalize_title(str(item.get("title", "")))
    if len(ntitle) >= 12 and ntitle in ledger["titles"]:
        return True, f"title ({ledger['titles'][ntitle][:60]})"

    return False, ""


def filter_verified_papers(items: list[dict], ledger: dict) -> tuple[list[dict], list[dict]]:
    kept: list[dict] = []
    excluded: list[dict] = []
    for p in items:
        matched, reason = is_already_verified(p, ledger)
        if matched:
            excluded.append({
                "title": p.get("title", ""),
                "url": p.get("url", ""),
                "github_repos": p.get("github_repos", []),
                "match_reason": reason,
            })
        else:
            kept.append(p)
    return kept, excluded


def verify_github_repo(repo_url: str, min_stars: int = 20, timeout: int = 10) -> dict:
    m = GITHUB_URL_RE.search(repo_url)
    if not m:
        return {"verified": False, "reason": "invalid_url", "stars": 0, "files": []}
    owner, repo = m.group(1), m.group(2).removesuffix(".git")
    headers = {
        "User-Agent": "mobile-agent-auto-research/2.1",
        "Accept": "application/vnd.github+json",
    }

    # 1. Check repo metadata & GitHub star threshold first (saves contents API calls on low-star repos)
    meta_url = f"https://api.github.com/repos/{owner}/{repo}"
    stars = 0
    forks = 0
    try:
        with urllib.request.urlopen(urllib.request.Request(meta_url, headers=headers), timeout=timeout) as resp:
            if resp.status != 200:
                return {"verified": False, "reason": f"meta_http_{resp.status}", "stars": 0, "files": []}
            meta = json.loads(resp.read().decode("utf-8"))
            stars = int(meta.get("stargazers_count", 0))
            forks = int(meta.get("forks_count", 0))
    except urllib.error.HTTPError as exc:
        return {"verified": False, "reason": f"meta_http_{exc.code}", "stars": 0, "files": []}
    except Exception as exc:
        return {"verified": False, "reason": f"meta_error:{exc}", "stars": 0, "files": []}

    if stars < min_stars:
        return {
            "verified": False,
            "reason": f"below_min_stars ({stars} < {min_stars})",
            "stars": stars,
            "forks": forks,
            "files": [],
            "canonical_url": f"https://github.com/{owner}/{repo}",
        }

    # 2. Verify repo contains real implementation source code (not README-only)
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents"
    try:
        with urllib.request.urlopen(urllib.request.Request(api_url, headers=headers), timeout=timeout) as resp:
            if resp.status != 200:
                return {"verified": False, "reason": f"http_{resp.status}", "stars": stars, "files": []}
            items = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"verified": False, "reason": f"http_{exc.code}", "stars": stars, "files": []}
    except Exception as exc:
        return {"verified": False, "reason": f"error:{exc}", "stars": stars, "files": []}

    if not isinstance(items, list) or not items:
        return {"verified": False, "reason": "empty_repo", "stars": stars, "files": []}

    names = [str(it.get("name", "")) for it in items if isinstance(it, dict)]
    has_code = False
    for it in items:
        if not isinstance(it, dict):
            continue
        name = str(it.get("name", ""))
        low = name.lower()
        itype = it.get("type")
        if itype == "file" and (Path(low).suffix in CODE_EXTENSIONS or low in CODE_FILES):
            has_code = True
            break
        if itype == "dir" and (low in CODE_DIRS or (not low.startswith(".") and low not in {"assets", "images", "figures", "figs", "docs", "static"})):
            has_code = True
            break

    return {
        "verified": has_code,
        "reason": "ok" if has_code else "readme_or_assets_only",
        "stars": stars,
        "forks": forks,
        "files": names[:20],
        "canonical_url": f"https://github.com/{owner}/{repo}",
    }


def fetch_arxiv(query: str, max_results: int, timeout: int) -> list[dict]:
    params = urllib.parse.urlencode({
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    })
    url = f"https://export.arxiv.org/api/query?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "mobile-agent-auto-research/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        xml_data = resp.read()

    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    root = ET.fromstring(xml_data)
    items: list[dict] = []

    for entry in root.findall("atom:entry", ns):
        title = " ".join((entry.findtext("atom:title", default="", namespaces=ns) or "").split())
        summary = " ".join((entry.findtext("atom:summary", default="", namespaces=ns) or "").split())
        comment = " ".join((entry.findtext("arxiv:comment", default="", namespaces=ns) or "").split())
        paper_url = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "")[:10]
        authors = [
            (a.findtext("atom:name", default="", namespaces=ns) or "").strip()
            for a in entry.findall("atom:author", ns)
        ]

        blob = f"{title} {comment} {summary}"
        repos = sorted(set(
            f"https://github.com/{m.group(1)}/{m.group(2).rstrip('.,);]').removesuffix('.git')}"
            for m in GITHUB_URL_RE.finditer(blob)
        ))
        accepted_venues = detect_accepted_venues(comment)

        items.append({
            "source": "arxiv",
            "title": title,
            "published": published,
            "url": paper_url,
            "authors": authors[:5],
            "comment": comment,
            "accepted_ccf_a_venues": accepted_venues,
            "github_repos": repos,
            "abstract": summary,
        })
    return items


def emit_source_briefs(items: list[dict], brief_root: Path) -> list[str]:
    brief_root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for idx, p in enumerate(items, 1):
        slug = re.sub(r"[^A-Za-z0-9]+", "_", p["title"]).strip("_")[:36]
        pdir = brief_root / f"P{idx}_{slug}"
        pdir.mkdir(parents=True, exist_ok=True)
        gh_verif = p.get("github_verification", {})
        repo = gh_verif.get("canonical_url") or (p["github_repos"][0] if p["github_repos"] else "None")
        gh_files = gh_verif.get("files", [])
        gh_stars = gh_verif.get("stars", "unverified")
        venues = ", ".join(p.get("accepted_ccf_a_venues", [])) or "Unknown"
        md = (
            f"# Factual Source Brief: {p['title']}\n\n"
            f"- **Accepted Venue (from arXiv comment)**: {venues}\n"
            f"- **arXiv Comment**: {p['comment']}\n"
            f"- **Published**: {p['published']}\n"
            f"- **arXiv URL**: {p['url']}\n"
            f"- **Authors**: {', '.join(p['authors'])}\n"
            f"- **Verified GitHub Repository**: {repo} (stars={gh_stars})\n"
            f"- **Top-Level Repo Entries**: `{', '.join(gh_files) if gh_files else 'unverified'}`\n\n"
            f"## Abstract (Verbatim)\n{p['abstract']}\n"
        )
        bp = pdir / "source_brief.md"
        bp.write_text(md, encoding="utf-8")
        written.append(str(bp))
    return written


def render_markdown(
    items: list[dict],
    query: str,
    only_open_source: bool,
    only_ccf_a: bool,
    verified_gh: bool,
    min_stars: int,
    excluded_verified_count: int = 0,
    exclude_ledger_label: str = "",
) -> str:
    lines = [
        "# Route A Strictly Accepted CCF-A Open-Source Candidate Pool",
        "",
        f"- **Generated UTC**: {datetime.now(timezone.utc).isoformat()}",
        f"- **Query**: `{query}`",
        f"- **Filters**: `only_open_source={only_open_source}`, `only_ccf_a={only_ccf_a}`, `verify_github={verified_gh}`, `min_stars={min_stars}`",
        f"- **Excluded Already-Verified Papers**: `{excluded_verified_count}`" + (f" (ledger: `{exclude_ledger_label}`)" if exclude_ledger_label else " (disabled)"),
        f"- **Matched New Papers**: `{len(items)}`",
        "",
        "| # | Date | Stars | Accepted Venue | Comment | Title | GitHub Repo | arXiv |",
        "| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |",
    ]
    for idx, p in enumerate(items, 1):
        venues = ", ".join(p["accepted_ccf_a_venues"]) or "Unverified"
        stars = p.get("github_verification", {}).get("stars", "—")
        repo = p.get("github_verification", {}).get("canonical_url") or (p["github_repos"][0] if p["github_repos"] else "—")
        title = p["title"].replace("|", "/")
        comment = p["comment"].replace("|", "/")[:70]
        lines.append(f"| {idx} | {p['published']} | {stars} | {venues} | {comment} | {title} | {repo} | {p['url']} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch strictly accepted Route A CCF-A open-source papers via arXiv API (zero LLM cost)."
    )
    parser.add_argument(
        "--track",
        choices=["MobiCom", "UbiComp"],
        default="MobiCom",
        help="Target track: MobiCom defaults to --min-stars 20; UbiComp defaults to --min-stars 0 (allows trace/dataset papers).",
    )
    parser.add_argument(
        "--topic",
        default='("LLM agent" OR "GUI agent" OR "agent memory" OR "tool use" OR "KV cache" OR "speculative decoding" OR "context compression")',
        help="arXiv topic expression.",
    )
    parser.add_argument(
        "--venue-filter",
        default="",
        help="Optional specific venue name to include in query (e.g., ICLR, NeurIPS, ICML, MobiCom, UbiComp, CHI).",
    )
    parser.add_argument("--max-results", type=int, default=60, help="Raw records to fetch (default: 60).")
    parser.add_argument("--only-open-source", action="store_true", help="Require a github.com URL.")
    parser.add_argument(
        "--only-ccf-a",
        action="store_true",
        help="Require explicit acceptance at one of the CCF-A AI/Mobile/UbiComp venues (rejects under review / submitted / workshop / not accepted).",
    )
    parser.add_argument(
        "--verify-github",
        action="store_true",
        help="Query GitHub API to verify repo exists, meets --min-stars, and contains real implementation code.",
    )
    parser.add_argument(
        "--min-stars",
        type=int,
        default=None,
        help="Minimum GitHub stars required when --verify-github is enabled (default: 20 for MobiCom, 0 for UbiComp).",
    )
    parser.add_argument("--allow-medical", action="store_true", help="Do not filter out clinical/medical-imaging hits.")
    parser.add_argument(
        "--exclude-ledger",
        default=str(DEFAULT_VERIFIED_LEDGER),
        help="Path to VERIFIED_PAPERS.md ledger for automatic deduplication (default: auto-research/VERIFIED_PAPERS.md).",
    )
    parser.add_argument(
        "--exclude-scope",
        choices=["all", "gpu_only"],
        default="all",
        help="Exclude 'all' rows in ledger (Stage 2+ and Stage 1C screened) or 'gpu_only' (Stage 2+ initialized/verified only).",
    )
    parser.add_argument(
        "--no-exclude-ledger",
        action="store_true",
        help="Disable automatic exclusion of previously verified/screened papers.",
    )
    parser.add_argument("--emit-source-briefs", default="", help="Optional directory to write zero-priming source_brief.md files.")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output directory.")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout seconds.")
    parser.add_argument("--dry-run", action="store_true", help="Print query and exit without network call.")
    args = parser.parse_args()
    if args.min_stars is None:
        args.min_stars = 0 if args.track == "UbiComp" else 20

    ledger_path = Path(args.exclude_ledger).expanduser().resolve() if not args.no_exclude_ledger and args.exclude_ledger else None
    verified_ledger = load_verified_ledger(ledger_path, scope=args.exclude_scope) if ledger_path else {"row_count": 0, "exists": False}

    query_parts = [f"all:{args.topic}" if not args.topic.startswith(("all:", "ti:", "abs:")) else args.topic]
    if args.venue_filter:
        query_parts.append(f'co:"{args.venue_filter}"')
    query = " AND ".join(query_parts)

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "track": args.track,
            "min_stars": args.min_stars,
            "query": query,
            "ccf_a_venues": CCF_A_VENUES,
            "only_open_source": args.only_open_source,
            "only_ccf_a": args.only_ccf_a,
            "verify_github": args.verify_github,
            "exclude_ledger": str(ledger_path) if ledger_path else None,
            "exclude_scope": args.exclude_scope if ledger_path else None,
            "verified_ledger_entries": verified_ledger.get("row_count", 0),
        }, indent=2, ensure_ascii=False))
        return 0

    try:
        raw_items = fetch_arxiv(query, max_results=args.max_results, timeout=args.timeout)
    except Exception as exc:
        sys.exit(f"ERROR: failed to query arXiv API: {exc}")

    filtered = raw_items
    if not args.allow_medical:
        filtered = [p for p in filtered if not MEDICAL_FALSE_POS_RE.search(f"{p['title']} {p['abstract']}")]
    if args.only_open_source:
        filtered = [p for p in filtered if p["github_repos"]]
    if args.only_ccf_a:
        filtered = [p for p in filtered if p["accepted_ccf_a_venues"]]

    # Deduplicate against VERIFIED_PAPERS.md BEFORE calling GitHub API to save rate limit
    excluded_verified: list[dict] = []
    if ledger_path and verified_ledger.get("row_count", 0) > 0:
        filtered, excluded_verified = filter_verified_papers(filtered, verified_ledger)

    if args.verify_github:
        verified_items: list[dict] = []
        for p in filtered:
            for rurl in p["github_repos"]:
                vres = verify_github_repo(rurl, min_stars=args.min_stars, timeout=min(args.timeout, 12))
                if vres["verified"]:
                    p["github_verification"] = vres
                    verified_items.append(p)
                    break
        filtered = verified_items

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    json_path = out_dir / f"{stamp}_candidates.json"
    md_path = out_dir / f"{stamp}_candidates.md"

    json_path.write_text(json.dumps({
        "query": query,
        "fetched_count": len(raw_items),
        "filtered_count": len(filtered),
        "verified_github": args.verify_github,
        "min_stars": args.min_stars,
        "exclude_ledger": str(ledger_path) if ledger_path else None,
        "exclude_scope": args.exclude_scope if ledger_path else None,
        "excluded_already_verified_count": len(excluded_verified),
        "excluded_already_verified": excluded_verified,
        "items": filtered,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(
        render_markdown(
            filtered,
            query,
            args.only_open_source,
            args.only_ccf_a,
            args.verify_github,
            args.min_stars,
            excluded_verified_count=len(excluded_verified),
            exclude_ledger_label=ledger_path.name if ledger_path else "",
        ),
        encoding="utf-8",
    )

    emitted_briefs = []
    if args.emit_source_briefs and filtered:
        emitted_briefs = emit_source_briefs(filtered, Path(args.emit_source_briefs).expanduser().resolve())

    print(json.dumps({
        "tool": "fetch_ccfa_candidates",
        "fetched_count": len(raw_items),
        "excluded_already_verified_count": len(excluded_verified),
        "filtered_count": len(filtered),
        "json_file": str(json_path),
        "md_file": str(md_path),
        "emitted_briefs_count": len(emitted_briefs),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
