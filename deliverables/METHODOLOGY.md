# Audit methodology — Spanish `expl` / `le`–`les` bundle

Every count and `sent_id` citation in this bundle is produced by a deterministic
Python script over gold-annotated UD CoNLL-U files. AI helped draft the
prose and flag candidate edge cases during manual TSV review — all citations
were then cross-checked against the source data before publication.

## Sources

All treebanks pulled from the `dev` branch on 2026-04-15:

| Treebank | Repo | Branch | Commit |
|---|---|---|---|
| UD_Spanish-GSD | `UniversalDependencies/UD_Spanish-GSD` | `dev` | `ebbef7739b5e41886e57dcdff5d2c9d0ec890242` |
| UD_Spanish-AnCora | `UniversalDependencies/UD_Spanish-AnCora` | `dev` | `6664faf772a34c11bb9e20026ec22bdd177dac52` |
| UD_Spanish-PUD | `UniversalDependencies/UD_Spanish-PUD` | `dev` | `7d924b1b73ed437b7fc400dd7ba9db351e826c5d` |

Recorded in `data/SOURCES.md`. Old files preserved as `*.bak_old_dev` for
diffing.

## Pipeline

1. **Parsing** — single CoNLL-U reader (`audit_expl_lelles.py: iter_sents`):
   strips `#` comments except `sent_id`, skips MWT ranges (`1-2`) and empty
   nodes (`1.1`). No downstream step touches the raw file again.

2. **Aggregation** — `expl_counts`, `le_les_xtab`: plain `collections.Counter`
   over `(treebank, deprel)` tuples. Output: `expl_audit/expl_counts.tsv`,
   `le_les_audit/le_les_xtab.tsv`. Every numeric count cited in D2/D3
   resolves to one row of these TSVs.

3. **Feature extraction** — `extract_expl_candidates`, `le_les_candidates`:
   for each clitic/expl token, emit row with head lemma, head features,
   sibling deprels, and a boolean "doubling" flag (true iff the head has an
   `iobj`/`obl*`/`dislocated` sibling whose own subtree contains a `case`
   child with `form = "a"`). Pure tree walk, no heuristics beyond the
   doubling predicate.

4. **Rule replay** — `audit_rules_verify.py`: applies the proposed D2 rules
   against AnCora gold labels and prints the full confusion matrix. D2 uses
   this matrix to state exactly how well each rule reproduces AnCora — no
   rule is claimed to "work" without a gold-label diff backing it.

## Reproducing

```
# fresh clones (dev branch)
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-GSD.git
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-AnCora.git
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-PUD.git

# run audit
python scripts/audit_expl_lelles.py      # emits 4 TSVs
python scripts/audit_rules_verify.py     # prints confusion matrices
```

Scripts are ~400 lines total, pure stdlib Python. No network calls, no nondeterminism.
