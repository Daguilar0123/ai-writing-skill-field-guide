# Findings

Analysis of [`../data/snapshot-2026-07-30.json`](../data/snapshot-2026-07-30.json).
n = 68 repos, of which 54 are prose-focused skills and 8 are `adjacent`
(design/code/taste — measured, excluded from prose rankings).

Supersedes the v1 analysis of `snapshot-2026-07-29.json` (n = 37), which searched
only one of three naming vocabularies. See the post-mortem in
[`METHODOLOGY.md`](METHODOLOGY.md).

## 1. Stars and maintenance are unrelated

| Statistic | All 68 | Prose skills only (54) |
|---|---:|---:|
| Pearson r (stars vs. upkeep) | +0.111 | **−0.029** |
| Spearman ρ (rank correlation) | +0.263 | **+0.197** |

On the set that matters — actual prose skills — both coefficients sit within
noise of zero. A star count carries **no usable information** about whether a
humanizer skill is still being worked on.

The mildly positive all-68 figure is an artifact: the `adjacent` design/taste
skills are both very popular and fairly active, which drags the coefficient up
while telling you nothing about prose tools.

## 2. Two of the top five by stars are abandoned

| Stars | Repo | Upkeep | Idle |
|---:|---|---|---:|
| 69,009 | `Leonxlnx/taste-skill` | B+ | 6d |
| 32,030 | `blader/humanizer` | C+ | 7d |
| 19,709 | `Nutlope/hallmark` | C | 33d |
| **14,714** | **`hardikpandya/stop-slop`** | **F** | **134d** |
| **14,166** | **`op7418/Humanizer-zh`** | **F** | **191d** |

**28,880 stars** — more than a sixth of the survey's total — point at two dead
projects. Across all 68 repos, **15 are abandoned** by the >90-day test, holding
**30,430 stars (18.4% of all stars measured).**

Neither dead project looks dead. Both have clean READMEs, four-figure fork counts,
and no visible signal other than a last-commit date most people never check.

- `hardikpandya/stop-slop` — 14,714 stars, 1,048 forks, **12 commits total**, 134 days idle. An English prose skill with a legible 5-dimension scoring rubric. It spread because it reads well.
- `op7418/Humanizer-zh` — 14,166 stars, a Chinese translation of an early `blader/humanizer` published one day after the original. Upstream has since shipped v2.0 → v2.9.1 (full rewrite, voice calibration, three new patterns, the no-fabrication rule). None of it reached the fork.

## 3. The best-maintained English prose skill has 0.4% of the leader's stars

| | Repo | Stars | Upkeep |
|---|---|---:|---|
| Most stars | `blader/humanizer` | 32,030 | C+ (54.5) |
| **Best upkeep** | **`conorbronsdon/avoid-ai-writing`** | **2,683** | **A+ (86.6)** |
| Best upkeep, any category | `devswha/patina` | 278 | A+ (95.7) |

`avoid-ai-writing`: 111 commits, 18 in the trailing 30 days, 6 version tags,
pushed the day of measurement. `blader/humanizer`: 43 commits, 2 tags.

And `isatimur/de-slop` — **two stars** — scores 76.8 (A) on 47 commits,
outranking the 32,030-star leader by 22 points.

## 4. Grade distribution is bimodal, and the floor is crowded

| Grade | Count | |
|---|---:|---|
| A+ | 5 | █████ |
| A | 10 | ██████████ |
| B+ | 3 | ███ |
| B | 4 | ████ |
| C+ | 5 | █████ |
| C | 9 | █████████ |
| D | 3 | ███ |
| **F** | **29** | █████████████████████████████ |

**29 of 68 (43%) score F.** Either someone is actively working — 15 repos at
A/A+ — or the project has effectively stopped. Little sits in the middle, which
is what a field of single-maintainer weekend projects looks like: it is either
someone's current interest or it is not.

Expanding the survey made this worse, not better. v1 found 10 F grades in 37
repos (27%); v2 finds 29 in 68 (43%). The repos reachable only from the second
and third search vocabularies are, on average, **more** abandoned — a lot of them
were launched into a crowded moment and dropped.

