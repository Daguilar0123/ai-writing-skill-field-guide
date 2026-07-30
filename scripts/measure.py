#!/usr/bin/env python3
"""Measure adoption and upkeep for every repo in candidates.txt.

Why this exists: star counts are a lagging popularity signal and say nothing
about whether a skill is still being improved. This script pairs stars with a
composite Upkeep Index so a dead 14k-star snapshot can't outrank a live project.

Requires: `gh` CLI, authenticated (`gh auth status`).
Usage:
    python3 scripts/measure.py                     # write data/snapshot-<today>.{json,csv}
    python3 scripts/measure.py --out data/foo.json
    python3 scripts/measure.py --repo blader/humanizer   # spot-check one

Metric definition lives in docs/METHODOLOGY.md. Keep the two in sync.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = ROOT / "scripts" / "candidates.txt"

# Upkeep Index component ceilings. They sum to 100.
W_FRESHNESS = 30
W_SUSTAINED = 30
W_VELOCITY = 20
W_RELEASES = 20


def gh_json(path: str):
    """GET an API path, return parsed JSON, or None on failure."""
    r = subprocess.run(
        ["gh", "api", path], capture_output=True, text=True, timeout=90
    )
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return None


def gh_count(path: str) -> int:
    """Total items for a paginated endpoint.

    Asks for per_page=1 and reads the Link header's rel="last" page number --
    one request instead of walking every page. Falls back to counting a single
    100-item page when there is no Link header (fewer than 2 items).
    """
    r = subprocess.run(
        ["gh", "api", "--include", f"{path}{'&' if '?' in path else '?'}per_page=1"],
        capture_output=True,
        text=True,
        timeout=90,
    )
    if r.returncode == 0:
        m = re.search(r'[?&]page=(\d+)>;\s*rel="last"', r.stdout)
        if m:
            return int(m.group(1))
    data = gh_json(f"{path}{'&' if '?' in path else '?'}per_page=100")
    return len(data) if isinstance(data, list) else 0


def commit_activity(repo: str, attempts: int = 4) -> list | None:
    """Fetch weekly commit activity, polling the async stats endpoint.

    GitHub computes /stats/* on demand: the first request returns 202 with an
    empty body and schedules the job. Retrying without a delay usually returns
    empty again, which is why a naive single call leaves most repos with no
    data. Poll with a short backoff and give up rather than guess.
    """
    for i in range(attempts):
        data = gh_json(f"repos/{repo}/stats/commit_activity")
        if isinstance(data, list) and data:
            return data
        if i < attempts - 1:
            time.sleep(1.5 * (i + 1))
    return None


def grade(score: float) -> str:
    for cut, g in (
        (85, "A+"), (75, "A"), (65, "B+"), (55, "B"),
        (45, "C+"), (35, "C"), (25, "D"),
    ):
        if score >= cut:
            return g
    return "F"


def freshness_points(idle_days: int) -> int:
    """Recency of the last push. A repo idle >90d scores zero -- that is the
    line where 'quiet' becomes 'abandoned' for a fast-moving ecosystem."""
    for limit, pts in ((7, 30), (14, 25), (30, 20), (60, 10), (90, 5)):
        if idle_days <= limit:
            return pts
    return 0


def measure(repo: str, category: str, now: datetime) -> dict | None:
    meta = gh_json(f"repos/{repo}")
    if not meta:
        print(f"  ! {repo}: fetch failed (renamed, deleted, or rate-limited)", file=sys.stderr)
        return None

    created = datetime.fromisoformat(meta["created_at"].replace("Z", "+00:00"))
    pushed = datetime.fromisoformat(meta["pushed_at"].replace("Z", "+00:00"))
    days_alive = max((now - created).days, 1)
    weeks_alive = max(days_alive / 7.0, 1.0)
    idle_days = (now - pushed).days

    since30 = f"{(now.timestamp() - 30 * 86400):.0f}"
    since30_iso = datetime.fromtimestamp(float(since30), timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    commits_total = gh_count(f"repos/{repo}/commits")
    commits_30d = gh_count(f"repos/{repo}/commits?since={since30_iso}")
    tags = gh_count(f"repos/{repo}/tags")

    weekly = commit_activity(repo)
    active_weeks = (
        sum(1 for w in weekly if w.get("total", 0) > 0) if weekly else None
    )

    velocity = commits_total / weeks_alive
    # The API window is 52 weeks, so cap the denominator to keep the ratio honest
    # for repos older than a year.
    sustained = (active_weeks / min(weeks_alive, 52.0)) if active_weeks is not None else None

    earned = (
        freshness_points(idle_days)
        + min(velocity * 4, W_VELOCITY)
        + min(tags * 2, W_RELEASES)
    )
    if sustained is not None:
        earned += min(sustained, 1.0) * W_SUSTAINED
        possible = 100.0
    else:
        # Sustained data genuinely unavailable (stats endpoint never warmed).
        # Score on the components we DO have and rescale to 100 rather than
        # charging the repo 30 points for GitHub's cache miss.
        possible = 100.0 - W_SUSTAINED
    score = earned * (100.0 / possible)

    # Young repos inflate: freshness and velocity both reward a burst of
    # initial commits, and a 9-day-old repo can out-score one with 6 months of
    # steady work. Expose that instead of hiding it -- a low-confidence A is
    # "promising", not "proven".
    if days_alive < 30:
        confidence = "low"
    elif days_alive < 90:
        confidence = "medium"
    else:
        confidence = "high"

    return {
        "repo": repo,
        "category": category,
        "stars": meta["stargazers_count"],
        "forks": meta["forks_count"],
        "open_issues": meta["open_issues_count"],
        "license": (meta.get("license") or {}).get("spdx_id") or "none",
        "created": created.date().isoformat(),
        "last_push": pushed.date().isoformat(),
        "days_alive": days_alive,
        "idle_days": idle_days,
        "commits_total": commits_total,
        "commits_30d": commits_30d,
        "commits_per_week": round(velocity, 2),
        "active_weeks_52": active_weeks,
        "sustained_ratio": round(sustained, 3) if sustained is not None else None,
        "sustained_available": sustained is not None,
        "tags": tags,
        "upkeep_score": round(score, 1),
        "upkeep_grade": grade(score),
        "confidence": confidence,
    }


def load_candidates(only: str | None) -> list[tuple[str, str]]:
    out = []
    for line in CANDIDATES.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        repo = parts[0]
        cat = parts[1] if len(parts) > 1 else "uncategorized"
        if only and repo != only:
            continue
        out.append((repo, cat))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", help="output .json path (a sibling .csv is written too)")
    ap.add_argument("--repo", help="measure a single owner/repo from candidates.txt")
    args = ap.parse_args()

    if subprocess.run(["gh", "auth", "status"], capture_output=True).returncode != 0:
        print("gh is not authenticated. Run: gh auth login", file=sys.stderr)
        return 1

    now = datetime.now(timezone.utc)
    targets = load_candidates(args.repo)
    if not targets:
        print(f"no candidates matched (looked in {CANDIDATES})", file=sys.stderr)
        return 1

    print(f"Measuring {len(targets)} repos as of {now.date()} ...", file=sys.stderr)
    rows = []
    for i, (repo, cat) in enumerate(targets, 1):
        print(f"  [{i}/{len(targets)}] {repo}", file=sys.stderr)
        row = measure(repo, cat, now)
        if row:
            rows.append(row)

    rows.sort(key=lambda r: -r["stars"])
    payload = {
        "measured_at": now.isoformat(),
        "measured_by": "scripts/measure.py",
        "repo_count": len(rows),
        "metric_weights": {
            "freshness": W_FRESHNESS,
            "sustained": W_SUSTAINED,
            "velocity": W_VELOCITY,
            "releases": W_RELEASES,
        },
        "repos": rows,
    }

    out = Path(args.out) if args.out else ROOT / "data" / f"snapshot-{now.date()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")

    csv_path = out.with_suffix(".csv")
    with csv_path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"\nwrote {out}\nwrote {csv_path}", file=sys.stderr)
    print(
        f"\n{'REPO':<42}{'STARS':>7}{'CMTS':>6}{'30d':>5}{'TAGS':>6}{'IDLE':>6}"
        f"{'SCORE':>7}  {'GRADE':<6}CONF"
    )
    for r in rows:
        print(
            f"{r['repo']:<42}{r['stars']:>7}{r['commits_total']:>6}{r['commits_30d']:>5}"
            f"{r['tags']:>6}{r['idle_days']:>6}{r['upkeep_score']:>7}  "
            f"{r['upkeep_grade']:<6}{r['confidence']}"
        )
    low = [r for r in rows if r["confidence"] == "low"]
    if low:
        print(
            f"\n{len(low)} repo(s) under 30 days old -- scores are provisional: "
            + ", ".join(r["repo"] for r in low)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
