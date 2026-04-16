# Review-friendly helper artifacts

Two additional outputs are provided to reduce manual workload WITHOUT
auto-patching the treebank. Both are plain TSVs, designed for per-token
human review (open in Excel / LibreOffice, sort/filter, accept or reject
each row by hand).

## 1. `data/le_les_audit/migration_candidates_for_review.tsv`

One row per GSD `le`/`les` token with `deprel = obl:arg` that matches the
dative-doubling heuristic (215 rows across all GSD splits). Each row
contains:

| column | content |
|---|---|
| `treebank`, `split` | source |
| `sent_id`, `tid` | locator for the token |
| `form`, `current_deprel` | the clitic and its current label |
| `head_tid`, `head_form`, `head_lemma` | verbal head |
| `doubled_np_text` | the co-indexed *a + NP* extracted verbatim from the subtree |
| `full_sentence_text` | the entire sentence (so the reviewer does not need to open the CoNLL-U) |
| `proposed_new_deprel` | `expl` in all rows |
| `notes` | rule justification |

Review workflow: read `doubled_np_text` alongside `full_sentence_text` →
accept or reject the proposed change → apply manually to the treebank.

Regenerate with
```
python scripts/emit_review_artifacts.py
```

## 2. `data/expl_audit/pv_head_lemmas.tsv`

Frequency table of head lemmas for AnCora's 2 555 `expl:pv` tokens — a
reference for building the inherent-pronominal-verb lexicon discussed in
EXPL_MIGRATION_ES.md §4.

| column | content |
|---|---|
| `rank` | 1 … 454 |
| `head_lemma` | e.g. `encontrar`, `producir`, `quedar` |
| `count` | occurrences as head of `expl:pv` |
| `cumulative_pct` | share of all `expl:pv` tokens covered by lemmas ≤ this rank |

Top 10 covers 29 %, top 150 covers 83 %. These figures match the claim in
EXPL_MIGRATION_ES.md §4.

Regenerate with the same script.

## What is deliberately NOT provided

- **No automatic patch script.** Per maintainer preference, every proposed
  GSD change should be reviewed by hand. The candidate TSV contains all
  the context needed for that review in one place, but the treebank file
  itself is untouched.
- **No claimed final lexicon.** `pv_head_lemmas.tsv` is raw frequency
  output. Deciding which lemmas are genuinely inherent-pv (vs. verbs that
  happen to be frequent under `expl:pv` because of passive/impersonal
  mislabelling in AnCora) requires linguistic judgement.
