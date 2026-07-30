# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A **measurement and research repo**, not an application. It surveys open-source
AI-humanizer / anti-AI-writing agent skills on GitHub and answers one question:
*which ones are actually still being improved?* The finding that organizes
everything is that star count and maintenance activity are unrelated — across the
54 prose skills in the 2026-07-30 snapshot, Spearman ρ = +0.197, Pearson
r = −0.029 (n = 68 total).

**Intended audience is external.** As of July 2026 Danny has decided this becomes
a public repo written for people searching for a good humanizer skill — not a
personal notebook. Write for a stranger who arrived from a search engine.
Repo-name and publication decisions were still open at that point; confirm before
renaming or pushing anywhere.

There is no build, no server, no package to install. The deliverable is
measured data plus prose derived from it.

## The core invariant

**Every number published in this repo must be derived from `scripts/measure.py`.
Never hand-copy a figure, and never take one from a blog post or a README.**

This is not stylistic fussiness. The repo exists because third-party write-ups
were circulating a 3,085-star count for `blader/humanizer` while the GitHub API
reported 32,013 — a 10× error. If the repo repeats that class of mistake it has
no reason to exist.

When you state a derived statistic (a share, a correlation, a subtotal),
**compute it against `data/*.json` and paste the computed value.** Arithmetic
done in your head has already been wrong here: the first draft of
`docs/FINDINGS.md` misstated total stars as "46,000-odd" (actual: 54,366),
blader's share as 46% (actual: 58.9%), and the abandoned-star share as "over a
third" (actual: 67%). All three had to be corrected against the data.

## Provenance: this is the published export, not the working repo

**You are in the published repo. Its history does not mirror the working repo's,
and that is deliberate — not a mistake to be repaired casually.** Read this
before touching history or adding data files.

