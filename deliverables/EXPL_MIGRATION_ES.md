# GSD → AnCora migration spec for `expl*` (Spanish)

_All counts are from UD dev branch, 2026-04-15 (see METHODOLOGY.md).
Numbers come directly from `data/expl_audit/expl_counts.tsv` and
`expl_candidates.tsv` — no estimation._

## 1. Current distribution

| Deprel | GSD train | GSD dev | GSD test | AnCora train | AnCora dev | AnCora test | PUD test |
|---|--:|--:|--:|--:|--:|--:|--:|
| `expl:pv` | 4716 | 475 | 144 | 2555 | 334 | 323 | 3 |
| `expl:pass` | 8 | 1 | 1 | 1831 | 195 | 207 | 120 |
| `expl:impers` | 0 | 0 | 0 | 303 | 18 | 35 | 0 |
| `expl` (plain) | 9 | 1 | 0 | 244 | 26 | 24 | 1 |

**The gap.** GSD collapses 4 categories into 1 (`expl:pv`). Most of the
3 000 non-pv AnCora tokens (1 831 `expl:pass`, 303 `expl:impers`, 244 plain
`expl`) are currently hidden inside GSD's 4 716 `expl:pv`. PUD already uses
`expl:pass` heavily (120) but has no `expl:impers` or dative `expl`.

## 2. Discriminator rules (structural only)

The following rules apply to a `se` clitic with deprel under `expl*` and its
verbal head. **They are structural discriminators only**; see §4 for the
lexical augmentation that is genuinely required to reach high precision.

### R-PASS — passive `se`
**Trigger:** head is a VERB with an `nsubj`/`nsubj:pass` child, no `obj` or
`iobj` child, and no `ccomp`/`xcomp` child that `se` semantically attaches
to.

**AnCora validation** (from `audit_rules_verify.py` confusion matrix, train
split):
- 1 412 of 1 831 gold `expl:pass` tokens (77%) have an `nsubj` sibling.
- 419 gold `expl:pass` (23%) do NOT — these are mostly non-finite heads
  (participles, infinitives in `aux`/`xcomp` chains).

**False positive warning:** 1 521 gold `expl:pv` tokens also have an `nsubj`
sibling (inherently reflexive verbs like *quedarse*, *llamarse* always take
a subject). Structural `nsubj`-presence alone cannot separate pass from pv.

### R-IMPERS — impersonal `se`
**Trigger:** head is a finite 3sg verb (`Number=Sing|Person=3|VerbForm=Fin`)
with NO `nsubj` child; head typically has `ccomp`/`xcomp`/`obl`/`obl:arg`
sibling instead (*se trata de…*, *se dice que…*).

**AnCora validation:**
- 283 of 303 gold `expl:impers` (93%) have no `nsubj` sibling.
- 20 gold `expl:impers` do have an `nsubj` (annotation edge cases).

**False positive warning:** 1 296 GSD `expl:pv` tokens with `se` also have
no `nsubj` and a 3sg finite head — many are pronominal verbs used
intransitively (*se fue*, *se quedó callado*). Again, structure alone is
insufficient.

### R-EXPL-DATIVE — dative experiencer `expl`
**Trigger:** clitic is `le`/`les` and its head has a sibling whose deprel is
`iobj`, `obl`, `obl:arg`, or `dislocated` and whose subtree contains a
`case` child with `form = "a"`. (i.e. the clitic doubles an overt
*a + NP*.)

**AnCora validation:**
- 209 of 244 gold plain `expl` tokens (86%) match this doubling signal.
- 35 gold `expl` do NOT — reviewing the TSV, these are dislocated-topic
  constructions where the *a + NP* is attached to a different clause
  boundary than expected by the heuristic.
- 36 gold `obl:arg` FALSELY match (the *a + NP* is the only argument, no
  doubling) — precision 209 / (209 + 36) = 85%.

This is the only rule of the three that reproduces AnCora convention well
from tree structure alone. **GSD currently has 215 `le`/`les` tokens that
match this trigger but carry `obl:arg`** (train 192, dev 15, test 8) — these
are the primary migration target. See D3 `LE_LES_AUDIT_ES.md`.

### R-PV — default
**Trigger:** any other `se`, `me`, `te`, `nos`, `os` under `expl*`.

