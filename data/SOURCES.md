# Data sources — refreshed 2026-04-15

All counts, sent_id citations, and migration rules in the accompanying audit
bundle (D1–D4) are derived from the files listed below. Every source repo was
pulled from its `dev` branch (not `master`/release).

## UD treebanks (dev branches)

| Treebank | Repo | Branch | Commit SHA | Local file |
|---|---|---|---|---|
| UD_Spanish-GSD | `UniversalDependencies/UD_Spanish-GSD` | `dev` | `ebbef7739b5e41886e57dcdff5d2c9d0ec890242` (*pesquera is not a verb*) | `ref_es_gsd_{train,dev,test}.conllu` |
| UD_Spanish-AnCora | `UniversalDependencies/UD_Spanish-AnCora` | `dev` | `6664faf772a34c11bb9e20026ec22bdd177dac52` (*Fix lemma POS and relations for 'con suma cautela'…*) | `ref_es_ancora_{train,dev,test}.conllu` |
| UD_Spanish-PUD | `UniversalDependencies/UD_Spanish-PUD` | `dev` | `7d924b1b73ed437b7fc400dd7ba9db351e826c5d` (*Update lemma for indígena*) | `ref_es_pud_test.conllu` |

Prior files (pre-refresh) are preserved as `*.conllu.bak_old_dev` for diffing.
Fresh clones live under `_fresh_ud/` and may be pruned once the audit is
published.

## Stanza models (dev branch)

| Resource | Repo | Branch | Commit SHA | Notes |
|---|---|---|---|---|
| stanza-resources | `stanfordnlp/stanza-resources` | `dev` | `b4a2c2ff0b28e7e784bb6c14f359ce15cb453a45` (*Resources 1.2 for the next release of stanza*) | `resources_1.2.0.json` is the next-release manifest |

**Important discrepancy noted:** the dev-branch `resources_1.2.0.json` does NOT
define a `default_accurate` package for Spanish. Its `default_processors` point
to `ancora`-trained components only (`tokenize`, `mwt`, `lemma`, `pos`,
`depparse` all set to `ancora`; `ner` to `conll02`). The locally cached
`D:/.cache/stanza/resources.json` that does expose `default_accurate` is
therefore from a different (older/production) manifest.

For this audit, Stanza predictions are **not on the critical path**: all counts
and citations come from gold-annotated UD CoNLL-U files. Stanza model
refresh is recorded here for completeness; if a downstream comparison needs it,
re-run `stanza.download('es', package='default_accurate', model_dir='D:/.cache/stanza')`
and record the resulting MD5s alongside this table.
