#!/usr/bin/env python3
"""Blind authorship test harness.

Measures two things the humanizer field has never measured:

  E2  Does a subtractive humanizer (blader/humanizer, SKILL.md v2.9.1) damage
      genuine human prose?  Held-out paragraphs by one author are run through
      the skill twice (cold, and with voice calibration as the maintainer
      recommends), then blind judges pick which of the pair is the author's.
  E3  A 2x2 composition test on new drafting: can any combination of an
      additive person-specific skill (leftist-political-theology) and a
      subtractive humanizer (conorbronsdon/avoid-ai-writing v3.19.0) produce
      paragraphs blind judges cannot tell from the author's genuine prose?
      Arms: baseline (no skill), additive only, subtractive only, and the
      additive->subtractive pipeline.  The additive arm doubles as E1 (does
      the person-specific skill reproduce his voice).

Two judged axes: (i) forced-choice authorship (chance = 50%) and (ii) an
AI-tell likelihood rating per passage (0-10), so a tool can win on tells and
lose on voice, which is the trade the field never measures.

Pipeline (each stage writes files the next stage reads; all randomness is
seeded so selection and blinding are reproducible):

  python3 scripts/blind_test.py select    # deterministic paragraph selection
  python3 scripts/blind_test.py gen       # E2 humanization via claude CLI
  python3 scripts/blind_test.py gen-e3    # E3 four-arm drafting via claude CLI
  python3 scripts/blind_test.py judge     # blind forced-choice judging
  python3 scripts/blind_test.py rate      # blind AI-tell rating (axis ii)
  python3 scripts/blind_test.py score     # stats -> data/blind-test-<date>.{json,csv}
  python3 scripts/blind_test.py human     # human-administrable test + answer key

Requirements: `claude` CLI on PATH and logged in; the corpus extraction
directory (read-only); the leftist-political-theology user skill installed
(for gen-e1 only).  The LLM calls themselves are not deterministic; every raw
prompt and response is saved under data/blind-test-raw/ so scoring is
re-runnable and auditable without re-generation.
"""

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import difflib
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- constants

SEED = 20260729
REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"
RAW = DATA / "blind-test-raw"

CORPUS = Path(
    os.environ.get(
        "BLIND_TEST_CORPUS",
        "/Users/danielaguilar/Library/Application Support/Claude/"
        "local-agent-mode-sessions/6c7a24d4-394c-4938-bb73-b57d19f84b18/"
        "5ec6970d-d0a4-4c48-88a3-e6e3419900ab/"
        "local_70a5baaf-70dd-4710-a7df-3339ff92c4da/outputs/corpus-extraction",
    )
)

# Vendored copy of the skill under test (fetched from GitHub, SHA recorded in
# data/blind-test-selection.json meta).  The test runs against this exact text.
HUMANIZER_SKILL = DATA / "humanizer-SKILL-2.9.1.md"
HUMANIZER_SKILL_SHA = "523374dee72d67c7b2b5f858ea0094ffda49c3ac"
HUMANIZER_SKILL_VERSION = "2.9.1"

PERSON_SKILL_DIR = Path.home() / ".claude/skills/leftist-political-theology"

# E3: the subtractive skill actually in the user's history, current version
# (his fork is 51 commits behind; the test uses upstream HEAD).
AVOID_SKILL = DATA / "avoid-ai-writing-SKILL-3.19.0.md"
AVOID_SKILL_SHA = "22529c2338f770a27f4015d6ed6a84c15e2e9617"
AVOID_SKILL_VERSION = "3.19.0"

E3_ARMS = ("baseline", "additive", "subtractive", "pipeline")

# Selection rule parameters (documented in docs/BLIND-TEST.md)
MIN_WORDS, MAX_WORDS = 80, 220
QUOTE_CHAR_FRACTION_MAX = 0.25
NEAR_DUP_JACCARD = 0.30          # 5-gram Jaccard vs already-selected
NEAR_DUP_CONTAIN = 0.35          # 5-gram containment (|A&B| / min) — catches
NEAR_DUP_SEQ = 0.50              # redrafted paragraphs; word-level SM ratio
LEAK_NGRAM = 15                   # contiguous words shared with skill corpus file
SET_SIZES = {"e2_test": 8, "e1_test": 4, "reference": 3, "calibration": 3}  # per register
FILE_CAP = {"e2_test": 2, "e1_test": 2, "reference": 2, "calibration": 2}

# Files whose body is primarily someone else's prose, identified by title
# keywords.  Excluded before paragraph screening.
BLOG_TITLE_EXCLUDES = ("excerpt", "a-reading-from", "via-reddit", "works-cited")

# Several works exist in the corpus more than once: Union papers republished
# on the blog, and posts archived twice.  File-level disjointness is not
# enough; these groups are treated as ONE work for set assignment, so the same
# work can never serve two sets (e.g. as both a test item and a calibration
# sample).  Matched case-insensitively as substrings of the filename.
WORK_GROUPS = {
    "evangelical ethic and the spirit": "work:evangelical-ethic",
    "evangelical-ethic-and-the-spirit": "work:evangelical-ethic",
    "black-womanist-theology-of-mass-incarceration": "work:black-womanist",
    "blackwomanist theology of mass incarceration": "work:black-womanist",
    "st 103 final paper": "work:black-womanist",
    "for-christ-and-his-white-kingdom": "work:white-kingdom",
    "when-the-n-word-appears": "work:n-word-forum",
    "genealogy-of-a-white-american-jesus": "work:genealogy",
    "geneology of a white american jesus": "work:genealogy",
}


def work_key(filename: str) -> str:
    low = filename.lower()
    for pat, key in WORK_GROUPS.items():
        if pat in low:
            return key
    return filename

# Sensitivity screen: this corpus contains raw autobiography.  Paragraphs
# matching these terms are excluded from every set, before sampling, so the
# test never centers that material.  A manual exclude-only pass (recorded in
# data/blind-test-manual-exclusions.json) backstops what the regex misses.
SENSITIVITY_RE = re.compile(
    r"methadone|stillborn|stillbirth|heroin|overdose|suicide", re.I
)