## 3. Proposed GSD patch scope

Per treebank totals (only tokens matching a structural trigger):

| Rule | Would re-label from GSD `expl:pv`/`obl:arg` → | Count |
|---|---|--:|
| R-EXPL-DATIVE | `le`/`les` obl:arg → `expl` | 215 |
| R-PASS (high-confidence subset: `nsubj` sibling, no `obj`/`iobj`/`ccomp`, head is finite) | GSD `expl:pv` → `expl:pass` | see §4 caveat |
| R-IMPERS (high-confidence subset: no `nsubj`, 3sg fin, `ccomp`/`xcomp` sibling) | GSD `expl:pv` → `expl:impers` | see §4 caveat |

The pass/impers counts are deliberately not quoted as a single GSD-wide
total because the rules over-generate (see §2 false-positive warnings). A
honest migration pass must combine structural triggers with a verb-lexicon
filter before any relabel (§4).

## 4. Why structure alone is not enough (for `se`)

The confusion matrix on AnCora gold (`audit_rules_verify.py` output) makes
this explicit. Applied naively to AnCora, the structural R-PASS rule
predicts `expl:pass` for 2 951 tokens, of which only 1 410 are gold
`expl:pass` — precision 48%. The rule cannot tell *se calcula* (passive)
from *se quedó* (pv) without knowing the verb's lexical class.

**What would help:** a lexicon of inherent pronominal verbs (*quedarse,
arrepentirse, quejarse, irse, sentirse, acordarse, darse cuenta, …*).
AnCora's own annotations are the best source — the 2 555 `expl:pv` tokens
in AnCora train are spread across 454 head lemmas, of which the top 150
cover 83 % (2 120 tokens). Applying *pv-lexicon-membership → `expl:pv`,
otherwise apply R-PASS/R-IMPERS* to the residue would recover most of the
gap. The lemma list itself needs human sign-off and is therefore left to
the treebank maintainer; a pre-extracted frequency table for reference is
emitted at `data/expl_audit/pv_head_lemmas.tsv`.

## 5. GSD's 10 existing plain `expl` tokens — reclassification

All 10 tokens verbatim from `expl_candidates.tsv` (deprel = `expl`, filter
`treebank ~ /gsd/`):

| sent_id | tid | form | head lemma | proposed fix |
|---|--:|---|---|---|
| `es-train-003-s159` | 3 | las | componer | `obj` (accusative clitic doubling `armas`; see text line) |
| `es-train-005-s328` | 11 | los | poner | `obj` |
| `es-train-013-s188` | 9 | la | realizar | `obj` |
| `es-train-013-s439` | 4 | la | enseñar | `obj` |
| `es-train-026-s414` | 3 | la | realizar | `obj` |
| `es-train-028-s179` | 5 | la | ganar | `obj` |
| `es-train-019-s165` | 8 | le | preguntar | `expl` (keep) — dative doubling |
| `es-train-020-s384` | 35 | le | conocer | `expl` (keep) — dative doubling |
| `es-train-028-s233` | 3 | le | ir | `expl` (keep) — dative doubling |
| `es-dev-003-s220` | 2 | le | decir | `expl` (keep) — dative doubling |

The 6 `la`/`las`/`los` cases appear to be annotation slips: accusative
clitics, not expletives. The 4 `le` cases already carry the correct label
per AnCora convention and should stay.

For the Spanish `armas las componían` example (`es-train-003-s159`),
verbatim verification: tokens 2 (`armas`, deprel `obj` head=4) and 3 (`las`,
deprel `expl`). Both attach to `componían`. Per UD `dislocated` convention,
when a clitic doubles a full NP, the clitic takes the core role and the NP
gets `dislocated`. Current GSD analysis keeps `armas` as `obj` and
demotes `las` to `expl`, which inverts the convention.

## 6. Verification

To reproduce any count above:
```
python scripts/audit_expl_lelles.py
python scripts/audit_rules_verify.py
```
and grep the emitted TSVs in `data/expl_audit/`.

To spot-check any cited sent_id:
```
awk '/# sent_id = <ID>/{flag=1} flag{print} /^$/{if(flag){exit}}' \
    data/ref_es_gsd_train.conllu
```
