"""Deterministic audit of `expl*` and `le`/`les` clitic annotations
across UD_Spanish-GSD and UD_Spanish-AnCora (dev-branch snapshots).

Emits:
  data/expl_audit/expl_counts.tsv         — deprel counts per treebank/split
  data/expl_audit/expl_candidates.tsv     — per-token feature table (clitic expl*)
  data/le_les_audit/le_les_xtab.tsv       — GSD×AnCora deprel cross-tab for le/les
  data/le_les_audit/le_les_candidates.tsv — per-token feature table incl. doubling signal

Run:
  "D:/ProgramData/anaconda3/python.exe" \
      scripts/lang_onboarding/conllu_training/es/scripts/audit_expl_lelles.py
"""
from __future__ import annotations

import csv
import os
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
OUT_EXPL = DATA / "expl_audit"
OUT_LL = DATA / "le_les_audit"
OUT_EXPL.mkdir(parents=True, exist_ok=True)
OUT_LL.mkdir(parents=True, exist_ok=True)

TREEBANKS = {
    "gsd_train": DATA / "ref_es_gsd_train.conllu",
    "gsd_dev":   DATA / "ref_es_gsd_dev.conllu",
    "gsd_test":  DATA / "ref_es_gsd_test.conllu",
    "ancora_train": DATA / "ref_es_ancora_train.conllu",
    "ancora_dev":   DATA / "ref_es_ancora_dev.conllu",
    "ancora_test":  DATA / "ref_es_ancora_test.conllu",
    "pud_test":     DATA / "ref_es_pud_test.conllu",
}


@dataclass
class Tok:
    tid: str
    form: str
    lemma: str
    upos: str
    xpos: str
    feats: str
    head: str
    deprel: str
    deps: str
    misc: str


def iter_sents(path: Path) -> Iterable[tuple[str, list[Tok]]]:
    sent_id = ""
    toks: list[Tok] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                if toks:
                    yield sent_id, toks
                sent_id, toks = "", []
                continue
            if line.startswith("#"):
                if line.startswith("# sent_id"):
                    sent_id = line.split("=", 1)[1].strip()
                continue
            parts = line.split("\t")
            if len(parts) < 10:
                continue
            if "-" in parts[0] or "." in parts[0]:
                continue  # skip MWT ranges / empty nodes
            toks.append(Tok(*parts[:10]))
    if toks:
        yield sent_id, toks


def is_clitic_form(form: str) -> bool:
    return form.lower() in {"se", "le", "les", "me", "te", "nos", "os", "lo", "la", "los", "las"}


