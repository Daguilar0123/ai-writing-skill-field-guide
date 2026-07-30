# Skill Profiles — how each one actually works

Mechanism detail for the projects worth understanding. Sourced from each
project's README and `SKILL.md` as of 2026-07-29. Pattern counts are the
project's own claim — see limitation 6 in [`METHODOLOGY.md`](METHODOLOGY.md).

Metrics below are from [`../data/snapshot-2026-07-30.json`](../data/snapshot-2026-07-30.json).

---

## conorbronsdon/avoid-ai-writing

**2,683★ · Upkeep A+ (86.6) · v3.19.0 · MIT · 111 commits, 18 in 30d, 6 tags, 0d idle · 247 forks**

**The highest-upkeep English prose skill in this survey**, and the one to install
if you write any of your own prose. Not the most-starred by an order of
magnitude, and that gap is the whole point of this repo.

**Detection — 59 pattern categories** across four dimensions:

| Dimension | Contents |
|---|---|
| Vocabulary | A **112-entry replacement table in three tiers** (see below) |
| Structural | Hashtag stuffing, bare-noun-phrase bullets, hedge-stacked predictions, formatting irregularities |
| AI-tool fingerprints | Unfilled placeholders (`[Your Name]`), citation markup tokens, tracking parameters |
| Conversational register | Wall-of-text paragraphs, recap-flattery openers, sycophancy |

**The tiering is the important design choice.** Tier 1 always flags; Tier 2 flags
only when clustered; Tier 3 only at high density. That is precisely the
tell-density pre-check that `blader/humanizer` #93 requested and had closed
`not_planned` — the guard against mauling text that was already human-written.

**Three modes**, and the second is why this profile leads the file:

- **Rewrite** (default) — returns four sections: flagged issues with quoted text, the rewrite, a change summary, and a second-pass audit.
- **Detect** — flags without editing, grouped P0/P1/P2, documented as useful *"when patterns may be intentional."* This is the light-edit mode `blader/humanizer` #172 asked for and did not get.
- **Edit** — minimal targeted file changes via the Edit tool, returning verification reports rather than full text.

**Scoring:** a zero-dependency Node detector engine implementing 45 category
types and emitting a **deterministic** 0–100 score. Deterministic matters — most
skills here ask a model to estimate its own score.

**Distribution:** ships as a single agent-agnostic `SKILL.md` plus the detector
engine, and *also* as a versioned plugin. Documented for Claude Code, Claude
Cowork, OpenClaw, Cursor (`.mdc`), Hermes, ChatGPT/custom GPTs, Copilot,
Windsurf, Cline.

**Upkeep detail:** 111 commits, a real `CHANGELOG.md`, 6 tags. Recent versions
(v3.4 onward) added structural detection for synonym-substituted LLM output,
AI-tool fingerprint patterns, conversational-register checks, and German/Romanian
adaptations. Pushed the day this snapshot was taken.

**Disclosure:** this survey's author filed [issue #12](https://github.com/conorbronsdon/avoid-ai-writing/issues/12)
on this repo (a Claude Cowork compatibility report; the maintainer documented the
gap and repackaged the skill as a plugin in response). The A+ is script-derived
and reproducible — see the note in the README.

---

## hardikpandya/stop-slop

**14,714★ · Upkeep F (3.8) · MIT · 12 commits, 0 in 30d, 0 tags, 134d idle · 1,048 forks**

**The cautionary tale, and the project v1 of this survey missed entirely.**
Fourth by stars across the whole ecosystem, an English prose skill — a genuine
head-to-head alternative to `blader/humanizer` — and **it has not been touched in
over four months on a total of 12 commits.**

**Mechanism:** a single `SKILL.md` plus reference documents. Rule-based detection
in three categories — banned phrases, structural clichés, sentence-level issues.
Targets throat-clearing openers, business jargon, binary contrasts, rhetorical
setups, passive voice, false agency, wh- sentence starters, em-dash excess.

**Scoring:** a 5-dimension rubric rated 1–10 each — directness, rhythm, trust,
authenticity, density. A combined score below 35/50 triggers revision. Cleaner
and more legible than most, which is part of why it spread.

**Install:** Claude Code as a skill folder, Claude Projects via knowledge upload,
or `SKILL.md` pasted into a system prompt.

**Why it's here:** 14,714 stars and 1,048 forks read as the safest possible
choice. Twelve commits and 134 days of silence are the actual state. Nothing on
the repo page communicates the difference, and it is the clearest single
illustration of why this survey measures upkeep instead of popularity.

---

## blader/humanizer

