# Methodology

How the data in `data/` is collected and how the Upkeep Index is computed.
Implemented in [`scripts/measure.py`](../scripts/measure.py) — if the two ever
disagree, the script is the truth and this document is the bug.

## Discovery: how the candidate list was built

**Three vocabulary families must be queried.** Projects solving this problem name
themselves from unrelated lexical stems, and GitHub ANDs query terms against
name, description, and topics — so a query containing "humanize" is
*structurally incapable* of returning a repo called `avoid-ai-writing`.

| Family | Queries | Example repos |
|---|---|---|
| **humanize** | `humanizer+skill`, `humanize+ai+writing+skill`, `ai+humanizer+claude`, `humanizer+agent+skill`, `humanize-text` | `humanizer`, `patina`, `humanizalo` |
| **avoid / remove** | `avoid-ai-writing`, `remove+ai+patterns+skill`, `ai+writing+patterns+skill`, `anti-ai+writing` | `avoid-ai-writing`, `remove-ai-flavor-writing-skill`, `insanca` |
| **slop / de-slop** | `ai+slop+skill`, `de-slop+skill`, `deslop`, `ai+tells+skill` | `stop-slop`, `slopbuster`, `deslopify`, `unslop` |

Each query is star-sorted, 15 deep. Results are hand-triaged into five
categories, recorded in [`scripts/candidates.txt`](../scripts/candidates.txt):

| Category | Meaning |
|---|---|
| `skill-en` | English prose skill — the directly comparable set |
| `skill-i18n` | Same idea, another language (ZH/RU/DE/JA/TW/CS/FR/VI/ES/TR/HE/AR) |
| `skill-domain` | Narrowed to a domain: academic, thesis, MBA, code, slides |
| `toolkit` | A library, app, or pipeline — **not** an installable skill |
| `adjacent` | Same anti-slop instinct, different medium — design, code, general output taste |

Two category tags carry weight. **`toolkit`:** `lynote-ai/humanize-text` (1,539★)
ranks high but is a Python package needing API keys, not a skill — comparing it
on stars is a category error. **`adjacent`:** `Leonxlnx/taste-skill` (69,009★)
and `Nutlope/hallmark` (19,709★) dominate star-sorted results and **never touch
prose.** They are measured but excluded from prose rankings.

### Post-mortem: how v1 missed a 14,714-star project

Recorded because it is the same class of error this repo exists to criticize.

**v1 (`data/snapshot-2026-07-29.json`) searched only the "humanize" family** —
all five queries anchored on that stem. It therefore never saw:

- **`hardikpandya/stop-slop` — 14,714 stars.** An English prose skill that would
  have ranked 4th overall. v1's central claim, that the #2 by stars was a dead
  Chinese port, was materially wrong: there was a 14.7k-star English competitor.
  (It is *also* abandoned — 134 days idle, grade F — so the thesis survived. By
  luck, not method.)
- **`conorbronsdon/avoid-ai-writing` — 2,683 stars, and the highest-upkeep
  English prose skill in the survey (A+, 86.6).** v1's top recommendation was a
  C+ project, because the A+ one was unreachable from its queries.
- `jalaalrd/anti-ai-slop-writing` (228★), `stephenturner/skill-deslop` (330★),
  `Hainrixz/humanizalo` (82★), `gabelul/slopbuster` (27★ — the actual source of
  a "152 patterns" claim v1 encountered in third-party coverage and could not
  place), and ~20 more.

**The aggravating detail:** v1's own methodology file contained the warning —
*"the term of art is unsettled… Any single query misses a third of the field"* —
and listed "unslop" and "remove AI flavor" as examples. The risk was documented
and then not acted on. Naming a bias is not the same as correcting for it.

**Generalizable lesson:** when a field has no agreed term of art, query the
*named alternatives you already wrote down*, then run one deliberately
orthogonal query per family and check whether the top result was already in your
set. If it wasn't, the vocabulary is wider than assumed. v2 grew from 37 to 68
repos on that check alone.

## Collection

One `gh api` pass per repo, ~6 calls:

| Field | Source |
|---|---|
| stars, forks, license, created, last push | `repos/{repo}` |
| total commits | `repos/{repo}/commits` — Link-header `rel="last"` trick |
| commits, trailing 30d | `repos/{repo}/commits?since=…` |
| version tags | `repos/{repo}/tags` |
| active weeks | `repos/{repo}/stats/commit_activity` |

**The Link-header trick.** Asking for `per_page=1` and reading the `rel="last"`
page number from the `Link` header returns a total count in one request instead
of walking every page. A repo with 943 commits costs one call, not ten.

**Polling the stats endpoint.** GitHub computes `/stats/*` on demand: the first
request returns HTTP 202 with an empty body and schedules the job. A naive
single call leaves most repos with no data — in the first run of this script,
**23 of 37** came back empty, and because the missing component silently scored
zero, live projects were being graded F. `commit_activity()` now polls up to
four times with a 1.5s incremental backoff, which brought the miss rate to
**0 of 37**.

