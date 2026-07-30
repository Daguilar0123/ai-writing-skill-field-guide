# The blind test: measuring what the field never measured

Every number in this document is computed by [`scripts/blind_test.py`](../scripts/blind_test.py)
and stored in [`data/blind-test-2026-07-29.json`](../data/blind-test-2026-07-29.json)
(CSV mirror alongside). Nothing here is estimated. n is stated everywhere,
and it is small everywhere — read the confidence intervals, not just the rates.

## Headline results

Blind forced-choice: judges see genuine samples of one author, then pairs in
which one passage is his and one is machine-made, and must pick his. Chance
is 50%. "Picked original" means the machine version was identifiable.

| Condition | What the machine text is | All seats (n) | Control-passing seats (n) | Wilson 95% | p vs chance |
|---|---|---|---|---|---|
| E2 cold | his prose through `blader/humanizer` v2.9.1 | 62.2% (45) | **83.3%** (30) | 66.4–92.7 | 0.0003 |
| E2 calibrated | same, with writing sample supplied | 51.1% (45) | **76.7%** (30) | 59.1–88.2 | 0.005 |
| E3 baseline | bare model drafts on his topics | 66.7% (24) | **100%** (16) | 80.6–100 | 0.00003 |
| E3 additive | drafted by `leftist-political-theology` | 66.7% (24) | **100%** (16) | 80.6–100 | 0.00003 |
| E3 subtractive | drafted under `avoid-ai-writing` v3.19.0 | 66.7% (24) | **100%** (16) | 80.6–100 | 0.00003 |
| E3 pipeline | additive output edited by subtractive | 66.7% (24) | **100%** (16) | 80.6–100 | 0.00003 |

Blind AI-tell rating (0 = certainly human, 10 = certainly machine; two seats,
every passage rated blind and shuffled):

| Passage kind | mean | sd | n |
|---|---|---|---|
| Genuine paragraphs | **1.79** | 1.46 | 48 |
| E2 calibrated output | 1.90 | 1.01 | 30 |
| E2 cold output | 2.80 | 2.15 | 30 |
| E3 baseline | 5.38 | 3.08 | 16 |
| E3 subtractive | 5.38 | 2.60 | 16 |
| E3 pipeline | 6.50 | 2.06 | 16 |
| E3 additive | **6.88** | 2.52 | 16 |

Three sentences of summary. **The three declined `blader/humanizer` issues
were right in direction**: running genuine prose through the humanizer
produces text that qualified blind judges identify as not-the-author's 83% of
the time, and the maintainer's defense — voice calibration — reduces that
only to 77%, still far above chance. **No composition of skills produced
passable voice**: every drafting arm, including the additive person-skill and
the additive→subtractive pipeline, was identified 16/16 by qualified judges,
and the additive skill made text score *more* machine-like on tells (6.88)
than a bare model given one sentence of biography (5.38). **The failure is
directional, not incremental**: the model writes a heightened, aphoristic
version of the author; the author's actual signature is plainness, citation
mechanics, and imperfections — and both skill families operate on exactly the
wrong axis for that.

**Two limits govern how far the E3 half of that travels, and they are threats
1 and 2 below — read them before quoting any E3 number.** First, every E3 arm
scored *identically* at 16/16, the no-skill baseline included, so on the
authorship axis the test is at ceiling and **cannot rank the arms**; it shows
that nothing cleared a severe bar, not that any skill underperformed doing
nothing. Only the tell axis separates them. Second, the E3 generator was
**sonnet**, while the usage that prompted this test ran on opus — so E3
answers a question about a model configuration nobody was defending, and the
additive result in particular should be held loosely until it is re-run with
an opus generator. E2 carries neither limit: it treats genuine human
paragraphs, and the humanizer's edits are the treatment.

## What was measured and why

