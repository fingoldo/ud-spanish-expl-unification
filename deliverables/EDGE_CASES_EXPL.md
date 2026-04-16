# Open questions — Spanish `expl` subtype classification

These require maintainer / linguist judgement and are flagged so they don't
get silently swept into an automated patch.

## 1. Non-finite pass/impers (AnCora train: 419 `expl:pass` without `nsubj`)

23% of gold `expl:pass` in AnCora train sit under participle, infinitive, or
auxiliary-chain heads and therefore have no `nsubj` sibling at the local
tree level. Structural R-PASS misses them. Example (from
`expl_candidates.tsv`): `3LB-CAST-104_c-2-s2` token 24, `se` under
participle `determinado`.

**Open question:** should GSD migration rules walk up `aux`/`xcomp` chains
to find the effective subject, or should treebank maintainers tag these by
hand? Current heuristic returns `expl:pv` for them, which is wrong.

## 2. `se` + `ccomp`/`xcomp` (boundary between `expl:impers` and `expl:pass`)

*Se considera que…*, *se trata de…*: 20 gold `expl:impers` tokens in AnCora
train carry an `nsubj` sibling anyway, and 223 gold `expl:pass` tokens are
predicted `expl:impers` by R-IMPERS. These are the classic
Spanish-grammar grey zone (*se vende casas* vs *se vende la casa*) and the
two treebanks may not agree internally on where the line falls. Sampling
both would be useful before a migration pass.

## 3. PUD has 120 `expl:pass` and almost no `expl:pv`

This is very different from both GSD and AnCora. PUD is the test-only
parallel treebank, so it is small (n=1 000 sentences), but the distribution
suggests a distinct annotation convention. If the GSD/AnCora unification
goes ahead, PUD should be checked for consistency too — otherwise the three
Spanish treebanks remain internally divergent.

## 4. Alternative readings

### 4.1 Inherent-pv lexicon cutoff

`pv_head_lemmas.tsv` ranks 454 lemmas; top-150 covers 83%. "150" is a
reading-convenience cutoff, not a principled threshold. A stricter 50-lemma
cutoff covers 60% with higher per-lemma precision; a 300-lemma cutoff
covers 94% with more noise. The choice is a precision/recall tradeoff the
maintainer owns.

### 4.2 R-PASS restricted to finite heads

The rule excludes participles/infinitives; a looser version that walks
`aux`/`xcomp` chains would catch the 419 non-finite `expl:pass` (§1 above)
but at unknown precision cost. Not quantified in this bundle.

## 5. Stanza `default_accurate` ES — dev-branch manifest gap

Noted in `data/SOURCES.md`: the dev branch of `stanfordnlp/stanza-resources`
(`resources_1.2.0.json`) does not define a `default_accurate` package for
Spanish; it points all processors to `ancora`-trained components only.
Whichever resource file the current Stanza release ships with must come
from a different branch. Not a linguistic question, but worth flagging
because it affects which model Stanza users actually load.
