#!/usr/bin/env python3
"""Inventory of every tactic keyword defined upstream and its use in Mathlib.

usage: tail.py <subset-study dir> <lean4 checkout> <out dir>

Step 1 collects the leading atom of every `syntax/macro/elab ... : tactic`
definition in Lean core, Batteries, Aesop and Mathlib. Step 2 counts how often
each atom appears at a tactic position in Mathlib outside the tactic-defining
directories. Lexical only: it never elaborates anything.
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from survey import clean

ROOT, LEAN, OUT = (Path(a) for a in sys.argv[1:4])
SOURCES = [
    ("core", LEAN / "src", ["Init", "Std", "Lean"]),
    ("Batteries", ROOT / "leap-batteries", ["Batteries"]),
    ("Aesop", ROOT / "leap-aesop", ["Aesop"]),
    ("Mathlib", ROOT / "arena-mathlib", ["Mathlib"]),
]
INFRA = ("Mathlib/Tactic", "Mathlib/Lean", "Mathlib/Util", "Mathlib/Testing")

# a definition command, up to the category it declares
DEF = re.compile(
    r"(?ms)^[ \t]*(?:(?:local|scoped|private|public|protected|meta|@\[[^\]\n]*\])\s+)*"
    r"(?:syntax|macro|elab)\b(.{0,400}?):\s*(tactic|conv)\b")
ATOM = re.compile(r'"\s*([a-z_][\w]*[!?\']?)[ "]')
WORD = r"([a-z_][\w]*(?:[!?']|\b))"
LINE = re.compile(r"(?m)^[ \t]+(?:[·.]\s*|<;>\s*|(?:case|next)\b[^\n]*?=>\s*)*" + WORD
                  + r"(?!\s*:=)(?![\w.])")
INLINE = re.compile(r"(?:\bby|<;>|;|=>)[ \t]+" + WORD + r"(?![\w.])")

TIERS = {
    1: """exact refine apply intro intros rintro have obtain rcases let show change rfl ext
          cases induction by_cases constructor unfold calc rw rwa simp simpa dsimp simp_rw""",
    2: "norm_num omega linarith ring positivity nlinarith decide grind lia",
    3: """subst split congr funext convert convert! replace rename_i set suffices use exists
          by_contra by_contra! classical infer_instance all_goals try simp_all field_simp
          ring_nf push_cast norm_cast exact_mod_cast generalize specialize split_ifs
          contradiction assumption exacts swap symm trans left right exfalso first repeat
          any_goals case next conv conv_lhs conv_rhs nth_rw contrapose contrapose! ext1
          injection erw clear revert trivial haveI letI choose lift wlog""",
    4: """gcongr fun_prop aesop cat_disch abel tauto linear_combination finiteness bound
          continuity measurability filter_upwards fin_cases interval_cases grw congrm congr!
          apply_fun tfae_have tfae_finish nontriviality push push_neg module group
          noncomm_ring ring1 norm_num1 field bv_decide""",
}
TIER = {tok: n for n, toks in TIERS.items() for tok in toks.split()}


def main():
    origin = {}
    for name, base, roots in SOURCES:
        for root in roots:
            for path in sorted((base / root).rglob("*.lean")):
                raw = path.read_text(errors="replace")
                for m in DEF.finditer(raw):
                    atom = ATOM.search(m[1])
                    if atom and m[2] == "tactic":
                        origin.setdefault(atom[1], name)
    sites, files = Counter(), Counter()
    base = ROOT / "arena-mathlib"
    for path in sorted((base / "Mathlib").rglob("*.lean")):
        rel = path.relative_to(base).as_posix()
        if any(rel.startswith(p + "/") for p in INFRA):
            continue
        src = clean(path.read_text(errors="replace"))
        seen = Counter()
        for pat in (LINE, INLINE):
            for m in pat.finditer(src):
                if m[1] in origin:
                    seen[m[1]] += 1
        sites.update(seen)
        files.update(seen.keys())
    total = sum(sites.values())
    by_tier = defaultdict(lambda: [0, 0])
    with (OUT / "tactic_inventory.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tactic", "origin", "tier", "sites", "files"])
        for tok, n in sites.most_common():
            tier = TIER.get(tok, 5)
            by_tier[tier][0] += 1
            by_tier[tier][1] += n
            w.writerow([tok, origin[tok], tier, n, files[tok]])
    print(f"defined tactic keywords: {len(origin)}, used in Mathlib content: {len(sites)}")
    print(f"total sites: {total}")
    for tier in sorted(by_tier):
        kinds, n = by_tier[tier]
        print(f"  tier {tier}: {kinds:4d} keywords, {n:7d} sites, {n / total:6.2%}")
    tail = [(t, n, files[t], origin[t]) for t, n in sites.most_common() if TIER.get(t, 5) == 5]
    for lo, hi in ((1000, 10**9), (100, 1000), (10, 100), (1, 10)):
        part = [x for x in tail if lo <= x[1] < hi]
        print(f"  tail keywords with {lo}..{hi} sites: {len(part)}, "
              f"{sum(x[1] for x in part)} sites")
    print("tail top:", " ".join(f"{t}:{n}/{fl}({o})" for t, n, fl, o in tail[:90]))


if __name__ == "__main__":
    main()
