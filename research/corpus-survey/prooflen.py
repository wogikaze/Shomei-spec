#!/usr/bin/env python3
"""How long are theorem bodies, and how much of them sits in typed sub-proofs?

usage: prooflen.py <subset-study dir> <lean4 checkout> <out dir>

A theorem is a column-0 `theorem`/`lemma` command up to the next column-0
command. Its size is the number of non-blank lines after the first `:=`.
Lexical only: it never elaborates anything.
"""
import csv
import re
import sys
from pathlib import Path

sys.argv = sys.argv[:4]
from survey import CORPORA, MODS, clean, files_of  # noqa: E402

OUT = Path(sys.argv[3])
USERS = ["Cedar", "Cslib", "ConLeche", "NavierStokes-Euler", "Carleson", "FLT", "PFR", "PNT",
         "SphereEversion", "ConNF", "CompPoly", "CompStark"]
INFRA = ("Mathlib/Tactic", "Mathlib/Lean", "Mathlib/Util", "Mathlib/Testing")

HEAD = re.compile(r"(?m)^" + MODS + r"(theorem|lemma)\b")
NEXT = re.compile(r"(?m)^(?=[^\s|)\]}·.])")
# a sub-proof whose statement is written out and whose proof is a tactic block
TYPED = re.compile(r"\b(?:have|suffices|obtain|show)\b[^\n]*?:[^\n]*?(?::=|\bfrom\b)\s*by\b"
                   r"|\b(?:have|suffices|obtain)\b[^\n:]*:(?:[^\n]|\n(?!\s*\n))*?:=\s*by\b")
CALC_STEP = re.compile(r"(?m)^\s*_\s[^\n]*:=\s*by\b")
BULLET = re.compile(r"(?m)^\s*[·.]\s")
SIZES = (20, 50, 100, 200, 500)


def theorems(src):
    for m in HEAD.finditer(src):
        nxt = NEXT.search(src, m.end())
        text = src[m.start():nxt.start() if nxt else len(src)]
        cut = text.find(":=")
        if cut < 0:
            continue
        body = text[cut:]
        lines = sum(1 for line in body.split("\n") if line.strip())
        yield lines, len(TYPED.findall(body)), len(CALC_STEP.findall(body)), \
            len(BULLET.findall(body))


def quantile(values, q):
    return values[min(len(values) - 1, int(q * len(values)))]


def main():
    groups = {"Mathlib": [], "users": []}
    per_corpus = {}
    for name, base, roots, _ in CORPORA:
        if name != "Mathlib" and name not in USERS:
            continue
        rows = []
        for rel, path in files_of(base, roots).values():
            if any(rel.startswith(p + "/") for p in INFRA):
                continue
            rows.extend(theorems(clean(path.read_text(errors="replace"))))
        per_corpus[name] = rows
        groups["Mathlib" if name == "Mathlib" else "users"].extend(rows)
    with (OUT / "proof_length.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "theorems", "body_lines", "median", "p90", "p99", "max",
                    *(f"lines_in_ge{s}" for s in SIZES), *(f"theorems_ge{s}" for s in SIZES),
                    "typed_subproofs", "calc_steps", "bullets",
                    "typed_per_100_lines_in_ge100"])
        tables = list(groups.items()) + [(k, v) for k, v in per_corpus.items() if k != "Mathlib"]
        for name, rows in tables:
            if not rows:
                continue
            sizes = sorted(r[0] for r in rows)
            total = sum(sizes)
            big = [r for r in rows if r[0] >= 100]
            big_lines = sum(r[0] for r in big)
            w.writerow([name, len(rows), total, quantile(sizes, 0.5), quantile(sizes, 0.9),
                        quantile(sizes, 0.99), sizes[-1],
                        *(f"{sum(s for s in sizes if s >= k) / total:.4f}" for k in SIZES),
                        *(sum(1 for s in sizes if s >= k) for k in SIZES),
                        sum(r[1] for r in rows), sum(r[2] for r in rows),
                        sum(r[3] for r in rows),
                        f"{100 * sum(r[1] + r[2] for r in big) / big_lines:.2f}"
                        if big_lines else ""])
    print((OUT / "proof_length.csv").read_text())


if __name__ == "__main__":
    main()