| | Path | History |
|---|---|---|
| Working repo | `~/ai-writing-skill-field-guide` | the full audit trail, **never pushed** |
| Published repo (here) | `~/ai-writing-skill-field-guide-public` | export → [Daguilar0123/ai-writing-skill-field-guide](https://github.com/Daguilar0123/ai-writing-skill-field-guide) |

This repo was created on 2026-07-30 by `git archive HEAD | tar -x` out of the
working repo — a content snapshot with no ancestry — then `git init` and a
single commit. It was **not** a rename or a clone. The reason is the whole point: the
working repo's history contains the author's unpublished writing (held-out
paragraphs from unpublished seminary papers, a withdrawn 2013 post, and a named
third party). Publishing that history would have published the very material the
redaction removed from the files.

So the two repos diverge in what they are for: the working repo is the audit
trail, this one is the artifact. Findings and corrections are worked out there
and arrive here redacted.

**The rules that follow from that:**

- **Never `git push` the working repo, and never add it as a remote here.**
- Redaction is enforced by `scripts/redact_for_publication.py --check`, which
  fails on any denylisted term in a tracked file. Run it before any commit that
  touches `data/`. It exits 0 clean at both HEADs as of 2026-07-30.
- The denylist lives in `.redaction-denylist.local`, is gitignored, and **is
  absent from this repo by design** — it names what it removes, so publishing it
  would defeat it. `--check` cannot run here until it is copied in from the
  working repo; copy it in, run, delete it. Never commit it.
- The checker is content-based, not schema-based, so it catches leaks in file
  shapes it was not written for. Trust the exit code over your reading of the diff.
- Danny confirms (July 2026) that publishing his unpublished text is his call
  alone. Do not widen what is published on your own judgment.

## Commands

```bash
gh auth status                              # prerequisite — measure.py exits 1 without it
python3 scripts/measure.py                  # → data/snapshot-<today>.{json,csv}
python3 scripts/measure.py --repo blader/humanizer   # spot-check one repo
python3 scripts/measure.py --out data/custom.json    # explicit output path
```

~6 API calls per repo, 37 repos, comfortably inside the authenticated rate
limit. A full run takes a few minutes, mostly spent polling GitHub's stats
endpoint.

There is **no test suite and no linter**. If you add either, update this section.

## Data flow

```
scripts/candidates.txt   hand-curated repo list + category tags
        │
        ▼
scripts/measure.py       queries GitHub API, computes the Upkeep Index
        │
        ▼
data/snapshot-<date>.json   canonical output (.csv is a convenience mirror)
        │
        ▼
README.md, docs/*.md     prose and tables, all figures traceable to the snapshot
```

To track a new project, add one line to `scripts/candidates.txt` and re-run.
Nothing else needs editing.

### Search three vocabularies, always

**This repo's worst error to date, and the one most likely to recur.** Projects
here name themselves from three unrelated stems, and GitHub ANDs query terms
against name/description/topics — so no query containing "humanize" can ever
return a repo called `avoid-ai-writing`:

| Family | Query with |
|---|---|
| **humanize** | `humanizer+skill`, `humanize-text`, `ai+humanizer+claude` |
| **avoid / remove** | `avoid-ai-writing`, `remove+ai+patterns+skill`, `anti-ai+writing` |
| **slop / de-slop** | `ai+slop+skill`, `deslop`, `de-slop+skill`, `ai+tells+skill` |

v1 (2026-07-29, n=37) searched only the first family and missed
`hardikpandya/stop-slop` (**14,714 stars**) and
`conorbronsdon/avoid-ai-writing` — which turned out to be the **highest-upkeep
English prose skill in the field**. v1's top recommendation was a C+ project
because the A+ one was unreachable from its queries. v2 grew to 68 repos.

The aggravating part: v1's own `METHODOLOGY.md` contained the warning that the
term of art was unsettled, and listed variants — then ran five queries on one
stem. **Naming a bias is not correcting for it.** When adding coverage, run one
deliberately orthogonal query per family and check whether its top result was
already in `candidates.txt`. If not, the vocabulary is wider than assumed.

Also keep the `adjacent` tag honest: `Leonxlnx/taste-skill` (69k★) and
`Nutlope/hallmark` (19.7k★) dominate star-sorted search and **never touch
prose**. They are measured but excluded from prose rankings, and the README says
so, because a newcomer sorting by stars hits them first.

Snapshots are **date-stamped so they accumulate rather than overwrite** — the
repo is designed for longitudinal comparison. Do not collapse them into a single
`latest.json`.

## The Upkeep Index — where the logic lives

Score out of 100 from four weighted components, defined as constants at the top
of `measure.py`:

| Component | Weight | Function |
|---|---:|---|
| Freshness (days idle) | 30 | `freshness_points()`, stepped, 0 past 90 days |
| Sustained cadence (active weeks ÷ weeks alive) | 30 | inline in `measure()` |
| Velocity (commits ÷ weeks alive) | 20 | capped at 4 commits/week |
| Releases (version tags) | 20 | capped at 10 tags |

**`docs/METHODOLOGY.md` and `measure.py` must stay in sync.** The doc states
weights, cutoffs, and grade boundaries explicitly. If you change a constant or a
threshold, update the doc in the same commit. Where they disagree, the script is
authoritative and the doc is the bug.

Sustained cadence is the component that carries the argument — velocity and
freshness can both be satisfied by one burst of commits, so it is the only term
that distinguishes ongoing work from a viral dump followed by silence.

## GitHub API behaviors this code depends on

Two non-obvious things, both already the source of bugs:

**`/stats/*` is computed asynchronously.** The first request returns HTTP 202
with an empty body and schedules the job. A single call left **23 of 37** repos
with no `active_weeks` data, and because the missing component scored zero,
live projects were graded F. `commit_activity()` polls up to 4 times with a 1.5s
incremental backoff, which brought the miss rate to 0 of 37. **Do not
"simplify" that retry loop away.**

**Counting via the Link header.** `gh_count()` requests `per_page=1` and reads
the `rel="last"` page number out of the `Link` header to get a total in one
request instead of paginating. A 943-commit repo costs one call. If a count ever
looks suspiciously like 1 or 100, the regex failed and it fell through to the
single-page fallback.

## Two deliberate honesty mechanisms

Both exist so the metric does not overstate itself. Preserve them.

**`confidence`** — derived from repo age (`low` under 30 days, `medium` under
90, `high` beyond). The index structurally inflates young repos: freshness and
velocity both reward an initial burst, so a 9-day-old repo with 56 commits
scores 91.3 while one with 189 days and 217 commits scores 88.9. Any A grade on
a `low`-confidence row means "promising," not "proven," and the docs mark those
rows with ⚠.

**`sustained_available`** — when the stats endpoint never warms, the score is
computed over the remaining 70 points and rescaled to 100 rather than charging
the repo 30 points for a cache miss. Such scores are not strictly comparable;
the flag exists so that is visible. Currently `true` for all 37.

`docs/METHODOLOGY.md` ends with an explicit limitations list. Keep it current —
an unstated weakness is worse than a known one. Most important: **this measures
whether anyone is home, not whether output quality is good.** Nothing in the
repo evaluates a single humanized sentence, and pattern counts quoted in
`PROFILES.md` are each project's own claim, not independently verified.

## Re-measuring goes stale in the prose

Metrics live in the data, but the docs quote them inline. After any re-run,
these contain figures that will drift:

| File | What goes stale |
|---|---|
| `README.md` | Headline stats, snapshot date, both ranking tables, every star count and grade in the recommendations |
| `docs/FINDINGS.md` | Effectively all of it — correlations, grade histogram, star/commit shares, abandoned count |
| `docs/PROFILES.md` | The bold metric line under each profile heading, plus the summary tables |
| `docs/METHODOLOGY.md` | Stats-endpoint miss rates, worked score examples, and the v1 post-mortem figures |

Grades change with no code change at all, purely because `idle_days` grows. A
repo can slide from A to C by sitting still for three weeks.

**Snapshots accumulate — never delete an old one.** `snapshot-2026-07-29.json`
(v1, n=37) is kept deliberately alongside `snapshot-2026-07-30.json` (v2, n=68)
because the pair documents the discovery failure above and gives the only
longitudinal signal available so far (`devswha/patina` went 943 → 1,005 commits
in about a day). Point prose at the newest snapshot; leave the rest in place.

## Commit convention

A code repo commits **features** (new capability for a user) and **bugfixes**
(broken behavior). This repo has neither. The analogy that holds:

> In a research project the feature is a **finding**, and the bug is a **wrong
> number**.

A feature ships new capability; a finding ships new knowledge. So commits are
typed by *what a reader should now believe differently*:

| Type | Means | Code analogue |
|---|---|---|
| `finding:` | A new or changed conclusion. **The product.** | feature |
| `coverage:` | The measured population changed — subjects added or reclassified | new scope |
| `data:` | A measurement run; a snapshot committed | build artifact |
| `metric:` | The instrument changed — same subjects, different lens | refactor |
| `correction:` | A published figure was wrong and is now right | bugfix |
| `method:` | Methodology, provenance, post-mortems — how we know | docs/infra |
| `profile:` | A per-subject writeup | module |
| `docs:` | Reader-facing prose, structure, presentation | docs |

Three rules that matter more than the taxonomy:

1. **`correction:` is never folded into another commit.** A wrong number that
   gets quietly fixed inside a `docs:` commit is unauditable, and this repo's
   entire argument is that quiet wrongness is the problem. Corrections get their
   own commit and say what was wrong, what it actually is, and how it was caught.
2. **The body states the conclusion change, not the file movement.** "Updated
   README tables" is useless. "The recommendation changed from a C+ project to an
   A+ one because the A+ one was invisible to v1's queries" is a memory entry a
   future session can act on.
3. **Commit at decision points, not just at session end.** The history is the
   project's reasoning, not its filing.

Worked example — the v1→v2 correction chain, which is what good looks like:
`coverage:` the candidate set tripled and why → `data:` the new snapshot →
`finding:` the recommendation changed → `method:` the post-mortem on how the
discovery bug happened.

## Disclosure obligation

Danny filed [issue #12](https://github.com/conorbronsdon/avoid-ai-writing/issues/12)
on `conorbronsdon/avoid-ai-writing` (May 2026) — a Claude Cowork compatibility
report; the maintainer documented the gap and repackaged the skill as an
installable plugin in response. He is the **reporter**, not a listed contributor
(no merged commits; his fork is 0 ahead / 51 behind).

That project now ranks **first on upkeep** in this survey. The README carries a
Disclosure section stating this. **Keep it there and keep it accurate** — if the
ranking changes, update the disclosure rather than dropping it. A survey that
ranks its author's own contribution first and doesn't say so is worthless, and the
ranking itself is defensible precisely because it is script-derived.

## Editorial stance

The writing is direct and it names dead projects as dead — `op7418/Humanizer-zh`
holds 14,155 stars and has been idle 191 days, and the repo says so plainly.
Maintain that. Two positions to preserve when editing:

- **Detector-evasion claims get scrutiny.** Several surveyed projects market
  Turnitin/GPTZero bypass. The better-engineered ones publish numbers showing
  surface rewriting barely moves modern detectors. Report the measured claim,
  not the marketing one, and keep the note that institutional AI-disclosure
  policy — not tool capability — is the binding constraint for academic work.
- **Low upkeep is not automatically condemnation.** `blader/humanizer` scores C+
  and is still the recommended default: a small finished Markdown file does not
  need weekly commits, and 2,916 forks of bug-finding outweighs a high commit
  rate. Do not let the metric flatten that judgment.
