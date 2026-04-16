"""Validate proposed D2 rules by replaying them against AnCora gold labels.

Rules:
  R-PASS : se + head has nsubj child + head VERB + not 1st/2nd person finite
          → predict expl:pass
  R-IMP  : se + head has NO nsubj + head is 3sg finite + no direct obj(clitic lo/la)
          → predict expl:impers
  R-EXP  : clitic in {le,les} + head has sibling iobj OR obl with `a` case child
          → predict expl
  R-PV   : default fallback for `se` → expl:pv

We measure how well R-PASS/R-IMP/R-EXP reproduce AnCora's gold subtypes.
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"

import sys
sys.path.insert(0, str(BASE / "scripts"))
from audit_expl_lelles import iter_sents  # noqa: E402


def classify_se(tok, head, sibs, children_of_sib):
    if tok.form.lower() != "se":
        return None
    has_nsubj = any(s.deprel.startswith("nsubj") for s in sibs if s.tid != tok.tid)
    feats = dict(f.split("=") for f in (head.feats.split("|") if head and head.feats != "_" else []) if "=" in f)
    person = feats.get("Person")
    number = feats.get("Number")
    verbform = feats.get("VerbForm")
    is_3sg_fin = (person == "3" and number == "Sing" and verbform == "Fin")
    if has_nsubj and head and head.upos == "VERB":
        return "expl:pass"
    if not has_nsubj and is_3sg_fin:
        return "expl:impers"
    return "expl:pv"


def classify_le(tok, head, sibs, children_of_sib):
    if tok.form.lower() not in ("le", "les"):
        return None
    # doubling: sibling with deprel iobj/obl*/dislocated + case child `a`
    doubling = False
    for s in sibs:
        if s.tid == tok.tid:
            continue
        if s.deprel in ("iobj", "dislocated") or s.deprel.startswith("obl"):
            for gs in children_of_sib.get(s.tid, []):
                if gs.deprel == "case" and gs.form.lower() == "a":
                    doubling = True
                    break
        if doubling:
            break
    return "expl" if doubling else "obl:arg"


def run(tb_name: str, path: Path) -> None:
    gold_pred: Counter = Counter()
    samples: dict[tuple[str, str], list[str]] = defaultdict(list)
    for sid, toks in iter_sents(path):
        by_tid = {t.tid: t for t in toks}
        children = defaultdict(list)
        for t in toks:
            if t.head and t.head != "0":
                children[t.head].append(t)
        for t in toks:
            if not (t.deprel.startswith("expl") or (t.form.lower() in ("le", "les"))):
                continue
            head = by_tid.get(t.head)
            sibs = children.get(t.head, [])
            # predict
            if t.form.lower() == "se":
                pred = classify_se(t, head, sibs, children)
            elif t.form.lower() in ("le", "les"):
                pred = classify_le(t, head, sibs, children)
            else:
                pred = None
            gold = t.deprel
            gold_pred[(gold, pred)] += 1
            if len(samples[(gold, pred)]) < 3:
                samples[(gold, pred)].append(f"{sid}/{t.tid}/{t.form}")
    print(f"\n### {tb_name}")
    print(f"{'gold':<14} {'pred':<14} {'n':>6}  examples")
    for (g, p), n in sorted(gold_pred.items(), key=lambda kv: -kv[1]):
        ex = ", ".join(samples[(g, p)])
        print(f"{g:<14} {str(p):<14} {n:>6}  {ex}")


if __name__ == "__main__":
    run("ancora_train", DATA / "ref_es_ancora_train.conllu")
    run("gsd_train", DATA / "ref_es_gsd_train.conllu")