# ---------- expl counts ----------
def expl_counts() -> None:
    rows = []
    for tb, path in TREEBANKS.items():
        if not path.exists():
            continue
        cnt: Counter = Counter()
        for _, toks in iter_sents(path):
            for t in toks:
                if t.deprel.startswith("expl"):
                    cnt[t.deprel] += 1
        for dep, n in sorted(cnt.items()):
            rows.append((tb, dep, n))
    with (OUT_EXPL / "expl_counts.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["treebank", "deprel", "count"])
        w.writerows(rows)


# ---------- expl candidate features ----------
def extract_expl_candidates() -> None:
    header = ["treebank", "sent_id", "tid", "form", "lemma", "deprel",
              "head_lemma", "head_upos", "head_feats",
              "has_nsubj", "has_obj", "has_iobj", "has_obl_a",
              "sibling_deprels"]
    out = (OUT_EXPL / "expl_candidates.tsv").open("w", encoding="utf-8", newline="")
    w = csv.writer(out, delimiter="\t")
    w.writerow(header)
    for tb, path in TREEBANKS.items():
        if not path.exists():
            continue
        for sid, toks in iter_sents(path):
            by_tid = {t.tid: t for t in toks}
            children = defaultdict(list)
            for t in toks:
                if t.head and t.head != "0":
                    children[t.head].append(t)
            for t in toks:
                if not t.deprel.startswith("expl"):
                    continue
                head = by_tid.get(t.head)
                sibs = children.get(t.head, [])
                sib_deprels = [s.deprel for s in sibs if s.tid != t.tid]
                has_nsubj = any(s.deprel.startswith("nsubj") for s in sibs)
                has_obj = any(s.deprel == "obj" for s in sibs)
                has_iobj = any(s.deprel == "iobj" for s in sibs)
                # obl with "a" case marker = dative obl
                has_obl_a = False
                for s in sibs:
                    if s.deprel.startswith("obl"):
                        for gs in children.get(s.tid, []):
                            if gs.deprel == "case" and gs.form.lower() == "a":
                                has_obl_a = True
                                break
                w.writerow([
                    tb, sid, t.tid, t.form, t.lemma, t.deprel,
                    head.lemma if head else "", head.upos if head else "",
                    head.feats if head else "",
                    int(has_nsubj), int(has_obj), int(has_iobj), int(has_obl_a),
                    "|".join(sib_deprels),
                ])
    out.close()


# ---------- le/les cross-tab ----------
def le_les_xtab() -> None:
    rows = []
    for tb, path in TREEBANKS.items():
        if not path.exists():
            continue
        cnt: Counter = Counter()
        for _, toks in iter_sents(path):
            for t in toks:
                if t.form.lower() in ("le", "les"):
                    cnt[(t.form.lower(), t.deprel)] += 1
        for (form, dep), n in sorted(cnt.items()):
            rows.append((tb, form, dep, n))
    with (OUT_LL / "le_les_xtab.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["treebank", "form", "deprel", "count"])
        w.writerows(rows)


# ---------- le/les candidates with doubling signal ----------
def le_les_candidates() -> None:
    header = ["treebank", "sent_id", "tid", "form", "lemma", "deprel",
              "head_lemma", "head_upos",
              "doubling_a_np_in_clause", "sibling_deprels"]
    out = (OUT_LL / "le_les_candidates.tsv").open("w", encoding="utf-8", newline="")
    w = csv.writer(out, delimiter="\t")
    w.writerow(header)
    for tb, path in TREEBANKS.items():
        if not path.exists():
            continue
        for sid, toks in iter_sents(path):
            by_tid = {t.tid: t for t in toks}
            children = defaultdict(list)
            for t in toks:
                if t.head and t.head != "0":
                    children[t.head].append(t)
            for t in toks:
                if t.form.lower() not in ("le", "les"):
                    continue
                head = by_tid.get(t.head)
                sibs = children.get(t.head, [])
                sib_deprels = [s.deprel for s in sibs if s.tid != t.tid]
                # doubling heuristic: sibling is obl/iobj/dislocated, with `a` case child
                doubling = False
                for s in sibs:
                    if s.tid == t.tid:
                        continue
                    if s.deprel in ("iobj", "dislocated") or s.deprel.startswith("obl"):
                        for gs in children.get(s.tid, []):
                            if gs.deprel == "case" and gs.form.lower() == "a":
                                doubling = True
                                break
                    if doubling:
                        break
                w.writerow([
                    tb, sid, t.tid, t.form, t.lemma, t.deprel,
                    head.lemma if head else "", head.upos if head else "",
                    int(doubling), "|".join(sib_deprels),
                ])
    out.close()


def main() -> None:
    print("[1/4] expl_counts.tsv", file=sys.stderr)
    expl_counts()
    print("[2/4] expl_candidates.tsv", file=sys.stderr)
    extract_expl_candidates()
    print("[3/4] le_les_xtab.tsv", file=sys.stderr)
    le_les_xtab()
    print("[4/4] le_les_candidates.tsv", file=sys.stderr)
    le_les_candidates()
    print("Done. Outputs under:", OUT_EXPL, "and", OUT_LL, file=sys.stderr)


if __name__ == "__main__":
    main()
