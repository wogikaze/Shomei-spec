#!/usr/bin/env python3
"""Lexical survey of Lean corpora for the Shomei subset decision.

Counts lexical signals only. It never elaborates anything and says nothing
about proof success. Python 3.10+, standard library only.

usage: survey.py <subset-study dir> <lean4 checkout> <out dir>
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT, LEAN, OUT = (Path(a) for a in sys.argv[1:4])

# --- source cleaning: drop comments and string literals, keep newlines -------
TOKEN = re.compile(r'/-|--[^\n]*|"(?:[^"\\]|\\[\s\S])*"')
BLOCK = re.compile(r"/-|-/")


def clean(src):
    start, parts = 0, []
    while m := TOKEN.search(src, start):
        parts.append(src[start:m.start()])
        start = m.end()
        if m[0] == "/-":
            depth = 1
            while depth and (mark := BLOCK.search(src, start)):
                depth += 1 if mark[0] == "/-" else -1
                start = mark.end()
            if depth:
                start = len(src)
        parts.append(" " + "\n" * src.count("\n", m.start(), start))
    return "".join(parts) + src[start:]


# --- command-level signals ---------------------------------------------------
MODS = (r"(?:(?:local|scoped|private|public|protected|noncomputable|meta|unsafe|partial"
        r"|nonrec|@\[[^\]\n]*\])\s+)*")
HEAD = r"(?m)^[ \t]*" + MODS


def cmd(words):
    return re.compile(HEAD + r"(?:" + words + r")(?![\w.'!?])")


SIGNALS = {
    "notation": cmd(r"notation|infix[lr]?|prefix|postfix"),
    "notation3": cmd(r"notation3"),
    "syntax": cmd(r"syntax|declare_syntax_cat"),
    "macro": cmd(r"macro"),
    "macro_rules": cmd(r"macro_rules"),
    "elab": cmd(r"elab|elab_rules"),
    "simproc": cmd(r"simproc|dsimproc|simproc_decl|dsimproc_decl"),
    "run": cmd(r"run_cmd|run_elab|run_meta"),
    "initialize": cmd(r"initialize|builtin_initialize"),
    "eval": re.compile(r"(?m)^[ \t]*#eval\b"),
    "native_decide": re.compile(r"\bnative_decide\b"),
    # display-only meta code: safe to parse and discard for proof checking
    "delab": re.compile(r"\b(?:app_unexpander|app_delab|delab|Unexpander|Delab|DelabM)\b"),
    # any definition living in a metaprogramming monad
    "metadef": re.compile(r"\b(?:MetaM|TacticM|TermElabM|CommandElabM|CoreM|MacroM|SimpM|AttrM"
                          r"|PositivityExt|NormNumExt|Simp\.Simproc|Simp\.DSimproc)\b"),
    "import_lean": re.compile(r"(?m)^[ \t]*(?:(?:public|meta|private)[ \t]+)*import[ \t]+"
                              r"(?:all[ \t]+)?(?:Lean|Qq)(?:\.[\w.']+)?[ \t]*$"),
}
IMPORT = re.compile(r"(?m)^[ \t]*(?:(?:public|meta|private)[ \t]+)*import[ \t]+(?:all[ \t]+)?([\w.']+)")
NEXT_CMD = re.compile(r"(?m)^(?=[^\s|)\]}])")
# words that only appear in code, searched after quotations are blanked out
CODE = re.compile(r"\bdo\b|←|\blet\b|\bmatch\b|\bif\b|\bthrow\w*|\bMacro\.|\bwithRef\b"
                  r"|\breturn\b|\bpure\b|\bmk[A-Z]\w*|\bfor\b|\.get[A-Z]\w*|\bSyntax\.")
# a `do` block (optionally `return`/`pure`) wrapping nothing but quotations is still a template
TRIVIAL = re.compile(r"\bdo\b|\breturn\b|\bpure\b")


def blank_quotations(body):
    """Replace `( ... ) syntax quotations by spaces (paren balanced)."""
    out, i = [], 0
    while (j := body.find("`(", i)) >= 0:
        out.append(body[i:j])
        depth, k = 1, j + 2
        while depth and k < len(body):
            depth += (body[k] == "(") - (body[k] == ")")
            k += 1
        i = k
    out.append(body[i:])
    return "".join(out)


def bodies(src, pat):
    for m in pat.finditer(src):
        nxt = NEXT_CMD.search(src, m.end())
        yield src[m.start():nxt.start() if nxt else len(src)]


def survey_file(path):
    src = clean(path.read_text(errors="replace"))
    sites = Counter()
    for name, pat in SIGNALS.items():
        if name in ("macro", "macro_rules"):
            for body in bodies(src, pat):
                rest = blank_quotations(body)
                kind = "proc" if CODE.search(TRIVIAL.sub(" ", rest)) else "decl"
                if kind == "decl" and TRIVIAL.search(rest):
                    sites["template_in_do"] += 1
                sites[f"{name}_{kind}"] += 1
        else:
            sites[name] += len(pat.findall(src))
    return src, +sites, IMPORT.findall(src)


# signals that need user Lean code to run during elaboration with semantic effect
EXEC = ("macro_proc", "macro_rules_proc", "elab", "simproc", "run", "initialize")
COLS = ["notation", "notation3", "syntax", "macro_decl", "macro_rules_decl", "macro_proc",
        "macro_rules_proc", "template_in_do", "elab", "simproc", "run", "initialize", "metadef", "delab",
        "import_lean", "eval", "native_decide"]

# --- vocabulary censuses -----------------------------------------------------
COMMAND = re.compile(r"(?m)^" + MODS + r"([#a-z_][\w#]*)")
ATTR_BLOCK = re.compile(r"@\[([^\]\n]*)\]|(?m:^attribute\s*\[([^\]\n]*)\])")
ATTR_NAME = re.compile(r"(?:^|,)\s*(?:(?:local|scoped)\s+)?([a-z_][\w.]*)")
TACTIC_LINE = re.compile(r"(?m)^[ \t]+(?:[·.]\s*|<;>\s*|(?:case|next)\b[^\n]*?=>\s*)*"
                         r"([a-z_][\w]*[!?]?)(?!\s*:=)(?![\w.'])")
TACTIC_INLINE = re.compile(r"(?:\bby|<;>|;)[ \t]+([a-z_][\w]*[!?]?)(?![\w.'])")


def census(src, commands, attrs, tactics):
    for m in COMMAND.finditer(src):
        commands[m[1]] += 1
    for m in ATTR_BLOCK.finditer(src):
        for a in ATTR_NAME.finditer(m[1] or m[2] or ""):
            attrs[a[1]] += 1
    for pat in (TACTIC_LINE, TACTIC_INLINE):
        for m in pat.finditer(src):
            tactics[m[1]] += 1


# --- corpora -----------------------------------------------------------------
# (name, base dir, module-tree roots, infra path prefixes)
# "infra" = directories whose purpose is to define tactics/meta tooling.
S = ROOT
CORPORA = [
    ("Init", LEAN / "src", ["Init"], ()),
    ("Std", LEAN / "src", ["Std"], ()),
    ("Mathlib", S / "arena-mathlib", ["Mathlib"],
     ("Mathlib/Tactic", "Mathlib/Lean", "Mathlib/Util", "Mathlib/Testing", "Mathlib/Init.lean",
      "Mathlib/Tactic.lean")),
    ("Mathlib-Archive", S / "arena-mathlib", ["Archive", "Counterexamples"], ()),
    ("Batteries", S / "leap-batteries", ["Batteries"],
     ("Batteries/Tactic", "Batteries/Lean", "Batteries/Util", "Batteries/Linter",
      "Batteries/CodeAction")),
    ("Aesop", S / "leap-aesop", ["Aesop"], ("Aesop",)),
    ("Cedar", S / "arena-cedar/cedar-lean", ["Cedar"], ()),
    ("Cslib", S / "arena-cslib", ["Cslib"], ()),
    ("ConLeche", S / "arena-con-leche", ["ConLeche"], ()),
    ("NavierStokes-Euler", S / "arena-navier-stokes-euler", ["NavierStokes", "Euler"], ()),
    ("Carleson", S / "leap-carleson", ["Carleson"], ()),
    ("FLT", S / "leap-flt", ["FLT"], ()),
    ("PFR", S / "leap-pfr", ["PFR"], ()),
    ("PNT", S / "leap-pnt", ["PrimeNumberTheoremAnd"], ()),
    ("SphereEversion", S / "leap-sphere-eversion", ["SphereEversion"], ()),
    ("ConNF", S / "leap-con-nf", ["ConNF"], ()),
    ("Aeneas", S / "aeneas/backends/lean", ["Aeneas"], ()),
    ("CompPoly", S / "comppoly", ["CompPoly"], ()),
    ("CompStark", S / "compstark", ["CompStark"], ()),
]


def files_of(base, roots):
    out = {}
    for root in roots:
        top = base / (root + ".lean")
        paths = ([top] if top.exists() else []) + sorted((base / root).rglob("*.lean"))
        for p in paths:
            rel = p.relative_to(base).as_posix()
            out[rel[:-5].replace("/", ".")] = (rel, p)
    return out


def closure(edges, seeds):
    seen, queue = set(seeds), list(seeds)
    while queue:
        for t in edges.get(queue.pop(), ()):
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return seen


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta_rows, detail_rows = [], []
    vocab = defaultdict(lambda: (Counter(), Counter(), Counter()))
    file_vocab = defaultdict(lambda: (Counter(), Counter(), Counter()))
    for name, base, roots, infra in CORPORA:
        files = files_of(base, roots)
        if not files:
            print(f"missing corpus: {name}", file=sys.stderr)
            continue
        part = {"content": Counter(), "infra": Counter()}
        fcount = {"content": Counter(), "infra": Counter()}
        nfiles = Counter()
        reverse, exec_mods, content = defaultdict(set), set(), set()
        for mod, (rel, path) in files.items():
            src, sites, deps = survey_file(path)
            kind = "infra" if any(rel == p or rel.startswith(p.rstrip("/") + "/") or rel == p
                                  for p in infra) else "content"
            nfiles[kind] += 1
            part[kind].update(sites)
            fcount[kind].update(sites.keys())
            for dep in deps:
                reverse[dep].add(mod)
            n_exec = sum(sites[k] for k in EXEC)
            if kind == "content":
                content.add(mod)
                if n_exec:
                    exec_mods.add(mod)
                    detail_rows.append([name, rel, n_exec,
                                        " ".join(f"{k}={sites[k]}" for k in EXEC if sites[k])])
                cmds, attrs, tacs = Counter(), Counter(), Counter()
                census(src, cmds, attrs, tacs)
                for total, per_file, got in zip(vocab[name], file_vocab[name],
                                                (cmds, attrs, tacs)):
                    total.update(got)
                    per_file.update(got.keys())
        tainted = closure(reverse, exec_mods) & content
        for kind in ("content", "infra"):
            if not nfiles[kind]:
                continue
            row = [name, kind, nfiles[kind]]
            for col in COLS:
                row += [fcount[kind][col], part[kind][col]]
            exec_files = len(exec_mods) if kind == "content" else ""
            row += [exec_files, len(tainted) if kind == "content" else ""]
            meta_rows.append(row)

    with (OUT / "meta_usage.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        header = ["corpus", "part", "files"]
        for col in COLS:
            header += [col + "_files", col + "_sites"]
        w.writerow(header + ["exec_files", "exec_files_or_importers"])
        w.writerows(meta_rows)
    with (OUT / "exec_content_files.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["corpus", "file", "exec_sites", "breakdown"])
        w.writerows(sorted(detail_rows, key=lambda r: (r[0], -r[2], r[1])))
    for idx, label in enumerate(("commands", "attributes", "tactics")):
        with (OUT / f"vocab_{label}.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["corpus", "token", "sites", "files"])
            for name in vocab:
                for tok, n in vocab[name][idx].most_common(400):
                    w.writerow([name, tok, n, file_vocab[name][idx][tok]])


if __name__ == "__main__":
    main()