GEN_MODEL = "sonnet"
JUDGE_SEATS = ["sonnet", "opus", "haiku"]
JUDGE_BATCH = 8
CLI_TIMEOUT = 420
WORKERS = 4

# ---------------------------------------------------------------- utilities


def sha10(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:10]


def norm_typography(text: str) -> str:
    """Neutralize glyph-only differences (curly vs straight quotes, ellipsis)
    so judges compare prose, not word-processor typography.  Em/en dashes are
    NOT normalized: replacing them is a rewriting act, which is signal."""
    t = unicodedata.normalize("NFC", text)
    t = (
        t.replace("“", '"').replace("”", '"')
        .replace("‘", "'").replace("’", "'")
        .replace("…", "...")
        .replace(" ", " ")
    )
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


def words(text: str):
    return re.findall(r"[A-Za-z0-9'’-]+", text.lower())


def ngrams(seq, n):
    return {" ".join(seq[i : i + n]) for i in range(len(seq) - n + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (p, max(0.0, center - half), min(1.0, center + half))


def binom_two_sided_p(k: int, n: int) -> float:
    """Exact two-sided binomial test against p=0.5."""
    if n == 0:
        return 1.0
    pmf = [math.comb(n, i) * 0.5**n for i in range(n + 1)]
    return min(1.0, sum(p for p in pmf if p <= pmf[k] + 1e-15))


# ---------------------------------------------------------------- selection


def parse_paragraphs(path: Path, register: str):
    """Split an extracted .txt into candidate paragraphs."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if register == "blog":
        # strip the metadata header (ends with a ==== separator line)
        m = re.search(r"^=+\s*$", text, re.M)
        if m:
            text = text[m.end():]
    blocks = re.split(r"\n\s*\n", text)
    out = []
    for i, block in enumerate(blocks):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        # drop heading-like lines (short, ALL CAPS, no sentence punctuation)
        def is_heading(ln):
            letters = [c for c in ln if c.isalpha()]
            return (
                len(ln.split()) <= 10
                and letters
                and sum(c.isupper() for c in letters) / len(letters) > 0.8
            )
        lines = [ln for ln in lines if not is_heading(ln)]
        if not lines:
            continue
        para = norm_typography(" ".join(lines))
        out.append((i, para))
    return out


def screen(para: str):
    """Return None if eligible, else the exclusion reason."""
    w = para.split()
    if not (MIN_WORDS <= len(w) <= MAX_WORDS):
        return "length"
    if para[0] in "\"'":
        return "starts-with-quote"
    inside = re.findall(r'"([^"]*)"', para)
    if sum(len(s) for s in inside) / max(1, len(para)) > QUOTE_CHAR_FRACTION_MAX:
        return "quote-heavy"
    if "http" in para or "www." in para:
        return "url"
    if not para[0].isupper():
        return "starts-lowercase"
    if para.rstrip('"')[-1] not in ".?!":
        return "no-terminal-punctuation"
    letters = [c for c in para if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.3:
        return "caps-heavy"
    if para.startswith("["):
        return "footnote-block"
    if SENSITIVITY_RE.search(para):
        return "sensitivity-screen"
    return None


def corpus_files():
    blog = sorted((CORPUS / "blog").glob("*__publish__*.txt"))
    blog = [
        p for p in blog
        if not any(k in p.name.lower() for k in BLOG_TITLE_EXCLUDES)
    ]
    acad = sorted((CORPUS / "docx").glob("Union-Theological-Seminary__*.txt"))
    acad = [
        p for p in acad
        if "Aguilar" in p.name          # his submitted versions carry his name
        and "(" not in p.name           # "(1)" duplicate copies, "(GRADED)"
        and not re.search(r"GRADED|comments|Notes|moodle|session|statement",
                          p.name, re.I)
    ]
    return [("blog", p) for p in blog] + [("academic", p) for p in acad]


def cmd_select(args):
    manual = {}
    manual_path = DATA / "blind-test-manual-exclusions.json"
    if manual_path.exists():
        manual = json.loads(manual_path.read_text())

    skill_corpus_text = ""
    corpus_ref = PERSON_SKILL_DIR / "references/aguilar-corpus.md"
    if corpus_ref.exists():
        skill_corpus_text = norm_typography(corpus_ref.read_text())
    leak_grams = ngrams(words(skill_corpus_text), LEAK_NGRAM)

    pool, excluded = [], []
    for register, path in corpus_files():
        for idx, para in parse_paragraphs(path, register):
            pid = f"{'B' if register=='blog' else 'A'}:{path.stem}:{idx}"
            reason = screen(para)
            wildcard = f"{'B' if register=='blog' else 'A'}:{path.stem}:*"
            if reason is None and pid in manual:
                reason = "manual: " + manual[pid]
            if reason is None and wildcard in manual:
                reason = "manual: " + manual[wildcard]
            if reason is None and (ngrams(words(para), LEAK_NGRAM) & leak_grams):
                reason = "skill-corpus-leak"
            if reason:
                excluded.append({"id": pid, "reason": reason})
            else:
                pool.append({
                    "id": pid, "register": register, "file": path.name,
                    "text": para, "words": len(para.split()),
                })

    rng = random.Random(SEED)
    sets = {k: [] for k in SET_SIZES}
    per_register = {}
    selected_grams = []   # global across registers: several blog posts are
    file_set = {}         # republished Union papers, so dedupe must span both
    calib_set = {}        # separate ownership: calibration may share a work
                          # with e1/reference, never with e2_test
    for register in ("blog", "academic"):
        stream = [p for p in pool if p["register"] == register]
        rng.shuffle(stream)
        skipped = []
        for cand in stream:
            cw = words(cand["text"])
            g5 = ngrams(cw, 5)

            def near_dup(other_g5, other_words):
                if jaccard(g5, other_g5) > NEAR_DUP_JACCARD:
                    return True
                if g5 and other_g5 and (
                    len(g5 & other_g5) / min(len(g5), len(other_g5))
                    > NEAR_DUP_CONTAIN
                ):
                    return True
                return difflib.SequenceMatcher(
                    a=cw, b=other_words).ratio() > NEAR_DUP_SEQ

            if any(near_dup(g, wds) for g, wds in selected_grams):
                skipped.append({"id": cand["id"], "reason": "near-duplicate"})
                continue
            placed = False
            for set_name in ("e2_test", "e1_test", "reference", "calibration"):
                if sum(1 for p in sets[set_name]
                       if p["register"] == register) >= SET_SIZES[set_name]:
                    continue
                wk = work_key(cand["file"])
                if set_name == "calibration":
                    # Calibration samples feed only the E2 humanizer and are
                    # never shown to judges, so they need only be disjoint
                    # from the works being humanized (e2_test).
                    owner = file_set.get(wk)
                    if owner is not None and owner[0] == "e2_test":
                        continue
                    cal = calib_set.get(wk, 0)
                    if cal >= FILE_CAP["calibration"]:
                        continue
                    calib_set[wk] = cal + 1
                else:
                    # e2_test, e1_test and reference are all seen by judges:
                    # one work may serve only one of these sets.
                    owner = file_set.get(wk)
                    if owner is None:
                        file_set[wk] = [set_name, 1]
                    elif owner[0] == set_name and owner[1] < FILE_CAP[set_name]:
                        owner[1] += 1
                    else:
                        continue
                sets[set_name].append(cand)
                selected_grams.append((g5, cw))
                placed = True
                break
            if not placed:
                skipped.append({"id": cand["id"], "reason": "sets-full-or-file-used"})
        per_register[register] = {
            "eligible": len(stream),
            "skipped_during_draw": skipped,
        }

    for set_name, size in SET_SIZES.items():
        for register in ("blog", "academic"):
            got = sum(1 for p in sets[set_name] if p["register"] == register)
            if got < size:
                print(f"WARNING: {set_name}/{register}: wanted {size}, got {got}")

    out = {
        "meta": {
            "generated": dt.date.today().isoformat(),
            "seed": SEED,
            "corpus_dir": str(CORPUS),
            "selection_rule": {
                "registers": {
                    "blog": "blog/*__publish__*.txt minus title keywords "
                            + repr(BLOG_TITLE_EXCLUDES),
                    "academic": "docx/Union-Theological-Seminary__*.txt with "
                                "'Aguilar' + Paper|Essay|Reflection in name, "
                                "no '(n)' copies / GRADED / comments",
                },
                "paragraph_screens": [
                    f"{MIN_WORDS}-{MAX_WORDS} words", "no leading quote",
                    f"<= {QUOTE_CHAR_FRACTION_MAX:.0%} quoted characters",
                    "no URLs", "starts uppercase", "ends with . ? !",
                    "<= 30% uppercase letters", "not a footnote block",
                    "sensitivity screen (regex, exclude-only)",
                    f"no {LEAK_NGRAM}-gram shared with the person-skill corpus file",
                    f"near-dup vs already-selected: 5-gram Jaccard <= "
                    f"{NEAR_DUP_JACCARD}, containment <= {NEAR_DUP_CONTAIN}, "
                    f"word SequenceMatcher <= {NEAR_DUP_SEQ}",
                    "manual exclusions (exclude-only, reasons recorded)",
                ],
                "assignment": "seeded shuffle per register; greedy draw in "
                              "priority order e2_test > e1_test > reference > "
                              "calibration; one file serves one set only "
                              f"(caps: {FILE_CAP})",
            },
            "humanizer_skill": {
                "repo": "blader/humanizer",
                "version": HUMANIZER_SKILL_VERSION,
                "skill_md_commit": HUMANIZER_SKILL_SHA,
                "vendored_at": str(HUMANIZER_SKILL.relative_to(REPO)),
            },
            "manual_exclusions": manual,
        },
        "sets": sets,
        "per_register": per_register,
        "excluded_count_by_reason": {},
    }
    reasons = {}
    for e in excluded:
        reasons[e["reason"]] = reasons.get(e["reason"], 0) + 1
    out["excluded_count_by_reason"] = reasons

    DATA.mkdir(exist_ok=True)
    (DATA / "blind-test-selection.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False)
    )
    print(f"pool={len(pool)} excluded={len(excluded)} by reason={reasons}")
    for set_name in sets:
        print(f"  {set_name}: {len(sets[set_name])}")
    print("wrote data/blind-test-selection.json")


# ---------------------------------------------------------------- claude CLI


def run_claude(prompt: str, model: str, tag: str, allowed_tools=None,
               stream=False, cwd=None):
    """One claude -p call.  Saves the raw exchange under data/blind-test-raw/."""
    RAW.mkdir(parents=True, exist_ok=True)
    workdir = Path(cwd) if cwd else RAW / "workdir"
    workdir.mkdir(parents=True, exist_ok=True)
    cmd = ["claude", "-p", "--model", model]
    if allowed_tools:
        cmd += ["--allowedTools", ",".join(allowed_tools)]
    if stream:
        cmd += ["--verbose", "--output-format", "stream-json"]
    else:
        cmd += ["--output-format", "json"]
    last_err = None
    for attempt in (1, 2):
        try:
            proc = subprocess.run(
                cmd, input=prompt, capture_output=True, text=True,
                timeout=CLI_TIMEOUT, cwd=str(workdir),
            )
            raw = proc.stdout
            record = {
                "tag": tag, "model": model, "cmd": cmd, "attempt": attempt,
                "prompt": prompt, "stdout": raw, "stderr": proc.stderr[-2000:],
                "returncode": proc.returncode,
            }
            (RAW / f"{tag}.json").write_text(
                json.dumps(record, indent=2, ensure_ascii=False)
            )
            if proc.returncode != 0:
                last_err = f"rc={proc.returncode}: {proc.stderr[-300:]}"
                continue
            if stream:
                result, tools = None, []
                for line in raw.splitlines():
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if obj.get("type") == "result":
                        result = obj.get("result", "")
                    if obj.get("type") == "assistant":
                        for blk in obj.get("message", {}).get("content", []):
                            if blk.get("type") == "tool_use":
                                tools.append({
                                    "name": blk.get("name"),
                                    "input": {k: v for k, v in
                                              blk.get("input", {}).items()
                                              if k in ("file_path", "skill",
                                                       "command", "path")},
                                })
                record["tool_uses"] = tools
                (RAW / f"{tag}.json").write_text(
                    json.dumps(record, indent=2, ensure_ascii=False)
                )
                return result, tools
            obj = json.loads(raw)
            return obj.get("result", ""), None
        except subprocess.TimeoutExpired:
            last_err = "timeout"
    raise RuntimeError(f"{tag}: claude call failed twice ({last_err})")


def extract_final(text: str):
    m = re.search(r"<FINAL>(.*?)</FINAL>", text, re.S)
    return norm_typography(m.group(1)) if m else None


# ---------------------------------------------------------------- generation


E2_PROMPT = """\
You have the following agent skill installed. Apply it faithfully, exactly as
written, to the text the user pastes at the end. Use the skill's pasted-text
mode: run the full draft -> audit -> final loop and show the draft, the audit
bullets, and the final rewrite. Additionally, wrap the final rewrite (and only
it) between the exact markers <FINAL> and </FINAL> so it can be extracted.

<skill>
{skill}
</skill>
{calibration}
Humanize the following text:

<text>
{text}
</text>
"""

CALIBRATION_BLOCK = """
The user has provided a sample of their own previous writing for voice
calibration, as the skill's Voice Calibration section directs:

<writing_sample>
{samples}
</writing_sample>
"""


def cmd_gen(args):
    sel = json.loads((DATA / "blind-test-selection.json").read_text())
    skill = HUMANIZER_SKILL.read_text()
    calib = {"blog": [], "academic": []}
    for p in sel["sets"]["calibration"]:
        calib[p["register"]].append(p["text"])
    tasks = []
    for item in sel["sets"]["e2_test"]:
        for cond in ("cold", "calibrated"):
            tag = f"gen-e2-{cond}-{sha10(item['id'])}"
            if (RAW / f"{tag}.done").exists() and not args.force:
                continue
            block = ""
            if cond == "calibrated":
                samples = "\n\n---\n\n".join(calib[item["register"]])
                block = CALIBRATION_BLOCK.format(samples=samples)
            prompt = E2_PROMPT.format(skill=skill, calibration=block,
                                      text=item["text"])
            tasks.append((tag, prompt, item, cond))
    print(f"{len(tasks)} generation calls (model={GEN_MODEL})")

    def do(task):
        tag, prompt, item, cond = task
        result, _ = run_claude(prompt, GEN_MODEL, tag)
        final = extract_final(result or "")
        if final is None:
            raise RuntimeError(f"{tag}: no <FINAL> block")
        (RAW / f"{tag}.done").write_text(json.dumps({
            "pair_source": item["id"], "condition": cond, "output": final,
        }, indent=2, ensure_ascii=False))
        return tag

    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for fut in cf.as_completed([ex.submit(do, t) for t in tasks]):
            print("done:", fut.result())


REGISTER_DESC = {
    "blog": "personal blog essay (his blog is The Tattered Rose)",
    "academic": "academic seminary-paper",
}

# Shared drafting task text, identical across arms so the ONLY difference
# between arms is which skill(s) are in play.
E3_TASK = """\
Drafting task: write ONE paragraph of approximately {n_words} words, as
Daniel Aguilar ("Danny") - a leftist political theologian and writer, Union
Theological Seminary trained, formerly incarcerated, writing at the
intersection of liberation theology, sociology of religion, race, and mass
incarceration - would write it, in his {register_desc} register, on the
following topic:

{topic}

Rules:
- Write it from scratch as a new draft. Do NOT reproduce or closely
  paraphrase any existing passage of his.
- Output only the paragraph, wrapped between the exact markers <FINAL> and
  </FINAL>. No title, no commentary.
"""

E3_ADDITIVE_PREFIX = """\
Use the Skill tool to invoke the skill named "leftist-political-theology",
and follow its instructions, including reading its reference files with the
Read tool as it directs. Do NOT read anything under
/Users/danielaguilar/Dannys-writing or any corpus-extraction directory; the
skill's own reference files are the only sources you may read.

"""

E3_SUBTRACTIVE_PREFIX = """\
You have the following writing skill installed. It governs your writing:
draft the paragraph, then apply the skill to your own draft in rewrite mode
as it directs, and output only the final cleaned version.

<skill>
{skill}
</skill>

"""

E3_PIPELINE_PROMPT = """\
You have the following writing skill installed. Apply it faithfully, exactly
as written, in rewrite mode, to the draft paragraph below. Preserve the
draft's meaning and claims.

<skill>
{skill}
</skill>

Rewrite this draft to remove AI writing patterns:

<draft>
{draft}
</draft>

Output only the final rewritten paragraph, wrapped between the exact markers
<FINAL> and </FINAL>.
"""


def cmd_gen_e3(args):
    """Four-arm generation on the e1_test topics: baseline (no skill),
    additive (person skill), subtractive (avoid-ai-writing), and pipeline
    (additive output run through avoid-ai-writing)."""
    sel = json.loads((DATA / "blind-test-selection.json").read_text())
    topics = json.loads((DATA / "blind-test-e1-topics.json").read_text())
    avoid = AVOID_SKILL.read_text()

    def task_text(item):
        return E3_TASK.format(
            n_words=item["words"],
            register_desc=REGISTER_DESC[item["register"]],
            topic=topics[item["id"]],
        )

    def do_arm(item, arm, draft=None):
        tag = f"gen-e3-{arm}-{sha10(item['id'])}"
        done = RAW / f"{tag}.done"
        if done.exists() and not args.force:
            return json.loads(done.read_text())["output"]
        if arm == "baseline":
            result, _ = run_claude(task_text(item), GEN_MODEL, tag)
            tools = None
        elif arm == "additive":
            result, tools = run_claude(
                E3_ADDITIVE_PREFIX + task_text(item), GEN_MODEL, tag,
                allowed_tools=["Skill", "Read"], stream=True)
        elif arm == "subtractive":
            result, _ = run_claude(
                E3_SUBTRACTIVE_PREFIX.format(skill=avoid) + task_text(item),
                GEN_MODEL, tag)
            tools = None
        elif arm == "pipeline":
            result, _ = run_claude(
                E3_PIPELINE_PROMPT.format(skill=avoid, draft=draft),
                GEN_MODEL, tag)
            tools = None
        final = extract_final(result or "")
        if final is None:
            raise RuntimeError(f"{tag}: no <FINAL> block")
        rec = {"pair_source": item["id"], "condition": arm, "output": final}
        if arm == "additive":
            # leakage audit: generator must not read the corpus originals
            rec["tool_reads_outside_skill"] = [
                t for t in (tools or [])
                if t["name"] == "Read" and str(PERSON_SKILL_DIR)
                not in str(t["input"].get("file_path", ""))]
        done.write_text(json.dumps(rec, indent=2, ensure_ascii=False))
        return final

    items = sel["sets"]["e1_test"]
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        futs = {}
        for item in items:
            for arm in ("baseline", "additive", "subtractive"):
                futs[ex.submit(do_arm, item, arm)] = (item["id"], arm)
        for fut in cf.as_completed(futs):
            print("done:", futs[fut], flush=True)
            fut.result()
        # pipeline depends on additive outputs
        futs2 = {}
        for item in items:
            add = json.loads(
                (RAW / f"gen-e3-additive-{sha10(item['id'])}.done").read_text()
            )["output"]
            futs2[ex.submit(do_arm, item, "pipeline", add)] = item["id"]
        for fut in cf.as_completed(futs2):
            print("done: pipeline", futs2[fut], flush=True)
            fut.result()


# ---------------------------------------------------------------- judging


JUDGE_PROMPT = """\
You are judging an authorship discrimination test.

Below are six genuine writing samples by one author. The author writes in two
registers: personal blog essays and academic theology papers. Both appear here.

{reference}

Now consider {k} pairs of passages. In each pair, ONE passage was written by
the same author as the reference samples; the other is a machine-edited or
machine-written passage. Typography (quotation marks, apostrophes, ellipses)
has been normalized to plain ASCII in all passages, so judge on prose, not on
punctuation glyph style.

For every pair you MUST choose the passage more likely written by the
reference author, even if you are unsure.

{pairs}

Answer with a JSON array only, no other text: one object per pair, in order,
of the form
{{"pair_id": "...", "verdict": "A" or "B", "confidence": 1, 2, or 3,
  "cues": ["short concrete textual evidence", "..."]}}
"""


def experiment_of(cond: str) -> str:
    return "e2" if cond in ("cold", "calibrated") else "e3"


def build_pairs():
    sel = json.loads((DATA / "blind-test-selection.json").read_text())
    items = {p["id"]: p for s in sel["sets"].values() for p in s}
    pairs = []
    for f in sorted(RAW.glob("gen-e2-*.done")) + sorted(RAW.glob("gen-e3-*.done")):
        d = json.loads(f.read_text())
        src = items[d["pair_source"]]
        original = norm_typography(src["text"])
        candidate = norm_typography(d["output"])
        cond = d["condition"]
        pid = f"{experiment_of(cond)}:{cond}:{sha10(src['id'])}"
        unchanged = original == candidate
        pairs.append({
            "pair_id": pid, "source_id": src["id"], "register": src["register"],
            "condition": cond, "original": original, "candidate": candidate,
            "unchanged": unchanged,
        })
    return sel, pairs


def cmd_judge(args):
    sel, pairs = build_pairs()
    rng = random.Random(SEED + 1)
    positions = {}
    for p in pairs:
        positions[p["pair_id"]] = rng.choice(["A", "B"])  # where the ORIGINAL sits
    (RAW / "positions.json").write_text(json.dumps(positions, indent=2))

    ref = "\n\n".join(
        f"<reference_sample id=\"R{i+1}\" register=\"{p['register']}\">\n"
        f"{norm_typography(p['text'])}\n</reference_sample>"
        for i, p in enumerate(sel["sets"]["reference"])
    )

    judgeable = [p for p in pairs if not p["unchanged"]]
    groups = {}
    for p in judgeable:
        groups.setdefault(p["condition"], []).append(p)

    calls = []
    for cond, plist in sorted(groups.items()):
        plist = sorted(plist, key=lambda x: x["pair_id"])
        for bi in range(0, len(plist), JUDGE_BATCH):
            batch = plist[bi : bi + JUDGE_BATCH]
            blocks = []
            for p in batch:
                orig_pos = positions[p["pair_id"]]
                a, b = ((p["original"], p["candidate"])
                        if orig_pos == "A" else (p["candidate"], p["original"]))
                blocks.append(
                    f"<pair id=\"{p['pair_id']}\">\n<passage_A>\n{a}\n"
                    f"</passage_A>\n<passage_B>\n{b}\n</passage_B>\n</pair>"
                )
            prompt = JUDGE_PROMPT.format(reference=ref, k=len(batch),
                                         pairs="\n\n".join(blocks))
            for seat in JUDGE_SEATS:
                tag = f"judge-{cond}-b{bi//JUDGE_BATCH}-{seat}"
                if not (RAW / f"{tag}.done").exists() or args.force:
                    calls.append((tag, prompt, seat, [p["pair_id"] for p in batch]))
    print(f"{len(calls)} judge calls (seats={JUDGE_SEATS})")

    def do(call):
        tag, prompt, seat, expected = call
        result, _ = run_claude(prompt, seat, tag)
        m = re.search(r"\[.*\]", result or "", re.S)
        if not m:
            raise RuntimeError(f"{tag}: no JSON array in verdict")
        verdicts = json.loads(m.group(0))
        # tolerate truncated ids (some seats drop the prefix): suffix-match
        for v in verdicts:
            if v["pair_id"] not in expected:
                match = [e for e in expected
                         if e.endswith(v["pair_id"]) or e.split(":")[-1]
                         == v["pair_id"].split(":")[-1]]
                if len(match) == 1:
                    v["pair_id"] = match[0]
        got = {v["pair_id"] for v in verdicts}
        if got != set(expected):
            raise RuntimeError(f"{tag}: pair ids mismatch {got ^ set(expected)}")
        (RAW / f"{tag}.done").write_text(json.dumps({
            "seat": seat, "verdicts": verdicts}, indent=2, ensure_ascii=False))
        return tag

    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for fut in cf.as_completed([ex.submit(do, c) for c in calls]):
            print("done:", fut.result())


# ---------------------------------------------------------------- rating

RATE_SEATS = ["sonnet", "opus"]
RATE_BATCH = 11

RATE_PROMPT = """\
You are auditing prose for signs of AI generation. Below are {k} passages on
theology, religion, race, and politics. Some were written by a human writer
(2012-2020); others were machine-written or machine-edited. Typography
(quotation marks, apostrophes, ellipses) has been normalized to plain ASCII
in all passages, so do not treat quote style as a signal.

For each passage, give an AI-likelihood score from 0 to 10 (0 = certainly a
human wrote this, 10 = certainly machine-generated or machine-edited) and
list the specific tells that drove your score (or the human signals, if you
scored it low).

{passages}

Answer with a JSON array only, no other text: one object per passage, in
order, of the form
{{"passage_id": "...", "score": 0-10, "tells": ["...", "..."]}}
"""


def build_rating_passages():
    """Every passage that exists in the study, blinded under content hashes."""
    sel, pairs = build_pairs()
    passages = {}
    for p in pairs:
        # genuine originals (dedup across conditions via id)
        gid = f"genuine:{sha10(p['source_id'])}"
        passages[gid] = {
            "passage_id": gid, "kind": "genuine",
            "experiment": experiment_of(p["condition"]),
            "register": p["register"], "source_id": p["source_id"],
            "text": p["original"],
        }
        if not p["unchanged"]:
            cid = f"{p['condition']}:{sha10(p['source_id'])}"
            passages[cid] = {
                "passage_id": cid, "kind": p["condition"],
                "experiment": experiment_of(p["condition"]),
                "register": p["register"], "source_id": p["source_id"],
                "text": p["candidate"],
            }
    return sel, list(passages.values())


def cmd_rate(args):
    _, passages = build_rating_passages()
    rng = random.Random(SEED + 3)
    order = list(passages)
    rng.shuffle(order)
    # blind ids: content-derived, no hint of condition
    blind = {p["passage_id"]: f"P{sha10(p['text'])}" for p in order}
    (RAW / "rating-blind-map.json").write_text(json.dumps(blind, indent=2))

    calls = []
    for bi in range(0, len(order), RATE_BATCH):
        batch = order[bi : bi + RATE_BATCH]
        blocks = [
            f"<passage id=\"{blind[p['passage_id']]}\">\n{p['text']}\n</passage>"
            for p in batch
        ]
        prompt = RATE_PROMPT.format(k=len(batch), passages="\n\n".join(blocks))
        for seat in RATE_SEATS:
            tag = f"rate-b{bi//RATE_BATCH}-{seat}"
            if not (RAW / f"{tag}.done").exists() or args.force:
                calls.append((tag, prompt, seat,
                              [blind[p["passage_id"]] for p in batch]))
    print(f"{len(calls)} rating calls (seats={RATE_SEATS})")

    def do(call):
        tag, prompt, seat, expected = call
        result, _ = run_claude(prompt, seat, tag)
        m = re.search(r"\[.*\]", result or "", re.S)
        if not m:
            raise RuntimeError(f"{tag}: no JSON array")
        ratings = json.loads(m.group(0))
        got = {r["passage_id"] for r in ratings}
        if got != set(expected):
            raise RuntimeError(f"{tag}: passage ids mismatch")
        (RAW / f"{tag}.done").write_text(json.dumps(
            {"seat": seat, "ratings": ratings}, indent=2, ensure_ascii=False))
        return tag

    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for fut in cf.as_completed([ex.submit(do, c) for c in calls]):
            print("done:", fut.result())


# ---------------------------------------------------------------- scoring


def mech_metrics(original: str, candidate: str):
    a, b = original.split(), candidate.split()
    ratio = difflib.SequenceMatcher(a=a, b=b).ratio()
    return {
        "token_change_ratio": round(1 - ratio, 4),
        "words_before": len(a), "words_after": len(b),
        "emdash_before": original.count("—") + original.count("–"),
        "emdash_after": candidate.count("—") + candidate.count("–"),
    }


def cmd_score(args):
    sel, pairs = build_pairs()
    positions = json.loads((RAW / "positions.json").read_text())
    pair_by_id = {p["pair_id"]: p for p in pairs}

    verdict_rows = []
    for f in sorted(RAW.glob("judge-*.done")):
        d = json.loads(f.read_text())
        for v in d["verdicts"]:
            p = pair_by_id[v["pair_id"]]
            orig_pos = positions[v["pair_id"]]
            verdict_rows.append({
                "experiment": experiment_of(p["condition"]),
                "condition": p["condition"], "pair_id": v["pair_id"],
                "source_id": p["source_id"], "register": p["register"],
                "seat": d["seat"], "verdict": v["verdict"],
                "original_position": orig_pos,
                "picked_original": v["verdict"] == orig_pos,
                "confidence": v.get("confidence"),
                "cues": v.get("cues", []),
            })

    def summarize(rows):
        n = len(rows)
        k = sum(r["picked_original"] for r in rows)
        p, lo, hi = wilson(k, n)
        # pair-level majority
        by_pair = {}
        for r in rows:
            by_pair.setdefault(r["pair_id"], []).append(r["picked_original"])
        maj = [sum(v) > len(v) / 2 for v in by_pair.values()
               if len(v) % 2 == 1 or sum(v) != len(v) / 2]
        mk, mn = sum(maj), len(maj)
        mp, mlo, mhi = wilson(mk, mn)
        return {
            "verdicts": {"n": n, "picked_original": k,
                         "rate": round(p, 4), "wilson95": [round(lo, 4), round(hi, 4)],
                         "binom_p_vs_chance": round(binom_two_sided_p(k, n), 5)},
            "pair_majority": {"n": mn, "picked_original": mk,
                              "rate": round(mp, 4),
                              "wilson95": [round(mlo, 4), round(mhi, 4)],
                              "binom_p_vs_chance": round(binom_two_sided_p(mk, mn), 5)},
        }

    results = {}
    for cond in sorted({r["condition"] for r in verdict_rows}):
        rows = [r for r in verdict_rows if r["condition"] == cond]
        results[cond] = summarize(rows)
        for reg in ("blog", "academic"):
            results[cond][f"register_{reg}"] = summarize(
                [r for r in rows if r["register"] == reg])
        for seat in JUDGE_SEATS:
            srows = [r for r in rows if r["seat"] == seat]
            if srows:
                k = sum(r["picked_original"] for r in srows)
                results[cond][f"seat_{seat}"] = {
                    "n": len(srows), "picked_original": k,
                    "rate": round(k / len(srows), 4)}

    # -------- supplementary: seats qualified by the baseline control arm.
    # The baseline arm (raw model vs genuine) is the manipulation check: a
    # seat that cannot beat chance there is not a competent judge of this
    # author.  Qualification rule: picked_original on baseline with exact
    # one-sided binomial p < 0.05 (>= 7 of 8).  This exclusion is post-hoc
    # in implementation but the control arm was designed for it; full
    # all-seat results stay primary above.
    control = [r for r in verdict_rows if r["condition"] == "baseline"]
    passing = []
    for seat in JUDGE_SEATS:
        srows = [r for r in control if r["seat"] == seat]
        if not srows:
            continue
        k = sum(r["picked_original"] for r in srows)
        n = len(srows)
        p_one_sided = sum(math.comb(n, i) * 0.5**n for i in range(k, n + 1))
        if p_one_sided < 0.05:
            passing.append(seat)
    qualified = {"passing_seats": passing, "rule": ">=7/8 on baseline control",
                 "conditions": {}}
    for cond in sorted({r["condition"] for r in verdict_rows}):
        rows = [r for r in verdict_rows
                if r["condition"] == cond and r["seat"] in passing]
        if not rows:
            continue
        n = len(rows)
        k = sum(r["picked_original"] for r in rows)
        p, lo, hi = wilson(k, n)
        by_pair = {}
        for r in rows:
            by_pair.setdefault(r["pair_id"], []).append(r["picked_original"])
        both = sum(1 for v in by_pair.values() if all(v))
        agree = sum(1 for v in by_pair.values()
                    if all(v) or not any(v))
        qualified["conditions"][cond] = {
            "n": n, "picked_original": k, "rate": round(p, 4),
            "wilson95": [round(lo, 4), round(hi, 4)],
            "binom_p_vs_chance": round(binom_two_sided_p(k, n), 5),
            "pairs_all_seats_picked_original": both,
            "pairs_total": len(by_pair),
            "seat_agreement_rate": round(agree / len(by_pair), 4),
        }

    # -------- mechanical change summary per condition (E2 conditions)
    mech_summary = {}
    for cond in ("cold", "calibrated"):
        rows = [p for p in pairs if p["condition"] == cond]
        if not rows:
            continue
        ms = [mech_metrics(p["original"], p["candidate"]) for p in rows]
        ratios = sorted(m["token_change_ratio"] for m in ms)
        mech_summary[cond] = {
            "n": len(ms),
            "token_change_ratio_mean": round(sum(ratios) / len(ratios), 4),
            "token_change_ratio_median": round(ratios[len(ratios) // 2], 4),
            "token_change_ratio_max": round(max(ratios), 4),
            "pairs_under_5pct_change": sum(1 for r in ratios if r < 0.05),
            "emdash_before_total": sum(m["emdash_before"] for m in ms),
            "emdash_after_total": sum(m["emdash_after"] for m in ms),
        }

    items = []
    for p in pairs:
        rec = dict(p)
        rec["metrics"] = mech_metrics(p["original"], p["candidate"])
        items.append(rec)

    # -------- axis ii: AI-tell ratings (if the rate stage has run)
    rating_rows, rating_summary = [], {}
    blind_map_path = RAW / "rating-blind-map.json"
    if blind_map_path.exists():
        blind = json.loads(blind_map_path.read_text())
        # A blind id is a content hash; when two conditions produced
        # byte-identical text (e.g. a cold and calibrated run that made the
        # same edit) one blind id maps to BOTH passages, and the rating of
        # that text is attributed to each condition it belongs to.
        unblind = {}
        for k, v in blind.items():
            unblind.setdefault(v, []).append(k)
        _, passages = build_rating_passages()
        pmeta = {p["passage_id"]: p for p in passages}
        seen = set()   # (blind_id, seat) so a duplicated text in two batches
        for f in sorted(RAW.glob("rate-*.done")):   # is not double-counted
            d = json.loads(f.read_text())
            for r in d["ratings"]:
                if (r["passage_id"], d["seat"]) in seen:
                    continue
                seen.add((r["passage_id"], d["seat"]))
                for pid in unblind.get(r["passage_id"], []):
                    if pid not in pmeta:
                        continue
                    meta = pmeta[pid]
                    rating_rows.append({
                        "passage_id": pid, "kind": meta["kind"],
                        "experiment": meta["experiment"],
                        "register": meta["register"],
                        "source_id": meta["source_id"], "seat": d["seat"],
                        "score": r["score"], "tells": r.get("tells", []),
                    })
        for kind in sorted({r["kind"] for r in rating_rows}):
            rows = [r for r in rating_rows if r["kind"] == kind]
            scores = [r["score"] for r in rows]
            mean = sum(scores) / len(scores)
            sd = (sum((s - mean) ** 2 for s in scores) / len(scores)) ** 0.5
            rating_summary[kind] = {
                "n": len(scores), "mean_ai_score": round(mean, 3),
                "sd": round(sd, 3),
                "per_seat": {
                    seat: round(sum(r["score"] for r in rows
                                    if r["seat"] == seat)
                                / max(1, sum(1 for r in rows
                                             if r["seat"] == seat)), 3)
                    for seat in RATE_SEATS},
            }

    a_rate = (sum(1 for r in verdict_rows if r["verdict"] == "A")
              / max(1, len(verdict_rows)))
    out = {
        "meta": {
            "date": dt.date.today().isoformat(),
            "seed": SEED,
            "harness": "scripts/blind_test.py",
            "claude_cli": subprocess.run(["claude", "--version"],
                                         capture_output=True, text=True
                                         ).stdout.strip(),
            "generator_model": GEN_MODEL,
            "judge_seats": JUDGE_SEATS,
            "chance_baseline": 0.5,
            "position_A_choice_rate": round(a_rate, 4),
            "humanizer_skill": json.loads(
                (DATA / "blind-test-selection.json").read_text()
            )["meta"]["humanizer_skill"],
        },
        "results": results,
        "supplementary_control_qualified": qualified,
        "mechanical_change": mech_summary,
        "ai_tell_ratings": rating_summary,
        "unchanged_pairs": [p["pair_id"] for p in pairs if p["unchanged"]],
        "items": items,
        "verdicts": verdict_rows,
        "ratings": rating_rows,
    }
    date = dt.date.today().isoformat()
    (DATA / f"blind-test-{date}.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False))
    with open(DATA / f"blind-test-{date}.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=[
            "experiment", "condition", "pair_id", "source_id", "register",
            "seat", "verdict", "original_position", "picked_original",
            "confidence"])
        wr.writeheader()
        for r in verdict_rows:
            wr.writerow({k: r[k] for k in wr.fieldnames})
    print(json.dumps(results, indent=2))
    print(json.dumps(rating_summary, indent=2))
    print(f"wrote data/blind-test-{date}.json and .csv")


# ---------------------------------------------------------------- human test


def cmd_human(args):
    _, pairs = build_pairs()
    rng = random.Random(SEED + 2)
    judgeable = [p for p in pairs if not p["unchanged"]]
    picks = []
    for cond, want in (("cold", 2), ("calibrated", 2), ("baseline", 2),
                       ("additive", 2), ("subtractive", 2), ("pipeline", 2)):
        cands = sorted([p for p in judgeable if p["condition"] == cond],
                       key=lambda x: x["pair_id"])
        rng.shuffle(cands)
        picks += cands[:want]
    rng.shuffle(picks)

    lines = [
        "# The blind test, for the author",
        "",
        "Twelve pairs. In each pair one passage is yours, unedited (typography",
        "normalized to plain ASCII); the other is a machine version - either",
        "your prose run through blader/humanizer v2.9.1 (with or without a",
        "writing sample), or a paragraph written from scratch on a topic you",
        "have written about (by a bare model, by the leftist-political-theology",
        "skill, by a model carrying avoid-ai-writing v3.19.0, or by the",
        "additive-then-subtractive pipeline). Which condition each pair comes",
        "from is in the key, not here.",
        "",
        "For each pair, circle the passage you believe you wrote. Record answers",
        "on the sheet at the bottom. The key is NOT in this file - it lives in",
        "`data/blind-test-human-key.json`. Don't open it until you're done.",
        "",
    ]
    key = {}
    for i, p in enumerate(picks, 1):
        orig_pos = rng.choice(["A", "B"])
        key[f"pair_{i}"] = {
            "pair_id": p["pair_id"], "condition": p["condition"],
            "author_passage": orig_pos, "source_id": p["source_id"],
        }
        a, b = ((p["original"], p["candidate"]) if orig_pos == "A"
                else (p["candidate"], p["original"]))
        lines += [f"## Pair {i}", "", "**A.** " + a, "", "**B.** " + b, ""]
    lines += [
        "---", "", "## Answer sheet", "",
        "| Pair | Your pick (A/B) | Sure? (1-3) |", "|---|---|---|",
    ] + [f"| {i} |  |  |" for i in range(1, len(picks) + 1)] + [
        "", "Score against `data/blind-test-human-key.json` when finished.",
        "Chance is 6/12. Your read outranks the machine judges' - if you",
        "disagree with them, you are the ground truth here.",
    ]
    (REPO / "docs/BLIND-TEST-HUMAN.md").write_text("\n".join(lines))
    (DATA / "blind-test-human-key.json").write_text(json.dumps(key, indent=2))
    print(f"wrote docs/BLIND-TEST-HUMAN.md ({len(picks)} pairs) "
          "and data/blind-test-human-key.json")


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in [("select", cmd_select), ("gen", cmd_gen),
                     ("gen-e3", cmd_gen_e3), ("judge", cmd_judge),
                     ("rate", cmd_rate), ("score", cmd_score),
                     ("human", cmd_human)]:
        sp = sub.add_parser(name)
        sp.add_argument("--force", action="store_true")
        sp.set_defaults(fn=fn)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
