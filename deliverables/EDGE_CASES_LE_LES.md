# Open questions — Spanish `le`/`les` dative clitics

These require maintainer / linguist judgement and are flagged so they don't
get silently swept into an automated patch.

## 1. Clitic doubling as `expl` vs as `dislocated`

UD `dislocated` guidelines say the clitic takes the core role and the full
NP gets `dislocated`. AnCora applies the clitic-as-`expl` convention
instead (`les` → `expl`, `a los mancos` → `obl:arg`). GSD does neither
consistently. Which of the two readings is UD-canonical for Spanish?
Issue [UniversalDependencies/docs#1223](https://github.com/UniversalDependencies/docs/issues/1223) touches this but the answer is not written down anywhere.

## 2. GSD's 6 accusative-clitic `expl` tokens

`es-train-003-s159`/3 (`las`), `es-train-005-s328`/11 (`los`),
`es-train-013-s188`/9 (`la`), `es-train-013-s439`/4 (`la`),
`es-train-026-s414`/3 (`la`), `es-train-028-s179`/5 (`la`): accusative
clitics labelled `expl`. D2 §5 proposes relabelling them `obj`. A
defensible alternative: under UD `dislocated` guidelines, a clitic
co-indexed with a full NP could carry `expl` with the NP as `dislocated`,
which is the symmetric case of the dative-`le` treatment AnCora applies.
Before any relabel, the owner should decide which convention is canonical
for accusatives — AnCora has 0 plain `expl` on `la`/`las`/`los`/`lo`, and
that asymmetry is itself worth a ruling.

## 3. Remaining 35 AnCora `le` tokens with gold `expl` but **no** doubling signal

These are true-positives that the heuristic misses (R-EXPL-DATIVE recall
87%). Sampling them manually (see `le_les_candidates.tsv` with
`treebank=ancora_train AND form=le AND deprel=expl AND
doubling_a_np_in_clause=0`) should clarify whether the doubled NP is
attached higher (cross-clause dislocation, *a Juan, le dije que…*) or
whether AnCora is over-applying `expl` to some truly un-doubled datives.

## 4. Alternative readings

### 4.1 `les obj` (27 GSD-train tokens) → `obl:arg` vs `iobj`

D3 §3 suggests `obl:arg` because it is the majority choice across both
treebanks. `iobj` is equally defensible when the clitic represents a
core indirect object (ditransitive verbs like *dar*, *decir*). Both
readings are consistent with `Case=Dat`; the split is a UD-internal
convention call, not a structural one.

### 4.2 R-EXPL-DATIVE direction

The bundle proposes migrating 215 GSD `le`/`les obl:arg` tokens to `expl`
(AnCora convention). The opposite direction — migrating AnCora's 244
plain-`expl` to `obl:arg` + `dislocated` — is just as valid under UD
`dislocated` guidelines. The bundle picks AnCora's direction because it
matches the majority of Spanish UD tokens, not because it is linguistically
preferred.

### 4.3 `case` child restricted to `form='a'`

R-EXPL-DATIVE literally matches the string `a`. It misses contractions
`al` / `del` (rare for dative doubling but possible) and does not
distinguish dative-`a` from locative/directional-`a` — the latter could
produce false positives the AnCora validation numbers already reflect
(26 false positives on `le`). A lemma-based or feature-based match was not
attempted.
