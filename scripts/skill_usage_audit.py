#!/usr/bin/env python3
"""Audit local Claude transcripts for leftist-political-theology skill usage.

Answers two questions the blind-test writeup depends on:

1. When was the skill actually invoked, and in which projects?  (Danny's
   impression credited it for output produced before its first use.)
2. When invoked, did it actually read its own reference files?  SKILL.md says
   substantive questions need two of them; if the corpus file is never read,
   the skill silently degrades to its SKILL.md body with no signal to the
   user.

Scans:
  ~/.claude/projects/*/*.jsonl                       (Claude Code sessions)
  ~/Library/Application Support/Claude/local-agent-mode-sessions/**  (desktop)

Counts tool_use events only: Skill invocations naming the skill, and Read
calls on its reference files.  Sessions belonging to the blind-test harness
itself (blind-test-raw workdir) are excluded so the experiment does not
contaminate its own instrument.
"""

import datetime
import glob
import json
import os
from pathlib import Path

SKILL = "leftist-political-theology"
EXCLUDE_MARKERS = ("blind-test-raw",)


def scan_file(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    if SKILL not in text:
        return None
    counts = {"skill": 0, "corpus": 0, "field_guide": 0, "source_map": 0}
    for line in text.splitlines():
        if SKILL not in line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = (obj.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for blk in content:
            if not (isinstance(blk, dict) and blk.get("type") == "tool_use"):
                continue
            inp = json.dumps(blk.get("input", {}))
            if blk.get("name") == "Skill" and SKILL in inp:
                counts["skill"] += 1
            if blk.get("name") == "Read" and SKILL in inp:
                if "aguilar-corpus" in inp:
                    counts["corpus"] += 1
                if "field-guide" in inp:
                    counts["field_guide"] += 1
                if "source-map" in inp:
                    counts["source_map"] += 1
    return counts if any(counts.values()) else None


def main():
    home = Path.home()
    roots = [
        str(home / ".claude/projects/*/*.jsonl"),
        str(home / "Library/Application Support/Claude/"
                   "local-agent-mode-sessions/**/*.jsonl"),
    ]
    rows = []
    for pattern in roots:
        for f in glob.glob(pattern, recursive=True):
            if any(m in f for m in EXCLUDE_MARKERS):
                continue
            counts = scan_file(f)
            if counts:
                rows.append((os.path.getmtime(f), f, counts))
    rows.sort()

    n_inv = sum(c["skill"] for _, _, c in rows)
    inv_sessions = [(t, f, c) for t, f, c in rows if c["skill"]]
    with_corpus = sum(1 for _, _, c in inv_sessions if c["corpus"])
    with_fg = sum(1 for _, _, c in inv_sessions if c["field_guide"])

    print(f"{'date':<12}{'skill':>6}{'corpus':>7}{'f-guide':>8}  session")
    for t, f, c in rows:
        d = datetime.date.fromtimestamp(t)
        short = f.replace(str(home), "~")
        print(f"{d!s:<12}{c['skill']:>6}{c['corpus']:>7}"
              f"{c['field_guide']:>8}  {short[:90]}")
    print()
    print(f"total Skill invocations: {n_inv} across {len(inv_sessions)} sessions")
    if inv_sessions:
        first = datetime.date.fromtimestamp(inv_sessions[0][0])
        print(f"earliest invocation session: {first}")
        print(f"invocation sessions that read aguilar-corpus.md: "
              f"{with_corpus}/{len(inv_sessions)} "
              f"({with_corpus/len(inv_sessions):.0%})")
        print(f"invocation sessions that read field-guide.md:    "
              f"{with_fg}/{len(inv_sessions)} "
              f"({with_fg/len(inv_sessions):.0%})")


if __name__ == "__main__":
    main()