## 5. Attention and effort are pointed at different projects

Sorted by stars, `blader/humanizer` holds 19.3% of the survey's 165,591 stars and
`Leonxlnx/taste-skill` 41.7% — but `taste-skill` isn't a prose tool.

Meanwhile the four highest-upkeep prose projects — `devswha/patina` (278★),
`conorbronsdon/avoid-ai-writing` (2,683★), `marmbiz/humanizer-de` (71★),
`Vladimir-Human/humanizer-ru` (85★) — hold **3,117 stars, 1.9% of the total**,
while accounting for **1,452 of 4,565 commits observed (31.8%)** and a large
share of the 990 commits in the trailing 30 days.

## 6. Two theses about what a humanizer should target

The interesting technical disagreement, still unresolved:

**Surface/lexical** — the majority. Pattern-match AI vocabulary, punctuation,
sentence rhythm; rewrite. `blader/humanizer` (33 patterns), `Aboudjem` (53),
`avoid-ai-writing` (59 categories + 112-entry tiered table), `unslop`
(regex-first).

**Structural/discourse** — the challengers. `NulightJens/humanizer-stack` cites
StoryScope (Russell et al., 2026): professional surface rewriting moved detection
by **1.6 points**, while discourse-only features hit **93.2% F1** with no style
analysis at all. `harshaneel/humanize` arrives independently at a compatible
conclusion — detection catches **RLHF register**, not statistical signatures — and
its ninth lever strips instruction-tuning artifacts.

If either holds, most of the pattern-counting here optimizes the wrong layer, and
"59 patterns vs. 33" is not the axis that matters. Both structural projects have
weak or unproven upkeep (C, and a provisional A on six days), so the better
argument currently sits on the less-maintained code.

## 7. Honesty tracks quality

An unplanned finding that replicated as the survey grew. Projects that publish
their own limitations are the same ones that publish measurements:

| Project | Admits |
|---|---|
| `unslop` | Deterministic mode moves detector scores 0.0–0.2pp; cross-model paraphrase is the real lever, which it cannot do |
| `harshaneel/humanize` | Defeats perplexity detectors, **not** learned classifiers |
| `patina` | Publishes its own **16.0% false-positive rate**; states it is not a detector-bypass tool |
| `avoid-ai-writing` | Ships a detect-only mode premised on patterns sometimes being intentional — i.e. that the tool can be wrong |

Against projects marketing "bypass GPTZero, Turnitin & AI detectors" with no
published numbers. **A humanizer that will not tell you its false-positive rate
has not computed one.**

## 8. Practical read

1. **Sort by last-commit date, not stars.** One click would have filtered both 14k-star corpses.
2. **Check which vocabulary you searched.** Three unrelated naming families exist; one query set finds a third of the field. This survey made exactly that error in v1.
3. **Check it's even a skill, and that it targets prose.** Three of the top ten by stars are apps or libraries; two more are design tools.
4. **Popular ≠ maintained; maintained ≠ best.** `blader/humanizer`'s 2,919 forks of bug-finding is real value that no upkeep score captures.
5. **Distrust unquantified detector claims.** Every project that measured honestly reports surface rewriting barely moves modern detectors — and `blader/humanizer` #2 documents human text scoring *worse* after treatment.
6. **A humanizer cannot give text a voice.** It removes machine register. On prose that already has an author's voice, the em-dash and rule-of-three rules fight the writer.

## What would strengthen this

**Output evaluation.** The missing piece: the same input text through each skill,
scored blind. That needs a rubric and a human judge, and it is the difference
between "who is working on this" — which this repo answers — and "which one is
better," which it does not.

**Repeated snapshots.** Two now exist, and the v1→v2 pair is already informative:
`devswha/patina` went from 943 to 1,005 commits in about a day, and its 30-day
window from 307 to 369. That is a genuine sprint, not a measurement artifact.
Date-stamped filenames exist so runs accumulate; a few months would show whether
`blader/humanizer` is finished or slowing.
