#!/usr/bin/env python3
"""Census of `set_option` names and of scoped/local attribute use.

usage: options.py <subset-study dir> <lean4 checkout> <out dir>
Lexical only: it never elaborates anything.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.argv = sys.argv[:4]
from survey import CORPORA, clean, files_of  # noqa: E402

OUT = Path(sys.argv[3])
USERS = ["Cedar", "Cslib", "ConLeche", "NavierStokes-Euler", "Carleson", "FLT", "PFR", "PNT",
         "SphereEversion", "ConNF", "CompPoly", "CompStark"]
INFRA = ("Mathlib/Tactic", "Mathlib/Lean", "Mathlib/Util", "Mathlib/Testing")
OPTION = re.compile(r"\bset_option\s+([A-Za-z_][\w.]*)\s+\S+")
SCOPED = re.compile(
    r"(?m)^\s*(?:@\[[^\]\n]*\]\s*)?(scoped|local)\s+"
    r"(instance|notation|infix[lr]?|prefix|postfix|macro|syntax)\b"
    r"|\battribute\s*\[\s*(scoped|local)\s+(\w+)|@\[\s*(scoped|local)\s+(\w+)")
OPEN_SCOPED = re.compile(r"\bopen\s+scoped\b")


def main():
    groups = {g: (Counter(), Counter(), Counter(), Counter()) for g in ("Mathlib", "users")}
    for name, base, roots, _ in CORPORA:
        if name != "Mathlib" and name not in USERS:
            continue
        sites, files, scoped, misc = groups["Mathlib" if name == "Mathlib" else "users"]
        for rel, path in files_of(base, roots).values():
            if any(rel.startswith(p + "/") for p in INFRA):
                continue
            src = clean(path.read_text(errors="replace"))
            found = [m[1] for m in OPTION.finditer(src)]
            sites.update(found)
            files.update(set(found))
            for m in SCOPED.finditer(src):
                scoped[" ".join(x for x in m.groups() if x)] += 1
            misc["open scoped"] += len(OPEN_SCOPED.findall(src))
    with (OUT / "options.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "kind", "name", "sites", "files"])
        for group, (sites, files, scoped, misc) in groups.items():
            for opt, n in sites.most_common():
                w.writerow([group, "option", opt, n, files[opt]])
            for key, n in scoped.most_common():
                w.writerow([group, "scoped", key, n, ""])
            for key, n in misc.items():
                w.writerow([group, "misc", key, n, ""])
            family = Counter()
            for opt, n in sites.items():
                family[opt.split(".")[0]] += n
            print(group, "options:", len(sites), "sites:", sum(sites.values()),
                  dict(family.most_common(8)))


if __name__ == "__main__":
    main()
