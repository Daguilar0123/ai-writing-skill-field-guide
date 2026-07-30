# Finding the Best AI Text Humanizer Skill

A measured survey of the open-source skills that strip AI-writing tells — "delve",
em-dash pileups, rule-of-three, sycophantic openers — out of drafted text.

The question is not "which one has the most stars." It is **"which one is
actually being improved?"** Those turn out to be nearly unrelated.

> **Headline finding (measured 2026-07-30, n = 68):** across the 54 prose-focused
> skills, star count and maintenance activity are statistically unrelated —
> **Spearman ρ = +0.197, Pearson r = −0.029.** Two of the five most-starred
> projects, holding **28,880 stars between them, have been abandoned for over
> four months.**

68 repos · 165,591 stars · 4,565 commits observed · 990 in the trailing 30 days ·
**15 repos (18.4% of all stars) abandoned** by the >90-day test.

## Just tell me what to install

**For English prose: [`conorbronsdon/avoid-ai-writing`](https://github.com/conorbronsdon/avoid-ai-writing)** — 2,683★, **Upkeep A+ (86.6)**, 111 commits, 18 in the last 30 days, pushed today.

It is the best-maintained English prose skill in this survey, and it is the only
one that solves the problem most likely to bite you: it has a **detect-only mode**
that reports without rewriting, and **density-tiered flagging** (Tier 1 always
flags, Tier 2 only when clustered, Tier 3 only at high density) so it does not
maul text that was already human-written.

**If you want the safe default instead:** [`blader/humanizer`](https://github.com/blader/humanizer) — 32,030★, Upkeep C+ (54.5). Not a bad
choice; 2,919 forks means other people find the bugs. But see the warning below
if you write your own prose.

**If you write your own prose, read [§ The failure mode](#the-failure-mode-that-matters-most) before installing anything.**

## Stars vs. upkeep, top of the leaderboard

| Stars | Repo | Upkeep | Idle | Note |
|---:|---|---|---:|---|
| 69,009 | `Leonxlnx/taste-skill` | B+ | 6d | **not prose** — output taste |
| 32,030 | `blader/humanizer` | C+ | 7d | the famous one |
| 19,709 | `Nutlope/hallmark` | C | 33d | **not prose** — design |
| 14,714 | `hardikpandya/stop-slop` | **F** | **134d** | abandoned |
| 14,166 | `op7418/Humanizer-zh` | **F** | **191d** | abandoned, frozen fork |
| 2,683 | `conorbronsdon/avoid-ai-writing` | **A+** | **0d** | ← the actual pick |

Note the two `not prose` rows. Star-sorted search in this space is dominated by
**adjacent** skills — design and general output-taste tools that never touch a
sentence. They are tagged `adjacent` in the data and excluded from prose
rankings, because a newcomer sorting by stars hits them first and is misled.

## English prose skills ranked by upkeep

| Grade | Score | Repo | Stars | Commits | Idle |
|---|---:|---|---:|---:|---:|
| **A+** | 86.6 | [conorbronsdon/avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) | 2,683 | 111 | 0d |
| A | 76.8 | [isatimur/de-slop](https://github.com/isatimur/de-slop) | 2 | 47 | 10d |
| A ⚠ | 76.0 | [NulightJens/humanizer-stack](https://github.com/NulightJens/humanizer-stack) | 146 | 4 | 5d |
| A | 75.7 | [numen-tech/slopornot](https://github.com/numen-tech/slopornot) | 37 | 59 | 27d |
| B | 64.8 | [MohamedAbdallah-14/unslop](https://github.com/MohamedAbdallah-14/unslop) | 86 | 67 | 30d |
| B | 61.8 | [Anbeeld/WRITING.md](https://github.com/Anbeeld/WRITING.md) | 334 | 18 | 7d |
| C+ | 54.5 | [blader/humanizer](https://github.com/blader/humanizer) | 32,030 | 43 | 7d |
| C | 44.9 | [brandonwise/humanizer](https://github.com/brandonwise/humanizer) | 105 | 20 | 2d |
| C | 43.1 | [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill) | 137 | 46 | 14d |
| C | 37.1 | [harshaneel/humanize](https://github.com/harshaneel/humanize) | 306 | 24 | 19d |
| **F** | 3.8 | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | **14,714** | 12 | **134d** |

⚠ = `confidence: low`, under 30 days old — promising, not proven.

The most-starred entry is second-to-last. `isatimur/de-slop` has **two stars** and
outranks it by 73 points.

Non-English and domain-specific skills — several with better upkeep than the
English leaders — are in [`docs/PROFILES.md`](docs/PROFILES.md).

## The failure mode that matters most

If you write your own prose, this is the finding to act on. In
`blader/humanizer`'s issue tracker, **three unconnected users across six months
reported the same defect, and all three were declined:**

| Issue | Date | Report | Outcome |
|---|---|---|---|
| [#2](https://github.com/blader/humanizer/issues/2) | Jan 19 | Ran it on **human-written** text; the edits made GPTZero flag the result **100% AI** on both basic and advanced scans | `not_planned` |
| [#93](https://github.com/blader/humanizer/issues/93) | Apr 13 | "Unnecessary rewrites that strip voice from already-authentic writing." Proposed a tell-density pre-check | `not_planned` |
| [#172](https://github.com/blader/humanizer/issues/172) | Jul | Proposed an explicit light-edit mode for human input | `not_planned` |

The skill assumes its input is machine-generated and never checks. One report is
an anecdote; three across six months, each declined, is an accepted design
limitation.

**Measured (2026-07-29).** This repo ran the test those three issues asked
for: 16 held-out paragraphs by one author through the current skill (v2.9.1),
cold and with a writing sample, then blind forced-choice judging against the
originals. Judges that passed a competence control identified the humanized
version **83% of the time cold (25/30, CI 66–93) and 77% calibrated (23/30,
CI 59–88)** against a 50% chance floor — a median edit of 8–9% of tokens was
enough, and the giveaway was usually the *repair itself* (the author's comma
splices, redundancies, and "in order to" are load-bearing). Calibration
mitigates; it does not cover the case. The skill's own audit step called the
inputs human and edited them anyway. Design, caveats, and raw data:
[`docs/BLIND-TEST.md`](docs/BLIND-TEST.md) — n is small and the judges are
models, so read the intervals.

**`avoid-ai-writing` ships exactly what those three users asked for** — density
tiering and a detect-only mode described as useful "when patterns may be
intentional." That is the single strongest practical reason to prefer it.

If you use `blader/humanizer` anyway, **supply a writing sample.** Voice
calibration is its only guard against this, it is off by default, and the
maintainer's stated reason for declining #172 was that calibration already covers
the case.

## What's here

```
README.md                      findings and recommendations
docs/METHODOLOGY.md            the Upkeep Index + a post-mortem on how v1 missed a 14,714-star project
docs/PROFILES.md               how each skill works, mechanism by mechanism
docs/FINDINGS.md               the analysis
docs/VOICE-SKILLS.md           why every skill here is subtractive, and what an additive one looks like
docs/BLIND-TEST.md             the output evaluation nobody in the field has published
docs/WHAT-WE-LEARNED.md        methods post-mortem: what the failed experiment taught
docs/BLIND-TEST.md             the blind output test: humanizer damage + the 2x2 composition experiment
docs/BLIND-TEST-HUMAN.md       the same test sized for a human judge (answer key kept separately)
data/snapshot-2026-07-30.json  current measured data (+ .csv)
data/snapshot-2026-07-29.json  v1 — kept deliberately; snapshots accumulate
data/blind-test-2026-07-29.json  blind-test results: verdicts, rationales, ratings (+ .csv)
scripts/measure.py             regenerates the data from the GitHub API
scripts/blind_test.py          the blind-test harness (select/generate/judge/rate/score)
scripts/candidates.txt         tracked repos + the three search vocabularies
```

## Reproducing the data

No hand-copied numbers — everything derives from one script.

```bash
gh auth status                 # requires an authenticated GitHub CLI
python3 scripts/measure.py     # → data/snapshot-<today>.{json,csv}
```

~6 API calls per repo. To track a new project, add a line to
`scripts/candidates.txt` and re-run.

## The Upkeep Index

Score out of 100 measuring whether a project is still being worked on:

| Component | Weight | Captures |
|---|---:|---|
| **Freshness** — days since last push | 30 | Is it alive *right now* |
| **Sustained cadence** — active weeks ÷ weeks alive | 30 | Steady work vs. one dump then silence |
| **Velocity** — commits ÷ weeks alive | 20 | Raw throughput |
| **Releases** — version tags | 20 | Deliberate iteration, not typo fixes |

Sustained cadence does the real work — velocity and freshness are both
satisfiable by a single burst.

Full definition, cutoffs, and an honest limitations list:
[`docs/METHODOLOGY.md`](docs/METHODOLOGY.md). The analysis:
[`docs/FINDINGS.md`](docs/FINDINGS.md).

## Searching this space yourself

The single most useful thing in this repo may be the search vocabulary. Projects
solving this problem use **three unrelated naming families**, and querying one
finds none of the others:

| Family | Examples |
|---|---|
| **humanize** | `humanizer`, `humanize-text`, `patina`, `humanizalo` |
| **avoid / remove** | `avoid-ai-writing`, `remove-ai-flavor`, `insanca` |
| **slop / de-slop** | `stop-slop`, `slopbuster`, `deslopify`, `unslop`, `anti-ai-slop-writing` |

GitHub ANDs query terms against name, description, and topics — so no query
containing "humanize" can reach a repo called `avoid-ai-writing`. **v1 of this
survey searched only the first family and missed a 14,714-star project.** The
post-mortem is in `METHODOLOGY.md`; the corrected query set is in
`candidates.txt`.

## Two honest caveats

**On detector evasion.** Part of this ecosystem markets bypassing
GPTZero/Turnitin. The better-engineered projects say plainly that surface
rewriting does not beat learned classifiers: `unslop` measures its own detector
movement at 0.0–0.2pp, `harshaneel/humanize` scopes its claim to
perplexity-based detectors, and `patina` states outright it is not a
detector-bypass tool. Treat "bypasses AI detection" as marketing unless numbers
are published — and note blader #2 above, where humanizing human text made a
detector *more* confident. For coursework or a thesis, institutional
AI-disclosure policy is the binding constraint, not the tool.

**On what a humanizer is for.** These tools do not improve correctness; they
remove the machine register. Applied to prose that already has a voice, the
em-dash and rule-of-three rules fight the author. The useful case is AI-drafted
text that needs to stop sounding drafted.

And there is a ceiling. An independent stress test of `blader/humanizer` found
generic AI phrasing replaced by a recognizable *humanizer* voice — fragments,
short paragraphs, staccato. A new fingerprint, not the absence of one. That is
structural, not a gap in the pattern list: a skill defined by what it removes has
no target to land on, so the model supplies a default, and the default is the
same for every user. **You cannot get a voice by subtraction.**
[`docs/VOICE-SKILLS.md`](docs/VOICE-SKILLS.md) works through what the additive
alternative looks like, using a person-specific writing skill built independently
of this survey — including a failure mode none of the 68 repos guards against.

The additive alternative was then blind-tested too, and **it did not pass
either**: qualified judges identified its drafts 16/16, and its outputs scored
*more* machine-like on a blinded tell rating (6.88/10) than a bare model's
(5.38) — it wrote the author's highlight reel, not his median sentence. The
subtraction ceiling is now measured; the additive escape from it is not yet
demonstrated. [`docs/BLIND-TEST.md`](docs/BLIND-TEST.md) has both results.

## Disclosure

**Daniel Aguilar**, the author of this survey, filed
[issue #12](https://github.com/conorbronsdon/avoid-ai-writing/issues/12) on
`conorbronsdon/avoid-ai-writing` (May 2026) — a Claude Cowork compatibility
report, which the maintainer acted on by documenting the gap and repackaging the
skill as an installable plugin. He is the reporter, not a listed contributor: no
merged commits, and the fork carries none. **That project ranks first on upkeep
in this survey.**

That ranking is script-derived and reproducible: run `scripts/measure.py` and
check. Its A+ rests on 111 commits, 18 in the trailing 30 days, 6 version tags
and a same-day push — none of which this survey's author had any hand in. The
disclosure is here so you can weigh it yourself rather than discover it later.

[`docs/VOICE-SKILLS.md`](docs/VOICE-SKILLS.md) also examines a writing skill he
built, as the worked counter-example to the subtractive design every surveyed
project shares. It is not ranked or scored against the 68, and it is not a
recommendation — it is used there as a case study, and when this repo finally
built the blind test ([`docs/BLIND-TEST.md`](docs/BLIND-TEST.md)), **his skill
failed it**: judges identified its drafts 16 of 16 times. The negative result
on the author's own tool is published with the same prominence as everything
else here, which is the only reason to trust the rest.

## License

MIT — see [LICENSE](LICENSE). Measured data describes third-party repositories,
each under its own license (recorded per row in the snapshot).
