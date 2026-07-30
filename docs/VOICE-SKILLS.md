# Subtractive vs. additive: two ways to build a writing skill

Every skill surveyed in this repo is **subtractive**. It enumerates what to
remove — 33 patterns, 53 patterns, 59 categories, a 112-entry banned-word table —
and defines success as the absence of tells. The target is *not obviously
machine-written*.

There is another architecture, and this repo has a worked example of it: a
**person-specific** writing skill that enumerates what to *reproduce*. Its
target is not "sounds human." Its target is one named writer.

The comparison matters because subtraction has a ceiling that no amount of
pattern-counting raises.

## The case study

`leftist-political-theology` — an agent skill built July 2026 in Claude Desktop,
later versioned in [`make-my-ai-better`](https://github.com/Daguilar0123).
Not a humanizer. An expert-domain agent whose secondary function is drafting in
one author's voice.

| | Subtractive humanizers | This skill |
|---|---|---|
| Unit of knowledge | Patterns to avoid | A 60 KB corpus reference with verbatim quotes |
| Voice source | Optional user-supplied sample | Structured ground truth: catalog of every work, documented positions, influences, ten live tensions |
| Success condition | Tells absent | Attributions checkable against the record |
| Failure mode guarded | AI register | **Misattribution** |
| Time model | None | **Periodized** — "say which Danny is speaking" |

It carries instructions no surveyed humanizer has: *"Ground attributions in the
documented record… When extending his thought to something he never wrote about,
say so explicitly."* And a list of known **over-attribution traps** — places where
a plausible inference would be false.

## Four convergences, arrived at independently

The skill was built without reference to any repo in this survey. It nonetheless
lands on four ideas the field also reached, and in two cases reached them first
or went further.

### 1. The no-fabrication rule

**Field:** `blader/humanizer` #187 (2026-07-21) documented the skill's own
examples inventing a 2024 *New York Times* interview and a 2019 Chinese Academy
of Sciences survey. Fixed 19 hours later in v2.9.0, whose headline change was a
no-fabrication rule. Ankit Vora's independent test found the same defect.

**Here:** the skill's Boundaries section reads *"Don't fabricate positions,
quotes, essays, or URLs — in a field this citation-conscious, one invented
reference destroys trust. Verify or mark as unverified."*

Same conclusion, same week, no contact. Worth noting *why* it converges: both are
writing skills, and a specific citation always reads better than a vague one, so
any model optimizing for prose quality will invent one. The rule is not
domain-specific insight; it is the necessary guard on the whole category.

### 2. Voice calibration, taken considerably further

**Field:** `blader/humanizer` v2.4.0 added voice calibration — paste a writing
sample, the skill matches your style. It is optional and off by default. Three
users ([#2](https://github.com/blader/humanizer/issues/2),
[#93](https://github.com/blader/humanizer/issues/93),
[#172](https://github.com/blader/humanizer/issues/172)) filed reports over six
months that without it the skill strips voice from human-written prose; all three
were declined on the grounds that calibration covers the case.

**Here:** calibration is not a pasted sample but a **curated reference document** —
biography, phase-by-phase trajectory, catalog of works, verbatim positional
quotes, recurring metaphors with their biographical sources, two registers
distinguished, and the unresolved tensions named as features rather than smoothed
away.

The difference is between *a sample* and *a model*. A sample shows surface
texture. This encodes structure: the signature dialectical move (stage two
authorities in tension, then a constructive third), the borrowed-frame titling,
the preemptive concession, the habit of routing argument through lived
experience.

### 3. Density-of-evidence tiering

**Field:** `conorbronsdon/avoid-ai-writing` tiers its vocabulary table — Tier 1
always flags, Tier 2 only when clustered, Tier 3 only at high density — and ships
a detect-only mode premised on patterns sometimes being intentional. This is the
feature `blader/humanizer` declined three times.

**Here:** the same instinct as an interpretive rule rather than a threshold —
periodize before attributing, surface tensions instead of resolving them, and
never generalize a single instance into a pattern. Which leads to the finding
below.

### 4. Publishing your own error rate

**Field:** `devswha/patina` publishes a 16.0% false-positive rate on human
controls. `unslop` reports its detector movement as 0.0–0.2pp. Both gain
credibility by quantifying their limits.

**Here:** the corpus file carries an explicit over-attribution trap list, naming
Palestine as the largest — *solidarity linkage is documented; a developed written
position is not.* That is the same move in qualitative form: a published list of
the places this tool will be confidently wrong.

## The contribution the field does not have

On 2026-07-29, three commits landed in ten minutes:

```
19:20  98cc007  Retire the [one-time] sign-off everywhere
19:26  e55c190  Correct a fabricated voice pattern: Danny has no recurring sign-off
19:30  f28ae92  Correct the sign-off guidance again: archive counts are not practice
```

(The retired phrase is elided here: it appeared in exactly one post, and that
post has since been withdrawn from publication by the author. Naming the phrase
would identify it. Nothing in the argument below depends on the wording.)

The sequence is the interesting artifact.

**The original defect.** The corpus described "movement sign-offs" as a feature of
the blog voice. Checked against the full WordPress export, the two candidate
phrases each appeared **exactly once** — 2013 and 2014, each tied to its occasion.
As `e55c190` puts it: *"Two single occurrences had been generalized into a
signature he never chose."*

That is a fabricated voice pattern. Not an invented fact — an invented *habit*,
extrapolated from real evidence that was too thin to support it. It is a subtler
failure than blader #187, and more dangerous, because every input was genuine.

**The over-correction.** Fixing it introduced the opposite error. `f28ae92`:
*"The previous fix over-corrected. It read 'appears once in the blog export' as
'used exactly once,' inferring absence of practice from an archive that contains
his blog and papers but not his emails."* One phrase is in live use; the archive
simply does not cover the medium where it lives.

**The resolution.** The guidance now carries both facts with their provenance: the
blog archive shows each closing once; one is a live phrase per the author
(July 2026) and may close a draft when the occasion fits; the other was never
adopted and stays out. Endings match the occasion rather than defaulting.

### Why this is a real finding

**Absence of evidence in a partial archive is not evidence of absence — and a
single occurrence is not a pattern.**

No skill in this survey has a guard for this. All 68 treat detection as: observe
the pattern, act on the pattern. None asks whether the corpus it observed was
complete enough to support the inference, or whether one instance justifies a
rule.

And this is precisely the mechanism behind the complaints the field cannot
resolve. When `blader/humanizer` #146 reported over-correction into staccato
fragments, and #2 reported human prose scoring *worse* after treatment, those
users were describing this exact error: **a real feature of writing, observed in
thin evidence, generalized into a tell and then removed.** The field has the
symptom logged in its issue trackers, declined, four times. The guard exists
here, written independently, in response to the same failure hitting one author's
own voice.

The generalizable rule: *distinguish what the archive shows from what the person
does, and attribute each claim to its source with a date.*

## The gap, closed — against this skill

An earlier version of this section said the skill had never been evaluated and
described the experiment that would do it: a held-out set of the author's own
paragraphs, a blind forced-choice test between real and generated, a recorded
hit rate. That experiment has now been run
([`BLIND-TEST.md`](BLIND-TEST.md), 2026-07-29), and **the skill did not pass
it.**

On 8 held-out topics, blind judges that passed a competence control picked the
genuine paragraph over the skill's draft **16 of 16 times** (Wilson 95% floor
80.6%; chance 50%). On a blinded 0–10 AI-tell rating the skill's drafts scored
**6.88 — worse than a bare model given one sentence of biography (5.38)** —
and running its output through the best-maintained subtractive skill recovered
almost nothing (6.50). Genuine paragraphs scored 1.79.

The failure mode is instructive and is not the one the skill guards against.
Its Boundaries worry about *misattribution*; what gave every draft away was
**register inflation**. The corpus file documents the voice by its strongest
moments — autobiography as method, recurring metaphors, the dialectical
third-way move — and a model handed that description writes the highlight
reel: aphorisms, anaphora, closing epigrams. Judges called it "crafted
literary flourish" and "machine-polished rhetoric." The genuine paragraphs
they preferred open with "In this essay, I will evaluate two opposing
scholarly articles," hedge in first person, cite in parentheses, repeat
themselves, and keep their comma splices. A voice model that records what is
*distinctive* while omitting how *ordinary* the median sentence is describes a
different writer — one the model is happy to become. And the judges leaned
hard on preserved imperfections: the errors are load-bearing, and no skill in
either family models them.

n is 8 topics and the judges are models, not people; the full design,
supplementary analyses, and the author-administrable version are in
[`BLIND-TEST.md`](BLIND-TEST.md). But as of this measurement, the additive
architecture is an argument, not a result.

## Why subtraction has a ceiling

Vora's stress test of `blader/humanizer` found that generic AI phrasing was
replaced by a recognizable **humanizer voice** — fragments, short paragraphs,
staccato rhythm. A new fingerprint, not the absence of one.

That is not a bug in the pattern list. It is structural. A subtractive skill has
no target, only a region to avoid; when you remove the machine register and
nothing specifies what should stand in its place, the model supplies a default,
and the default is the same for everyone using it. Strip 33 patterns from 10,000
drafts and you converge on one voice — just not anyone's in particular.

An additive skill has somewhere to land. That is the whole argument:

> **You cannot get a voice by subtraction. Removing what is not yours does not
> leave what is.**

The blind test bears out the first half and withholds the second. Measured:
the subtractive arm's drafts were identified 16/16 and showed no tell
reduction over baseline (5.38 vs 5.38) — subtraction demonstrably supplies no
voice. But the additive arm was *also* identified 16/16, with worse tells
than baseline. Having somewhere to land is necessary and, as implemented, not
sufficient: the landing zone was described by its peaks, and the model landed
on the peaks. The version of the claim that survives measurement is
narrower — **you cannot get a voice by subtraction, and you do not get one by
describing its highlights either.**

The practical implication for anyone choosing a tool: use a subtractive
humanizer on text a model drafted, where there is no voice to protect and
"generic but not obviously AI" is a genuine improvement. Do not use one on prose
you wrote, where there is a voice and the tool cannot tell the difference between
your habits and its pattern list. The three declined issues in blader's tracker
are what that mistake looks like in practice — measured, in
[`BLIND-TEST.md`](BLIND-TEST.md), at 77–83% identifiability against a 50%
floor, with the maintainer's calibration defense mitigating but not covering
the case.
