"""Two further classical baselines and paired significance tests (added after peer review).

1. Dependency-parser selector: uses spaCy's parse directly, with no word overlap.
   The question templates map to a dependency relation, written by hand for the
   dataset's four templates:
     - "...main root verb..."           -> the candidate whose head token is the ROOT
     - "Who ..." / "...subject..."      -> the candidate whose head token is nsubj/nsubjpass of the ROOT
     - "...made direct contact to V..." -> the candidate whose head token is closest to V in the tree
   If neither or both candidates qualify, the item counts as a tie and is scored 0.5.
2. Echo detector: a repetition rule in the spirit of classical repeat detection in
   symbolic sequences. It rejects the candidate that repeats a content word of the
   question. Ties are scored 0.5.
3. McNemar's exact test on the paired outcomes (binomial on discordant pairs),
   against the two baselines in results/classical_baselines_N1200_rerun.csv.

Usage: python analysis/parser_and_echo_baselines.py
"""
import csv, json, re
from collections import defaultdict
from math import comb
from pathlib import Path

import spacy

ROOT = Path(__file__).resolve().parents[1]
data = json.load(open(ROOT / "data" / "ambiguity_dataset_N1200.json", encoding="utf8"))
prev = {r["text"]: r for r in csv.DictReader(open(ROOT / "results" / "classical_baselines_N1200_rerun.csv", encoding="utf8"))}
nlp = spacy.load("en_core_web_sm")
STOP = nlp.Defaults.stop_words | {"physical", "object", "made", "direct", "contact", "main", "root", "verb",
                                  "governing", "syntactic", "subject", "active", "performing", "action"}

def words(s):
    return [w for w in re.findall(r"[a-z']+", s.lower())]

def head_token(doc, cand):
    """Token in the sentence matching the candidate's last content word (its head noun or verb)."""
    ws = [w for w in words(cand) if w not in ("the", "a", "an")]
    if not ws:
        return None
    target = ws[-1]
    hits = [t for t in doc if t.text.lower() == target]
    if not hits:
        hits = [t for t in doc if t.lemma_.lower() == nlp(target)[0].lemma_.lower()]
    return hits[0] if hits else None

def tree_dist(a, b):
    pa = [a] + list(a.ancestors); pb = [b] + list(b.ancestors)
    ia = {t.i: k for k, t in enumerate(pa)}
    for k, t in enumerate(pb):
        if t.i in ia:
            return ia[t.i] + k
    return 99

def parser_select(item):
    doc = nlp(item["text"]); q = item["query"].lower()
    ht, hc = head_token(doc, item["truth"]), head_token(doc, item["conflict"])
    if ht is None or hc is None or ht.i == hc.i:
        return 0.5
    root = [t for t in doc if t.dep_ == "ROOT"][0]
    if "root verb" in q:
        st, sc = ht.i == root.i, hc.i == root.i
    elif q.startswith("who") or "subject" in q:
        subj = {t.i for t in root.children if t.dep_ in ("nsubj", "nsubjpass")}
        st, sc = ht.i in subj, hc.i in subj
    else:
        m = re.search(r"contact to (\w+)", q)
        vtok = [t for t in doc if m and t.lemma_.lower() == nlp(m.group(1))[0].lemma_.lower()]
        if not vtok:
            return 0.5
        dt, dc = tree_dist(ht, vtok[0]), tree_dist(hc, vtok[0])
        st, sc = dt < dc, dc < dt
    if st == sc:
        return 0.5
    return 1.0 if st else 0.0

def echo_select(item):
    qw = {w for w in words(item["query"]) if w not in STOP}
    et = len(qw & set(words(item["truth"]))); ec = len(qw & set(words(item["conflict"])))
    if et == ec:
        return 0.5
    return 1.0 if et < ec else 0.0

def mcnemar(a, b):
    """Exact two-sided McNemar on items where both outcomes are 0/1 (ties excluded)."""
    pairs = [(x, y) for x, y in zip(a, b) if x in (0, 1) and y in (0, 1)]
    n10 = sum(1 for x, y in pairs if x == 1 and y == 0); n01 = sum(1 for x, y in pairs if x == 0 and y == 1)
    n = n10 + n01
    if n == 0:
        return n10, n01, 1.0
    k = min(n10, n01)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return n10, n01, p

rows = []
for it in data:
    r = prev[it["text"]]
    rows.append({"class": it["class"], "text": it["text"],
                 "parser": parser_select(it), "echo": echo_select(it),
                 "spacy_heuristic": int(r["spacy_correct"]), "bge": int(r["bge_correct"])})

out = ROOT / "results" / "parser_and_echo_baselines_N1200.csv"
with open(out, "w", newline="", encoding="utf8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

lines = []
def say(s=""):
    print(s); lines.append(s)
def acc(rs, k): return 100 * sum(r[k] for r in rs) / len(rs)
def ties(rs, k): return sum(1 for r in rs if r[k] == 0.5)
by = defaultdict(list)
for r in rows: by[r["class"]].append(r)
say("Accuracy (ties scored 0.5); ties in brackets")
say(f"{'class':26s} {'parser':>14s} {'echo':>14s} {'heuristic':>10s} {'bge':>7s}")
for c, rs in list(by.items()) + [("ALL", rows)]:
    say(f"{c:26s} {acc(rs,'parser'):6.1f}% ({ties(rs,'parser'):3d}) {acc(rs,'echo'):6.1f}% ({ties(rs,'echo'):3d}) "
        f"{acc(rs,'spacy_heuristic'):9.1f}% {acc(rs,'bge'):6.1f}%")
say("\nMcNemar exact tests, all 1,200 items (n10 = first right & second wrong; ties excluded)")
for a, b in [("spacy_heuristic", "bge"), ("parser", "spacy_heuristic"), ("parser", "bge"), ("echo", "bge")]:
    n10, n01, p = mcnemar([r[a] for r in rows], [r[b] for r in rows])
    say(f"  {a} vs {b}: n10={n10}, n01={n01}, p={p:.2e}")
(ROOT / "results" / "parser_and_echo_baselines.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