That bug is worth naming because it is the exact failure this repo is about: a
number that looks authoritative, is silently wrong, and confirms a plausible
story ("most of these are abandoned") so nobody checks it.

## The Upkeep Index

Score out of 100, from four components:

### Freshness — 30 points

Days since the last push, stepped:

| Idle | Points |
|---|---:|
| ≤ 7 days | 30 |
| ≤ 14 | 25 |
| ≤ 30 | 20 |
| ≤ 60 | 10 |
| ≤ 90 | 5 |
| > 90 | 0 |

The cliff at 90 days is a judgment call: in an ecosystem where the dominant
project is six months old, a quarter of silence is abandonment, not a lull.

### Sustained cadence — 30 points

`active_weeks ÷ min(weeks_alive, 52)`, capped at 1.0, times 30.

An active week is any week with ≥1 commit. The denominator is capped at 52
because GitHub's stats window is one year; without the cap, repos older than a
year would be structurally penalized.

**This is the component that does the work.** Velocity and freshness can both
be satisfied by a single burst. Sustained cadence can only be satisfied by
showing up repeatedly, which is what "maintained" actually means.

### Velocity — 20 points

`(commits ÷ weeks_alive) × 4`, capped at 20. Four commits/week saturates it.
Capped deliberately: `patina` averages 42/week, and an uncapped term would let
one hyperactive project dominate the scale.

### Releases — 20 points

`tags × 2`, capped at 20. Ten tags saturates it. Tags are evidence of
deliberate iteration — someone decided a state was worth naming — which is a
different signal from commit count. A repo can have 400 commits and no tags
(`StealthHumanizer`) or 30 tags on 146 commits (`TextHumanize`).

### Grades

| Score | Grade |
|---:|---|
| ≥ 85 | A+ |
| ≥ 75 | A |
| ≥ 65 | B+ |
| ≥ 55 | B |
| ≥ 45 | C+ |
| ≥ 35 | C |
| ≥ 25 | D |
| < 25 | F |

## Confidence

Every row carries a `confidence` field derived from repo age:

| Age | Confidence |
|---|---|
| < 30 days | `low` |
| 30–90 days | `medium` |
| > 90 days | `high` |

This exists because **the metric inflates young repos.** Freshness and velocity
both reward an initial burst, so a 9-day-old project with 56 commits
(`longhang2004/vietnamese-humanizer`, 91.3 A+) out-scores one with 189 days and
217 commits (`marmbiz/humanizer-de`, 88.9 A+). The second has proven it can
sustain; the first has not had the chance. Seven of 37 repos are
low-confidence. **Read a low-confidence A as "promising," never as "proven."**

## Known limitations

Stated plainly, because a metric whose weaknesses are hidden is worse than no
metric.

1. **Young-repo inflation.** Above. Mitigated by `confidence`, not solved.
2. **Commit count is not effort.** One commit can be a rewrite; twenty can be
   typos. Nothing here reads diffs. A project that squashes looks lazier than
   one that does not.
3. **Tags are optional.** Projects that ship continuously without tagging lose
   up to 20 points for a release convention, not for lack of work. This is why
   `blader/humanizer` (2 tags) scores C+ despite being healthy.
4. **Rescaling on missing data.** If the stats endpoint never warms after four
   attempts, the score is computed over the remaining 70 points and rescaled to
   100. Better than charging 30 points for a cache miss, but such a score is
   not strictly comparable. `sustained_available: false` flags it. Currently 0
   of 37.
5. **Upkeep is not quality.** A abandoned skill with a brilliant pattern set
   may still outperform a busy one. This measures whether anyone is home, not
   whether the writing gets better. Nothing here evaluates output.
6. **No output evaluation at all.** The obvious missing piece: run the same
   text through each skill and score the results. That requires a rubric and a
   human judge, and would be a different project. Pattern *counts* quoted in
   `PROFILES.md` are each project's own claim, not independently verified.
   *Partially closed 2026-07-29:* [`BLIND-TEST.md`](BLIND-TEST.md) blind-tests
   the output of two skills (`blader/humanizer` on genuine human prose;
   `avoid-ai-writing` and a person-specific additive skill in a four-arm
   drafting experiment) against one author's held-out corpus. The instrument
   now exists and is reusable; the survey-wide gap stands — the other 66
   projects remain output-unevaluated, and those judges are models, not
   people.
7. **Single snapshot.** One day's reading. Trends need repeated runs; the
   date-stamped filenames are designed so snapshots accumulate rather than
   overwrite.

## Provenance

Mechanism descriptions in `PROFILES.md` come from each project's README and
`SKILL.md` as of 2026-07-29. Where a project's own marketing conflicts with its
documentation, the documentation is used and the conflict noted. Third-party
blog posts were **not** used for any figure in this repo: several were
circulating a 3,085-star count for `blader/humanizer` when the API reported
32,013 — roughly a 10× error — which is why every number here is script-derived.
