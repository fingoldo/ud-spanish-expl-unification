"""Emit human-review artifacts that reduce the maintainer's manual workload
WITHOUT patching GSD automatically. Two outputs:

1. `data/expl_audit/pv_head_lemmas.tsv` — frequency table of head lemmas
   for AnCora `expl:pv` tokens. A starting point for the inherent-pv
   lexicon discussed in EXPL_MIGRATION_ES.md §4.

2. `data/le_les_audit/migration_candidates_for_review.tsv` — every GSD
   `le`/`les` token that matches the dative-doubling heuristic, with full
   sentence context for manual accept/reject. Includes treebank/split,
   sent_id, token id, form, head lemma, the doubled *a + NP* text, and
   the full sentence text. One row per candidate; ready to import into
   Excel / LibreOffice for per-token review.

No automatic patching. The maintainer accepts or rejects each row by hand.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"

sys.path.insert(0, str(BASE / "scripts"))
from audit_expl_lelles import iter_sents  # noqa: E402


def emit_pv_lemmas() -> None:
    c: Counter = Counter()
    for sid, toks in iter_sents(DATA / "ref_es_ancora_train.conllu"):
        by_tid = {t.tid: t for t in toks}
        for t in toks:
            if t.deprel == "expl:pv":
                head = by_tid.get(t.head)
                if head:
                    c[head.lemma] += 1
    out = DATA / "expl_audit" / "pv_head_lemmas.tsv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["rank", "head_lemma", "count", "cumulative_pct"])
        total = sum(c.values())
        cum = 0
        for rank, (lemma, n) in enumerate(c.most_common(), start=1):
            cum += n
            w.writerow([rank, lemma, n, f"{cum * 100 / total:.1f}"])
    print(f"[pv_head_lemmas] {len(c)} unique lemmas, {total} tokens → {out}", file=sys.stderr)


def sentence_text(toks: list) -> str:
    parts = []
    for t in toks:
        sp = "" if "SpaceAfter=No" in (t.misc or "") else " "
        parts.append(t.form + sp)
    return "".join(parts).strip()


def emit_migration_candidates() -> None:
    header = [
        "treebank", "split", "sent_id", "tid", "form", "current_deprel",
        "head_tid", "head_form", "head_lemma",
        "doubled_np_text", "full_sentence_text",
        "proposed_new_deprel", "notes",
    ]
    out = DATA / "le_les_audit" / "migration_candidates_for_review.tsv"

    splits = [
        ("UD_Spanish-GSD", "train", DATA / "ref_es_gsd_train.conllu"),
        ("UD_Spanish-GSD", "dev",   DATA / "ref_es_gsd_dev.conllu"),
        ("UD_Spanish-GSD", "test",  DATA / "ref_es_gsd_test.conllu"),
    ]
    n_rows = 0
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(header)
        for tb, split, path in splits:
            if not path.exists():
                continue
            for sid, toks in iter_sents(path):
                by_tid = {t.tid: t for t in toks}
                children: dict[str, list] = {}
                for t in toks:
                    children.setdefault(t.head, []).append(t)
                for t in toks:
                    if t.form.lower() not in ("le", "les"):
                        continue
                    if t.deprel != "obl:arg":
                        continue
                    head = by_tid.get(t.head)
                    if not head:
                        continue
                    sibs = children.get(t.head, [])
                    doubled_np = ""
                    for s in sibs:
                        if s.tid == t.tid:
                            continue
                        if s.deprel in ("iobj", "dislocated") or s.deprel.startswith("obl"):
                            case_a = any(
                                gs.deprel == "case" and gs.form.lower() == "a"
                                for gs in children.get(s.tid, [])
                            )
                            if case_a:
                                subtree_ids = {s.tid}
                                changed = True
                                while changed:
                                    changed = False
                                    for tok in toks:
                                        if tok.head in subtree_ids and tok.tid not in subtree_ids:
                                            subtree_ids.add(tok.tid)
                                            changed = True
                                subtree = sorted(
                                    (tok for tok in toks if tok.tid in subtree_ids),
                                    key=lambda x: int(x.tid),
                                )
                                doubled_np = sentence_text(subtree)
                                break
                    if not doubled_np:
                        continue  # only emit doubling-matching candidates
                    w.writerow([
                        tb, split, sid, t.tid, t.form, t.deprel,
                        head.tid, head.form, head.lemma,
                        doubled_np, sentence_text(toks),
                        "expl", "dative-doubling: clitic co-indexed with `a + NP`",
                    ])
                    n_rows += 1
    print(f"[migration_candidates] {n_rows} rows (le/les obl:arg → expl) → {out}", file=sys.stderr)


if __name__ == "__main__":
    emit_pv_lemmas()
    emit_migration_candidates()