**32,013★ · Upkeep C+ (54.5) · v2.9.1 · MIT · 43 commits, 2 tags, 7d idle · 2,916 forks**

The default. One `SKILL.md`, plain Markdown, zero dependencies, portable to any
harness that reads skill-style instructions.

**Pattern set — 33, derived from Wikipedia's "Signs of AI writing":**

| Category | Count | Examples |
|---|---:|---|
| Content | 6 | Significance inflation, notability name-dropping, superficial analysis, promotional language, vague attribution, formulaic challenges |
| Language | 7 | AI vocabulary, copula avoidance, negative parallelism, rule of three, synonym cycling, false ranges, passive voice |
| Style | 11 | Em/en dashes, boldface overuse, inline headers, title case, emoji, curly quotes, signposting, manufactured punchlines, aphorisms, conversational openers |
| Communication | 3 | Chatbot artifacts, cutoff disclaimers, sycophantic tone |
| Filler & hedging | 3 | Filler phrases, excessive hedging, generic conclusions |

**Pipeline:** initial rewrite against all 33 → an "obviously AI generated" audit
pass hunting residue → second-pass rewrite → optional voice calibration from
user-supplied writing samples.

**Hard constraint (added in v2.9.0):** rewrites may not invent facts, names,
dates, or citations absent from the source. This is the single most important
line in the file — a humanizer that fabricates to sound natural is worse than
no humanizer.

**Install:** `npx skills add blader/humanizer --global`, or
`/plugin marketplace add blader/humanizer`, or drop `SKILL.md` in place.

**Release history:** 2.0.0 full rewrite on the Wikipedia source · 2.4.0 voice
calibration · 2.8.0 patterns #31–33 · 2.9.0 no-fabrication rule · 2.9.1 current.

**Reading the C+.** Not neglect. 48% sustained cadence, 7 days idle, actively
answering issues. It scores C+ because the Releases component wants ~10 tags and
this project has 2, and because a finished 412-line Markdown file genuinely does
not need weekly commits. The grade measures activity, and low activity is the
correct end state for a small, complete artifact. Its real moat is 2,916 forks
of bug-finding.

---

## devswha/patina

**278★ · Upkeep A+ (95.7) · v6.3.2 · MIT · 943 commits, 307 in 30d, 13 tags, 0d idle**

The most-improved project in the ecosystem by a wide margin, and the only one
treating humanization as a measurement problem rather than a prompt.

**Scope:** Korean, English, Chinese, Japanese. **184 patterns** (37
rewrite-capable + 9 score-only, per language), matched deterministically rather
than statistically.

**Pipeline:** semantic anchor extraction (claims, polarity, causation, numbers)
→ stylometry + AI-lexicon scan → pattern-guided rewrite → self-audit against
meaning-preservation-score and fidelity floors. On semantic drift, changes are
retried or discarded. Emits a 0–100 AI-likeness score.

**Published calibration** — rare enough to be worth quoting:
67.3% editing-hotspot catch rate [63.5–71.0%] across GPT-5.5, Claude Sonnet 4.6
and Gemini 2.5 Pro (n=600), against **16.0% false positives [11.6–21.7%]** on
human controls. Publishing your own false-positive rate is the strongest
credibility signal in this whole survey.

**Not a Markdown skill.** Ships `docs/API.md`, a playground, scored JSONL
artifacts, benchmark manifests. Explicitly states it is *not* a black-box
paraphraser, authorship detector, or detector-bypass tool.

---

## harshaneel/humanize

**305★ · Upkeep C (37.1) · MIT · 24 commits, 0 tags, 19d idle**

The research-grounded pair. Two skills, both static rule-based `SKILL.md` files
with no runtime dependencies and no detector-in-the-loop calls.

- **`humanize`** — rewrites via nine levers.
- **`ai-check`** — forensic scorer returning Human / Likely Human / Uncertain /
  Likely AI / AI, with evidence citations, a confidence level, and an estimated
  fraction of AI-edited content.

**The nine levers:** perplexity injection · burstiness enforcement · hedge
surgery · structural flattening · specificity insertion · voice and register ·
discourse coherence · punctuation normalization · **RLHF voice stripping**.

**The thesis is lever 9.** The project argues that 2025–2026 detection catches
*instruction-tuning artifacts* rather than statistical LLM signatures — so
stripping RLHF register matters more than the classic perplexity-and-burstiness
framing.