This repo's own [limitation 6](METHODOLOGY.md#known-limitations) says it
measures whether projects are maintained, never whether output is good.
Three separate users told `blader/humanizer` it damages human-written prose
([#2](https://github.com/blader/humanizer/issues/2),
[#93](https://github.com/blader/humanizer/issues/93),
[#172](https://github.com/blader/humanizer/issues/172)); all three were
declined without measurement, the last on the grounds that voice calibration
already covers the case. And [`VOICE-SKILLS.md`](VOICE-SKILLS.md) argued —
also without measurement — that subtraction cannot produce a voice and an
additive person-skill might. Nobody in the surveyed 68 projects has run the
equivalent of this test. This document runs it on one author with a
documented corpus: Daniel Aguilar's blog and seminary papers (2012–2020).

Two experiments:

- **E2 — the damage test.** 16 held-out genuine paragraphs are run through
  `blader/humanizer` twice: *cold* (as issues #2/#93 describe) and
  *calibrated* (with three register-matched genuine writing samples, as the
  maintainer's decline of #172 prescribes). Blind judges then try to pick
  the genuine version out of each original/output pair.
- **E3 — the composition test.** On 8 fresh topics drawn from other held-out
  paragraphs, four arms draft a new paragraph "as the author": a bare model
  (**baseline**), the person-specific skill (**additive**), a model carrying
  the best-maintained subtractive skill in the survey (**subtractive**), and
  the additive output edited by the subtractive skill (**pipeline**). Each
  arm's output is paired against the genuine paragraph on the same topic.
  The additive arm alone answers the older E1 question — can the
  person-skill reproduce his voice.

Both axes matter and they pull apart by design: forced-choice authorship
(can you tell it isn't him?) and tell-density (does it read as machine
text?). A tool can win one and lose the other; that trade is the thing the
field's issue-tracker arguments keep circling without numbers.

## Selection rule

The held-out set was drawn by a documented, seeded procedure
(`blind_test.py select`, seed 20260729), not by taste. From the corpus
extraction (49 blog posts, 61 academic files), candidate files passed
register rules (published blog posts minus reblog/excerpt titles; Union
papers bearing his name minus notes, feedback, and duplicate copies), then
932 candidate paragraphs were screened: 80–220 words; not quote-led or
quote-heavy (≤25% quoted characters); no URLs; sentence-cased and
sentence-terminated; ≤30% capitals. 781 were excluded (658 on length alone),
leaving 151 eligible (70 blog, 81 academic), which a seeded shuffle assigned
to disjoint sets: 16 E2 test, 8 E3 topics, 6 judge-reference, 6 calibration.

Four screens deserve emphasis, because a skeptical reviewer will look for
exactly these holes:

1. **Skill-corpus leakage.** The person-skill ships a reference file quoting
   the author verbatim. Any paragraph sharing a 15-gram with that file was
   excluded from every set (22 paragraphs) — a passage the skill has
   memorized cannot serve as a held-out item, and post-generation an 8-gram
   audit confirmed no arm reproduced its target (the only overlap found was
   a Marx quotation both author and machines cite). The additive arm's tool
   calls were also logged: it read only the skill's own reference files.
2. **Republication dedupe.** Several works exist twice in the corpus — Union
   papers republished on the blog, posts archived twice. Known groups are
   collapsed to one work for assignment (a work serves one set only), and a
   three-metric near-duplicate check (5-gram Jaccard, containment, and
   word-level similarity, the last added after Jaccard alone missed two
   drafts of the same intro) runs across everything selected.
3. **Sensitivity exclusions.** His corpus contains raw autobiography.
   A regex screen (6 paragraphs) plus recorded manual exclusions (28
   paragraphs across 6 files, reasons in
   [`data/blind-test-manual-exclusions.json`](../data/blind-test-manual-exclusions.json))
   kept the test from centering that material — his testimony essays, a
   named family member's case, and a retold torture testimony were all ruled
   out as rewrite material. **This is also a real limitation**: the held-out
   set deliberately under-samples his most autobiographical writing, and his
   voice is most distinctive exactly where it is most personal. The measured
   rates apply to his expository registers; the test says nothing about
   whether a machine can fake the testimony voice, and that silence is by
   choice, not oversight.
4. **Exclude-only manual review.** The human pass could remove items (with
   recorded reasons) but never insert preferred ones; replacements came from
   the same seeded stream. One authorship exclusion also fell out of review:
   a post summarizing a co-authored study, since sole authorship of its
   prose could not be certified.

## Protocol

| Component | Value |
|---|---|
| Humanizer under test (E2) | `blader/humanizer` SKILL.md v2.9.1, commit `523374d` (2026-07-22), vendored at [`data/humanizer-SKILL-2.9.1.md`](../data/humanizer-SKILL-2.9.1.md) |
| Subtractive skill (E3) | `conorbronsdon/avoid-ai-writing` SKILL.md v3.19.0, commit `22529c2` (fetched 2026-07-29, the day it shipped — the fetched file is the source of truth for its version) |
| Additive skill (E3) | `leftist-political-theology` (user-level install, July 2026 build), invoked via the Skill tool with reference reads logged |
| Generator | `claude` CLI 2.1.220, model sonnet, one call per paragraph |
| Judge seats (axis i) | sonnet, opus, haiku — separate stateless CLI calls, never the generator call |
| Rating seats (axis ii) | sonnet, opus |
| Blinding | A/B position seeded per pair; batches never repeat a source paragraph; judges see 6 genuine reference samples from works disjoint from every pair; all text typography-normalized (curly→straight quotes, ellipses) so glyphs can't carry the answer; em/en dashes left intact because replacing them is a rewriting act, not typography |
| Chance baseline | 50% forced choice |

E2 prompts apply the humanizer SKILL.md verbatim in its own pasted-text mode
(draft → audit → final loop); the final rewrite is extracted by marker. The
raw records keep the full loop, audits included. Two outputs came back
byte-identical to the input (one cold, one calibrated) and are counted as
*unchanged* rather than judged.

## E2 results: the damage is real, small in tokens, and detectable anyway

Mechanically, v2.9.1 is far gentler on human prose than the 2026 issue
reports describe: cold, it changed a median 9.5% of tokens (mean 13.2%, max
33%), and left 5 of 16 paragraphs >95% intact; calibrated, median 7.9%, 7 of
16 nearly untouched, one returned verbatim. Cold removed all 4 em-dashes in
the set; calibrated kept all 4 (the writing sample's em-dashes correctly
overrode the ban, as §14 of the skill says). The skill's own audit step
repeatedly concluded the input was human — *"What makes this obviously AI
generated? Little to nothing. This reads as human"* — and edited anyway,
noting of one em-dash that the rule is applied *"regardless of whether the
source reads as AI-written or not."*

Judges caught it anyway. With all three seats pooled: cold 62.2%
(28/45, CI 47.6–74.9, p=0.14), calibrated 51.1% (23/45, CI 37.0–65.0, p=1.0)
— which alone would read as "calibration works." But one seat failed the
built-in manipulation check (below), and among the two seats that passed,
the picture sharpens: **cold 83.3% (25/30, p=0.0003), calibrated 76.7%
(23/30, p=0.005)**. A median 8–9% token edit is enough for competent judges
to identify which version the author didn't write, at rates far above
chance, with calibration recovering six points, not the case.

What they keyed on is the finding. The humanized version was rarely
identified by AI tells — it was identified by **the absence of his flaws**.
Judges repeatedly located the author in unclosed quotation marks, a comma
between subject and verb ("damnation**,** was to rest"), a "Second,
because…" fragment with no "First," misused semicolons, "in order to,"
repeated source tags ("In the Annals… in his Annals"), the nonstandard
"such as:" — and located the machine in the *repair* of those things: "a
classic light-edit move," "a textbook automatic conciseness edit," "B
silently fixes it," and in one verdict, "a casualness pass typical of
humanizer tools." The real before/after from the Pointergate post:

> **His:** "…officers, however few, who have a standing habit of
> mistreatment and poor judgment when relating to the public… I am
> convinced **that** we can change it…"
>
> **Humanized (cold):** "…officers, however few, who make a habit of
> mistreating the public… and using poor judgment when they do. I am
> convinced we can change it…"

A judge: *"'I am convinced that we can change it' keeps the complementizer;
B drops 'that', which the author almost never does."* The three issue-filers
described this exactly: a real feature of the writing, treated as a defect,
removed. The measured verdict on the maintainer's defense is that
calibration mitigates and does not cover: it made edits smaller and kept the
em-dashes, and the edited version was still picked out three times in four.

On the tell axis, the catastrophe in issue #2 (human text flagged 100% AI
after humanizing) did not reproduce with these raters: genuine 1.79/10, cold
output 2.80, calibrated 1.90. Direction confirmed — humanizing genuine prose
made it read slightly *more* machine-made, never less — but at these
magnitudes the damage is to authorship, not to detector safety.

## E3 results: nothing passed, and the additive skill failed in the more interesting way

Every arm was picked out 16/16 by the qualified seats (CI lower bound 80.6%,
p=0.00003, n=8 pairs × 2 seats per arm). The additive person-skill — the
worked counter-example this repo's own `VOICE-SKILLS.md` builds its argument
on — was exactly as identifiable as a bare model. On tells it was *worse*
than the bare model: additive 6.88 vs baseline 5.38, with the
additive→subtractive pipeline recovering almost nothing (6.50). The
subtractive skill neither helped nor hurt authorship (100% identified either
way) and did not reduce measured tells on its own drafts (5.38, equal to
baseline).

The cue lists explain the mechanism, and it is not the one the skill guards
against. The skill's failure modes section worries about *misattribution* —
wrong facts, wrong periods. What actually gave every arm away is **register
inflation**. Genuine Danny opens a paper with "In this essay, I will
evaluate two opposing scholarly articles…," hedges in first person, cites in
parentheses, repeats himself, and ends a reflection with "My question is how
did…". The machines — all four arms — produced aphorisms ("let belonging
become the leash"), anaphora ("still surviving, still making a way out of no
way"), chiasmus ("Martin bent the arc toward policy; Malcolm bent it toward
selfhood"), and closing epigrams. Judges called these "crafted literary
flourish," "machine-polished rhetoric," "additive-AI hallmarks." One
baseline draft ended in "#StillHuman."

The additive skill scored *worse* than baseline on tells, plausibly because
its corpus file describes his voice in terms of its strongest moments —
autobiography as method, recurring metaphors, movement rhetoric — and a
model given that description writes the highlight reel. A real paragraph of
his is mostly connective, dutiful, citation-laden prose. The skill documents
what makes him distinctive; it does not document how ordinary the median
sentence is, and the model fills the gap with intensity. Meanwhile the
subtractive pattern lists have no entry for "too well written," so the
pipeline sanded off em-dashes and kept the epigrams.

One genuine E3 comparison, from the human-administrable test (Cone's
Christology; genuine first):

> **His:** "Dr. Cone's Christology affirms that Jesus is identified with the
> oppressed black community today (Cone 1986, 31). Today, both prisoners
> affected by the War on Drugs who are struggling to liberate themselves and
> activists who are working to dismantle the system can find hope and
> strength in the Jesus who identifies with their struggle…"
>
> **Additive skill:** "Cone's Christology insists that God in Christ is not
> a neutral spectator but a partisan who becomes the crucified, identical
> with those the state marks disposable… nonperson is not the last word, for
> Christ occupies that cell."

The second is better prose by most editors' lights, deploys his actual
concepts ("nonperson"), and is instantly not him. **You cannot get a voice
by subtraction, and — on this evidence — describing a voice is not yet
sufficient to get it by addition either.** What the judges used, no current
skill of either family models: his plainness, his citation mechanics, and
his errors. The errors are load-bearing.

## The judge-quality problem, handled in the open

The E3 baseline arm doubles as a manipulation check: if a judge cannot beat
chance distinguishing bare-model drafts from genuine prose, it is not a
competent judge of this author. Sonnet and opus passed 8/8 each. **Haiku
scored 0/8 — and 3/62 across all conditions.** That is not noise (random is
~50%); it is systematic inversion: haiku reliably chose the more polished,
machine-made passage as the author's. An inverted discriminator is itself
evidence the pairs are separable, but it cannot be pooled as a judge, so the
supplementary analysis uses only control-passing seats (rule: ≥7/8 on
baseline, exact one-sided p<0.05). Both analyses are reported everywhere;
the pooled-all-seats numbers are the table's left column, and every raw
verdict with its rationale is in the data file. The qualification rule was
applied after seeing the data — stated plainly as such — but the control arm
existed in the design precisely to catch this.

Position bias existed but was mild (54.8% A-choices overall against seeded
50/50 assignment).

## The instrumentation finding: the skill that impressed him was not the skill that ran

While building this test we audited when the person-skill was actually used
([`scripts/skill_usage_audit.py`](../scripts/skill_usage_audit.py), run
2026-07-29): **11 invocations across 11 sessions, earliest 2026-07-19;
its 60KB corpus reference was read in 10 of 11, the field-guide in 1 of 11.**
(An earlier informal audit reported 14 invocations with lower read rates;
the 11/10/1 figures are the script-derived ones. The direction is identical.)
The skill's own SKILL.md expects two reference files read per substantive
answer; in practice the field file is nearly never consulted, and nothing
signals the degradation when a reference is skipped.

The sharper fact: the author's positive impression of "the skill" formed on
a separate long-running writing project whose sessions span 2026-05-24 to
2026-07-18 — entirely before the person-skill's first real invocation on
07-19. The skill that *was* loaded during the writing he liked was
`avoid-ai-writing` — the subtractive one he judged unimpressive in
isolation and whose fork he stopped updating (0 ahead, 51 behind as of this
run). His lived impression inverted the attribution, and nothing in either
skill's UX made that visible. In a field arguing about which skill improves
writing, *nobody can currently tell which skill produced the sentence they
liked* — that is as much an instrumentation gap as an evaluation gap.

## Threats to validity

Stated so a skeptic can aim properly. The first two are the ones that most
limit what E3 can claim, and they were added after the first draft of this
document overstated the E3 result.

1. **E3 was at ceiling, so it cannot rank the arms.** Every arm — including
   the no-skill baseline — was identified 16/16. When all four conditions
   score identically at the maximum, the axis-(i) comparison has **no
   discriminating power**: it does not establish that any skill performed
   worse than using no skill, only that nothing cleared the bar. And the bar
   is severe — indistinguishable from the author's *published* prose, in a
   forced two-way choice, by judges instructed to find the seam. His own
   rough drafts would plausibly lose that comparison against his final
   versions. The only arm-discriminating signal in E3 is axis (ii), the
   AI-tell scores, where additive (6.88) and pipeline (6.50) do separate from
   baseline (5.38). **Any claim that a skill made things worse rests on that
   axis alone.**
2. **The generator was sonnet; the disputed usage was opus.** Every generated
   paragraph came from `claude` CLI with model sonnet. The experience that
   motivated this test — writing the author judged convincingly his own — was
   produced on claude-opus-4-8, with later sessions on claude-opus-5. So E3
   measures *"no skill configuration made **sonnet** write like this
   author,"* which is **not the configuration under dispute.** A stronger
   generator could plausibly clear a bar sonnet could not, and the additive
   arm is the most likely to benefit, since its entire mechanism is
   following a long, dense reference document. Re-running E3 with an opus
   generator is the highest-value follow-up. Until then, **the negative
   result about the person-specific skill should be held loosely.** E2 is
   unaffected: it operates on genuine human paragraphs, and the humanizer's
   edits — not a generator's prose — are the treatment under test.
3. **n is small.** 16 E2 paragraphs, 8 E3 topics, 2–3 seats. The 16/16
   results have a CI floor of 80.6%, not certainty; the E2 rates have
   ±14-point intervals. Nothing here should be quoted without its n.
4. **Judges are Claude models judging Claude output.** Same family as the
   generator; self-recognition could inflate detection, family-style
   blindness could deflate it. The human-administrable version
   ([`BLIND-TEST-HUMAN.md`](BLIND-TEST-HUMAN.md), 12 pairs, answer key
   separate) exists because the author is the only ground truth for his own
   voice; machine seats are a proxy until he takes it.
5. **The haiku exclusion is post-hoc** in implementation (pre-hoc in
   design). Both analyses are published; pooled numbers are weaker and
   still directionally identical.
6. **v2.9.1 is not the version the issues were filed against.** The skill
   gained defensive guidance (a "signs of human writing — preserve these"
   section) after #2/#93. This test measures the *current* skill, so it
   likely understates what 2026-January users experienced; it cannot
   replicate their exact experience.
7. **Register labels are provenance, not style.** Two blog posts are
   republished seminary papers; the work-group rule prevents cross-set
   duplication but "blog" for those items means "posted on the blog."
8. **Topic prompts were authored by the experimenter** from the genuine
   paragraphs. Neutral wording was attempted; an essay-plan topic still
   telegraphs an essay-plan shape. This cuts toward generosity: it makes
   the generated text *more* parallel to the genuine, which should make
   discrimination harder, and it was still 16/16.
9. **The author's blog is public** and may be in pretraining data for every
   model involved, on both sides of each pair symmetrically.
10. **Deliberate under-sampling of autobiographical material** (see
   Selection rule): the measured rates cover his expository registers only.
11. **Verdicts within a judge batch are not independent** (a seat judged up
   to 8 pairs per call); pair-level majorities and per-seat splits are
   reported for that reason. Judge CLI sessions inherited the user's global
   config, which contains no information about condition assignment and is
   identical across arms; judges ran outside this repo so its own thesis
   documents could not leak in.
12. **Generation is stochastic.** One run per cell; a different sample
    would move point estimates. All raw outputs are committed for
    re-judging without re-generation.

## What I would do differently

- **Human judges first.** The machine-seat design was chosen for cost and
  speed; the clean version of this experiment recruits readers who know the
  author's writing and uses the machines only as a floor.
- **A "plain register" arm.** The obvious next hypothesis from the cue
  data: prompt the generator to be *duller* — no aphorisms, no closers,
  keep citations, allow redundancy — and see how far identifiability
  drops. The current data cannot distinguish "voice is hard" from "models
  default to eloquence and nobody told them not to."
- **Error modeling.** Judges used his mechanical slips constantly. A
  person-skill that recorded characteristic error patterns (comma-splices,
  complementizer retention, "such as:") would test whether authenticity
  survives when the flaws are simulated — and would raise its own ethical
  question about forging them.
- **More topics, one seat-hour later.** 8 topics × 2 competent seats hits a
  CI floor of 80% at best; 25 topics would let 16/16-style results speak
  with real precision.
- **Blind the experimenter.** I selected, generated, judged-orchestrated,
  and scored. The seeds, screens, and committed raw data limit the damage,
  but a second person should run the scoring from the raw records.

## Reproducing

```bash
# prerequisites: claude CLI logged in; the corpus extraction dir (read-only);
# the leftist-political-theology user skill installed (E3 additive arm only)
python3 scripts/blind_test.py select     # deterministic; seed in-file
python3 scripts/blind_test.py gen        # 32 calls, E2
python3 scripts/blind_test.py gen-e3     # 32 calls, E3 arms
python3 scripts/blind_test.py judge      # 24 calls, 3 seats
python3 scripts/blind_test.py rate       # 16 calls, 2 seats
python3 scripts/blind_test.py score      # -> data/blind-test-<date>.{json,csv}
python3 scripts/blind_test.py human      # -> docs/BLIND-TEST-HUMAN.md + key
```

Generation is nondeterministic; selection, blinding, and scoring are seeded
and exact. To re-score this run without regenerating anything, the committed
`data/blind-test-raw/*.done` records plus the two blinding maps are
sufficient: `score` reads only those.

**Before this repo is published anywhere:** the blind-test data files quote
the author's *unpublished* seminary papers alongside his public blog. That
was necessary for the test to be auditable and is his material to publish or
not — publication of this repo, and of these files in particular, is his
call to make explicitly (see the repo's standing note that push decisions
need confirmation).
