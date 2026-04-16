# ud-spanish-expl-unification

Structural audit of `expl` subtypes and `le`/`les` dative clitic annotation across three Spanish UD treebanks (GSD, AnCora, PUD). The goal is to identify and quantify the divergences, propose reproducible migration rules, and flag open questions for maintainer review.

Related GitHub threads:
- [stanfordnlp/stanza#1549](https://github.com/stanfordnlp/stanza/issues/1549)
- [UniversalDependencies/docs#1224](https://github.com/UniversalDependencies/docs/issues/1224)
- [UniversalDependencies/docs#1223](https://github.com/UniversalDependencies/docs/issues/1223)

## Structure

```
deliverables/
  METHODOLOGY.md          — how the audit was produced, reproducibility recipe
  EXPL_MIGRATION_ES.md    — decision tree for expl subtype migration (GSD → AnCora)
  LE_LES_AUDIT_ES.md      — cross-tab and migration buckets for le/les
  EDGE_CASES_EXPL.md      — open questions: se classification (pass/impers/pv)
  EDGE_CASES_LE_LES.md    — open questions: dative clitic conventions
  HELPER_BUNDLE.md        — review-friendly TSVs for manual accept/reject

data/
  SOURCES.md              — treebank SHAs and download instructions
  expl_audit/             — expl candidate TSVs, counts, pv head lemmas
  le_les_audit/           — le/les cross-tabs, migration candidates

scripts/
  audit_expl_lelles.py    — main audit script (~400 lines, stdlib only)
  audit_rules_verify.py   — replay proposed rules against AnCora gold labels
  emit_review_artifacts.py — generate helper TSVs for manual review
```

## Reproducing

```bash
# clone UD treebanks (dev branch)
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-GSD.git
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-AnCora.git
git clone --depth=1 --branch dev https://github.com/UniversalDependencies/UD_Spanish-PUD.git

# run
python scripts/audit_expl_lelles.py      # emits TSVs into data/
python scripts/audit_rules_verify.py     # prints confusion matrices
```

## Tools used

Counts and citations are produced by deterministic Python over gold CoNLL-U files. AI helped with prose drafting and edge-case review.