**Measured, and honestly scoped:** internal `ai-check` mean 5.24/27 across 25
registers (6 Human, 19 Likely Human, 0 worse). External Binoculars
cross-perplexity mean 0.9928 against a 0.854 human threshold, 25/25 on the human
side. Then states the limit outright: **defeats perplexity-based detectors
(ZeroGPT, Binoculars), does not defeat learned classifiers (GPTZero, Grammarly)
that read RLHF fingerprints in model weights.**

Ships a real CI benchmark harness (`.github/benchmark/`). The C grade reflects
22% sustained cadence and 19 days idle — good thinking, thin maintenance.

---

## Aboudjem/humanizer-skill

**137★ · Upkeep C (43.1) · v0.1.0 · MIT · 46 commits, 17 in 30d, 1 tag, 14d idle**

Best scoring and voice ergonomics of the Markdown-only skills.

**53 patterns in five tiers**, notably an **emerging & forensic** band (P31–53)
covering elegant variation, unicode obfuscation, and reasoning-chain artifacts —
tells that postdate most other pattern sets.

**Five voice profiles** that adjust rhythm and structure rather than swapping
vocabulary: `casual` (contractions, fragments, personal pronouns) ·
`professional` (dry, concrete, selective contractions) · `technical` (exact
terminology, plain language) · `warm` (patient, short paragraphs, collective
pronouns) · `blunt` (short sentences, active voice, minimal hedging).

**0–100 AI-tell score** on pattern density; documented example drops 84 → 12.

**Extras:** optional offline Node CLI for metrics, a GitHub Action for docs
gates with threshold enforcement, 70+ editors via the skills protocol,
bilingual pattern references, a real `CHANGELOG.md`. Zero dependencies, fully
offline, no telemetry.

---

## NulightJens/humanizer-stack

**144★ · Upkeep A (76.0) — `confidence: low`, 6 days old · 4 commits**

Newest idea in the survey and the best-argued. Two passes:

**Pass 1 — surface:** vocabulary, punctuation, phrasing. Inflated symbolism,
promotional language, em-dash overuse, AI word choice.

