# `le` / `les` in GSD vs AnCora (Spanish)

_All counts from UD dev branch, 2026-04-15. Data:
`data/le_les_audit/le_les_xtab.tsv`, `le_les_candidates.tsv`. See
METHODOLOGY.md for the pipeline._

## 1. Distribution

From `le_les_xtab.tsv` (filtered to the two clitic forms, trimming
`det`/`flat`/`nmod`/etc. artefacts which are obviously unrelated analyses):

### `le`

| split | `obl:arg` | `expl` | `obj` | other (`det`/`flat`/…) |
|---|--:|--:|--:|--:|
| gsd_train | 590 | 3 | 0 | 21 |
| gsd_dev | 46 | 1 | 0 | 4 |
| gsd_test | 22 | 0 | 0 | 2 |
| ancora_train | 635 | 206 | 0 | 10 |
| ancora_dev | 79 | 20 | 0 | 3 |
| ancora_test | 79 | 18 | 0 | 0 |
| pud_test | 37 | 0 | 0 | 1 (`obl`) |

### `les`

| split | `obl:arg` | `expl` | `obj` | other |
|---|--:|--:|--:|--:|
| gsd_train | 128 | 0 | 27 | 11 |
| gsd_dev | 9 | 0 | 5 | 2 |
| gsd_test | 5 | 0 | 0 | 0 |
| ancora_train | 198 | 38 | 0 | 11 |
| ancora_dev | 30 | 6 | 0 | 1 |
| ancora_test | 11 | 6 | 0 | 0 |
| pud_test | 11 | 0 | 0 | 0 |

**Two clean divergences stand out:**

1. **`les` tagged `obj`.** Only GSD does this (train 27, dev 5, test 0).
   AnCora never tags `les` as `obj` — `les` is dative by form (the
   accusative counterpart is `los`/`las`), so this is a GSD-only error.
   Verified: the doubling heuristic fires on **0 of 27** of these GSD
   `les`-`obj` tokens, so none of them can be re-routed to `expl` under
   the dative-doubling rule either; they should just be `obl:arg` / `iobj`.

2. **`le` / `les` with `expl`.** GSD has essentially none (4 across all
   splits); AnCora has 294. This is the `expl:pv` ↔ dative-`expl` gap
   already covered in D2 §R-EXPL-DATIVE.

## 2. Clitic-doubling partition

Doubling signal (from `le_les_candidates.tsv`, column `doubling_a_np_in_clause`):
the clitic's verbal head has a sibling with deprel `iobj`/`obl`/`obl:arg`/
`dislocated` whose subtree contains a `case` child with `form = "a"`.

### Heuristic precision — validated on AnCora gold

`le` in AnCora train (case-insensitive over forms `le`/`Le`):
- gold `expl` + doubling=1: **179**
- gold `expl` + doubling=0: **27**
- gold `obl:arg` + doubling=1: **26** (false positives)
- gold `obl:arg` + doubling=0: **609**

Recall on `expl`: 179 / (179 + 27) = **87%**.
Precision: 179 / (179 + 26) = **87%**.

This is tight enough to be load-bearing for a migration proposal, but it
will miss ~13% of dative-experiencer cases and will over-migrate ~13% of
genuine `obl:arg`. Any automated GSD patch should ship the doubling-flagged
subset for human review, not apply it silently.

## 3. Migration buckets — GSD `obl:arg` → ?

### `le` obl:arg in GSD train (590 total)

| bucket | count | proposed AnCora-compliant label |
|---|--:|---|
| doubling=1 (dative experiencer doubling *a + NP*) | 170 | `expl` |
| doubling=0 (no overt doubled NP) | 420 | keep `obl:arg` / consider `iobj` per clausal role |

### `les` obl:arg in GSD train (128 total)

| bucket | count | proposed label |
|---|--:|---|
| doubling=1 | 22 | `expl` |
| doubling=0 | 106 | keep `obl:arg` / `iobj` |

### `les` obj in GSD train (27)

All **doubling=0**. These are straightforward mis-labels — `les` is
morphologically dative (*Case=Dat* in the features), so `obj` is impossible
under either treebank's conventions. Migrate to `iobj` or `obl:arg` (the
majority choice in both GSD and AnCora is `obl:arg`).

## 4. Cross-reference to [UniversalDependencies/docs#1224](https://github.com/UniversalDependencies/docs/issues/1224)

The **192 GSD train tokens** (170 `le` + 22 `les`) of `le`/`les` that match
the doubling heuristic are exactly the migration set for D2's
R-EXPL-DATIVE rule. Including dev (15) and test (8), the total across all
GSD splits is **215 tokens**.

## 5. Verbatim example (verified present in
`ref_es_ancora_train.conllu` at `# sent_id = 3LB-CAST-a12-0-s2`)

```
# text = Dicen, por ejemplo, que algunas tardes a los mancos les duele el brazo …
 9  a        a      ADP   case   → 11
10  los      el     DET   det    → 11
11  mancos   manco  NOUN  obl:arg → 13
12  les      él     PRON  expl   → 13   ← clitic doubles "a los mancos"
13  duele    doler  VERB  ccomp  → 1
15  brazo    brazo  NOUN  nsubj  → 13
```

This is the canonical AnCora pattern: the *a + NP* bears `obl:arg` (with a
thematic `a` case marker); the clitic `les`, co-referent with it, bears
`expl`. Any GSD sentence with the same structure where `les` currently
carries `obl:arg` is a migration candidate.
