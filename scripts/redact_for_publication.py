#!/usr/bin/env python3
"""Redact author-owned unpublished text from the git-tracked data files.

Why: the blind test necessarily quoted the author's *unpublished* seminary
papers, and one blog post he had deliberately unpublished was still present in a
WordPress export. That post was excluded from every test set, but the exclusion
*reason* named a torture survivor and identified the withdrawn post by slug, and
the additive generator — reading a corpus reference that quotes the post — pulled
the material into its output. Publishing as-measured would republish what he
withdrew.

What survives: every number, every judge verdict and rationale, every
machine-generated passage, and a sha256 + word count for each genuine paragraph.
The method stays auditable — re-run `blind_test.py` on the same corpus and the
hashes must match this snapshot. What does not survive: the author's own
paragraph text, the withdrawn post's slug, and the third party's name.

Scope note: verification covers **git-tracked** files only. Untracked working
files (e.g. `data/blind-test-raw/gen-*.json`, which are gitignored) are never
published and are deliberately left alone.

Idempotent. From the repo root:
    python3 scripts/redact_for_publication.py --check    # verify proposed state
    python3 scripts/redact_for_publication.py --apply
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Terms identifying withdrawn material or a named third party. Any occurrence in
# a tracked file is a hard failure.
#
# These are NOT hardcoded, for the obvious reason: a denylist written into a
# published file publishes the very names it exists to remove. (The first version
# of this script did exactly that, and the guard missed it only because the
# script was still untracked when the check ran.) The list lives in a gitignored
# local file instead.
DENYLIST = ROOT / ".redaction-denylist.local"


def load_forbidden() -> tuple[str, ...]:
    if not DENYLIST.exists():
        print(
            f"missing {DENYLIST.name}. Create it with one term per line "
            "(names, slugs, or phrases that must never appear in tracked files). "
            "It is gitignored by design.",
            file=sys.stderr,
        )
        raise SystemExit(2)
    terms = tuple(
        ln.strip().lower()
        for ln in DENYLIST.read_text().splitlines()
        if ln.strip() and not ln.startswith("#")
    )
    if not terms:
        print(f"{DENYLIST.name} is empty; refusing to run.", file=sys.stderr)
        raise SystemExit(2)
    return terms


FORBIDDEN = load_forbidden()

NOTE = (
    "REDACTED FOR PUBLICATION: the author's genuine paragraph text is withheld "
    "because the held-out set includes unpublished seminary papers, and one "
    "source post was withdrawn from publication by the author. sha256 and word "
    "count are retained so a re-run can be verified against this snapshot. "
    "Machine-generated passages, judge rationales, and all statistics are intact. "
    "See scripts/redact_for_publication.py and docs/BLIND-TEST.md."
)


def h(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def opaque(key: str) -> str:
    return "EXCLUDED-" + h(key)[:12]


def dirty(s: str) -> bool:
    low = s.lower()
    return any(t in low for t in FORBIDDEN)


def tracked_files() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True
    )
    return [ROOT / p for p in out.stdout.split("\0") if p]


def scrub_reason(s: str) -> str:
    if dirty(s):
        return (
            "sensitivity: excluded at the author's request. The source post was "
            "withdrawn from publication; it is identified here only by opaque id, "
            "and its text appears in no set."
        )
    return s


def redact_selection(d: dict, stats: dict) -> dict:
    def walk(o):
        if isinstance(o, dict):
            out = {}
            for k, v in o.items():
                if k == "text" and isinstance(v, str) and len(v) > 120:
                    out["text"] = "[redacted]"
                    out["text_sha256"] = h(v)
                    out["text_words"] = len(v.split())
                    stats["texts"] += 1
                elif k == "file" and isinstance(v, str) and v != "[redacted path]":
                    # Guard against re-running: hashing "[redacted path]" would
                    # destroy the real hash and break auditability.
                    out["file_sha256"] = h(v)[:16]
                    out["file"] = "[redacted path]"
                    stats["paths"] += 1
                else:
                    out[k] = walk(v)
            return out
        if isinstance(o, list):
            return [walk(v) for v in o]
        return o

    d = walk(d)
    me = d.get("meta", {}).get("manual_exclusions")
    if isinstance(me, dict):
        new = {}
        for k, v in me.items():
            nk, nv = (opaque(k) if dirty(k) else k), (scrub_reason(v) if isinstance(v, str) else v)
            stats["slugs"] += nk != k
            stats["reasons"] += nv != v
            new[nk] = nv
        d["meta"]["manual_exclusions"] = new

    # The screening tally uses full reason strings as dict KEYS, so a scrubbed
    # value elsewhere does not clean this. Collapse dirty keys into one bucket
    # rather than dropping the count, which would break the arithmetic.
    tally = d.get("excluded_count_by_reason")
    if isinstance(tally, dict):
        new_t: dict[str, int] = {}
        for k, v in tally.items():
            nk = scrub_reason(k) if dirty(k) else k
            if nk != k:
                stats["reasons"] += 1
            new_t[nk] = new_t.get(nk, 0) + (v if isinstance(v, int) else 0)
        d["excluded_count_by_reason"] = new_t

    d.setdefault("meta", {})["redaction"] = NOTE
    return d


def redact_exclusions(d: dict, stats: dict) -> dict:
    new = {}
    for k, v in d.items():
        nk, nv = (opaque(k) if dirty(k) else k), (scrub_reason(v) if isinstance(v, str) else v)
        stats["slugs"] += nk != k
        stats["reasons"] += nv != v
        new[nk] = nv
    return new


def redact_results(d: dict, stats: dict) -> dict:
    """Strip the author's own passages; keep machine output and all stats.

    `items[].original` is his genuine paragraph. `items[].candidate` is machine
    output — the evidence for register inflation — and is kept deliberately.
    `source_id` embeds a paper title, so it is hashed.
    """
    for it in d.get("items", []) or []:
        if not isinstance(it, dict):
            continue
        v = it.get("original")
        if isinstance(v, str) and len(v) > 120:
            it["original"] = "[redacted]"
            it["original_sha256"] = h(v)
            it["original_words"] = len(v.split())
            stats["texts"] += 1
        sid = it.get("source_id")
        if isinstance(sid, str) and ("__" in sid or "Union-Theological" in sid):
            it["source_id_sha256"] = h(sid)[:16]
            it["source_id"] = "[redacted]"
            stats["paths"] += 1
    d.setdefault("meta", {})["redaction"] = NOTE
    return d


def redact_done(d: dict, stats: dict) -> dict:
    for k in list(d.keys()):
        if k in ("pair_source", "source", "source_file") and isinstance(d[k], str):
            if "__" in d[k] or "Union-Theological" in d[k]:
                d[k + "_sha256"] = h(d[k])[:16]
                d[k] = "[redacted path]"
                stats["paths"] += 1
    return d


def process(apply: bool) -> int:
    stats = {"texts": 0, "paths": 0, "reasons": 0, "slugs": 0}
    proposed: dict[Path, str] = {}

    handlers = {
        ROOT / "data" / "blind-test-selection.json": redact_selection,
        ROOT / "data" / "blind-test-manual-exclusions.json": redact_exclusions,
        ROOT / "data" / "blind-test-2026-07-29.json": redact_results,
    }

    tracked = tracked_files()

    for p, fn in handlers.items():
        if p in tracked and p.exists():
            proposed[p] = json.dumps(fn(json.loads(p.read_text()), stats), indent=2) + "\n"

    for p in tracked:
        if p.suffix == ".done" and p.exists():
            try:
                d = json.loads(p.read_text())
            except Exception:
                continue
            before = json.dumps(d, sort_keys=True)
            d = redact_done(d, stats)
            if json.dumps(d, sort_keys=True) != before:
                proposed[p] = json.dumps(d, indent=2) + "\n"

    # Verify the PROPOSED state of tracked files, not what is currently on disk.
    problems = []
    for p in tracked:
        if not p.exists():
            continue
        body = proposed.get(p)
        if body is None:
            try:
                body = p.read_text(errors="ignore")
            except Exception:
                continue
        for t in FORBIDDEN:
            if t in body.lower():
                problems.append(f"{p.relative_to(ROOT)} contains {t!r}")

    print(f"tracked files inspected: {len(tracked)}")
    print(f"files to rewrite:        {len(proposed)}")
    print(f"  genuine texts redacted: {stats['texts']}")
    print(f"  source paths hashed:    {stats['paths']}")
    print(f"  reasons scrubbed:       {stats['reasons']}")
    print(f"  slugs made opaque:      {stats['slugs']}")

    if problems:
        print("\nFAIL — forbidden terms would remain in tracked files:", file=sys.stderr)
        for x in problems:
            print(f"  {x}", file=sys.stderr)
        return 1

    if apply:
        for p, body in proposed.items():
            p.write_text(body)
        print(f"\nwrote {len(proposed)} file(s).")
    else:
        print("\nOK — proposed state is clean. Re-run with --apply to write.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    sys.exit(process(apply=a.apply))