**Pass 2 — structural:** six discourse-level audits, with human/AI baselines —
theme explicitness (AI states lessons 77% vs. humans 52%) · structural tidiness
(AI resolves everything; humans leave threads open) · emotion expression (AI
shows via body 81% vs. humans naming feelings 38%) · reference specificity
(humans cite real things 47% vs. AI's vague allusions 24%) · reader engagement
acknowledgment · shape convergence across pieces.

**The argument:** grounded in StoryScope (Russell et al., 2026), which found
professional surface-level rewriting dropped detection by only **1.6 points**,
while discourse-only features reached **93.2% F1** with no style analysis at
all. If that holds, every word-level humanizer here is working the wrong layer.

Treat the A as provisional — six days and four commits is not a track record.

---

## MohamedAbdallah-14/unslop

**86★ · Upkeep B (64.8) · MIT · 67 commits, 0 in 30d, 15 tags, 30d idle**

The most honest project in the survey.

**Strips:** sycophancy openers ("Great question!") · stock vocabulary (delve,
tapestry, embark, realm, pivotal) · hedging stacks · transition tics
(Furthermore, Moreover) · em-dash pileups (>2/paragraph) · significance
inflation. Plus curly quotes, cutoff disclaimers, title-case headings, bullet
stacks.

**Five passes**, core is a **deterministic regex pass with no API calls**: (1)
lexical substitution → (2) structural burstiness, splitting flat 20+ word
sentences at natural boundaries → (3) optional detector feedback with an
escalation ladder → (4) stylometry voice-match profile → (5) contraction
injection and filler removal.

**Preservation guarantee:** code blocks, URLs, headings, YAML frontmatter and
tables pass through byte-identical; deterministic mode **fails the run** on
drift. 333 unit tests.

**Measured:** 92.1% AI-ism reduction on a 9-fixture suite; 21/21 blind LLM-judge
comparisons favored its rewrites. **And then:** deterministic mode moves TMR
detector scores by only 0.0–0.2 percentage points, and the README says outright
that cross-model paraphrase (GPT→Claude→Gemini) is the strongest lever — which
it documents but cannot itself execute.

A design detail worth stealing: voice profiles store **only numeric metrics**
(sentence-length CV, contraction rate), never free text, specifically to avoid
compounding flattery across sessions.

---

## AIScientists-Dev/academic-humanizer

**711★ · Upkeep C+ (46.2) · v0.3.2 · 14 commits, 0 tags, 26d idle**

Plain Markdown skill for AI-drafted papers and grant proposals.

**Six layers:** general AI-tell catalog · academic-specific tells (jargon abuse,
inflated hedging) · scholarly convention preservation · **claim-to-evidence
matching** · voice/venue calibration against the author's prior work ·
funding-proposal mode (NSF/NIH structure, first-page primacy for reviewers).

**The distinctive layer is claim-to-evidence matching:** it calibrates verb
strength to what the data actually supports — "prove" becomes "show
empirically," vague magnitudes become attributed ranges.

**Preservation:** "doesn't change a number or a reference." Keeps evidence-tied
hedging, keeps passive voice where convention wants it, keeps author pronouns,
leaves all citations untouched. Kills "In recent years," "paves the way," and
generic intensifiers. No formal score — audit-then-rewrite with human final
approval.

---

## Localized forks

Same core idea, different language. Several have far better upkeep than the
English leaders — `humanizer-de` is the second-most-improved project in the
entire survey.

| Repo | ★ | Upkeep | Notes |
|---|---:|---|---|
| [marmbiz/humanizer-de](https://github.com/marmbiz/humanizer-de) | 71 | **A+ (88.9)** | German, 72 patterns, v5.10.1, **167 commits in 30d**, 19 tags |
| [ksanyok/TextHumanize](https://github.com/ksanyok/TextHumanize) | 71 | **A (81.6)** | 25 languages, offline, zero deps, **30 tags** |
| [Vladimir-Human/humanizer-ru](https://github.com/Vladimir-Human/humanizer-ru) | 85 | **A (81.0)** | Russian, 37 patterns + 38 regex markers, 26 tags |
| [Raymondhou0917/speak-human-tw](https://github.com/Raymondhou0917/speak-human-tw) | 720 | A (82.0) ⚠ | Traditional Chinese, 38 patterns, also corrects mainland usage. 21 days old |
| [LifelongLazyLearner/qu-ai-wei](https://github.com/LifelongLazyLearner/qu-ai-wei) | 327 | B+ (74.8) | Simplified Chinese, **25 tags** |
| [smixs/humanizer-ru](https://github.com/smixs/humanizer-ru) | 115 | C (36.8) | Russian, 37 signs, multi-harness |
| [longhang2004/vietnamese-humanizer](https://github.com/longhang2004/vietnamese-humanizer) | 40 | A+ (91.3) ⚠ | Vietnamese. 9 days old — provisional |
| [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) | **14,155** | **F (2.0)** | Frozen port of blader v1. **191 days idle.** Do not install |

⚠ = `confidence: low`, under 30 days old.

## Domain variants

| Repo | ★ | Upkeep | Target |
|---|---:|---|---|
| [LearnPrompt/humanize-ppt](https://github.com/LearnPrompt/humanize-ppt) | 837 | **A+ (89.9)** | Presentations — AST-based outline director, 13 tags |
| [LeonardNJU/code-humanizer](https://github.com/LeonardNJU/code-humanizer) | 39 | A (80.0) ⚠ | **Code** — duplicated helpers, try-import fallbacks, AI code slop |
| [matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) | 152 | D (34.2) | Academic medical papers |
| [stephenlzc/humanize-mba-text-skill](https://github.com/stephenlzc/humanize-mba-text-skill) | 35 | D (25.7) | Chinese MBA theses |
| [redbaronyyyyy-eng/humanizer-zh-academic](https://github.com/redbaronyyyyy-eng/humanizer-zh-academic) | 229 | **F (1.9)** | Chinese academic — 155 days idle |

## Not skills

Ranked high by stars, but you cannot install these as agent skills. Category
error to compare them directly.

| Repo | ★ | Upkeep | What it really is |
|---|---:|---|---|
| [lynote-ai/humanize-text](https://github.com/lynote-ai/humanize-text) | 1,539 | B (63.4) | Python toolkit. Documents 4 methodologies — translation chaining, multi-turn rewriting, detection-guided feedback, mixed-engine translation. v1.5.1 pipeline chains two LLM rewrites through cross-engine translation. `pip install`, CLI / n8n / FastAPI. Needs API keys |
| [anasu1/text-humanizer](https://github.com/anasu1/text-humanizer) | 493 | C+ (49.4) | Standalone app |
| [DadaNanjesha/AI-Text-Humanizer-App](https://github.com/DadaNanjesha/AI-Text-Humanizer-App) | 413 | **F (4.9)** | App. **260 days idle** |
| [rudra496/StealthHumanizer](https://github.com/rudra496/StealthHumanizer) | 79 | A (84.2) | 400 commits, 16+ languages. Markets detector bypass — see the caveat in the README |
| [Anbeeld/WRITING.md](https://github.com/Anbeeld/WRITING.md) | 334 | B (61.8) | A rules file, not a skill. Genre-aware, self-auditing workflow, 10 tags |
