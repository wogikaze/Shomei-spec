#!/usr/bin/env python3
"""Rank tactics, attributes and commands from survey.py output.

usage: rank.py <out dir>
Reads vocab_*.csv and meta_usage.csv, writes rank_*.csv and prints a summary.
The tactic vocabulary below is curated by hand: tokens outside it are ignored,
so shares are relative to this vocabulary, not to all proof steps.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

OUT = Path(sys.argv[1])

# corpora that use libraries rather than define tactics
USERS = ["Cedar", "Cslib", "ConLeche", "NavierStokes-Euler", "Carleson", "FLT", "PFR", "PNT",
         "SphereEversion", "ConNF", "CompPoly", "CompStark"]
GROUPS = {"Mathlib": ["Mathlib"], "users": USERS}

TACTICS = {
    "structure": """exact refine apply intro intros rintro have obtain rcases let show change
        suffices calc constructor use exists existsi left right exfalso contradiction absurd
        assumption rfl symm trans congr congr! congrm ext ext1 funext cases induction by_cases
        by_cases! by_contra by_contra! contrapose contrapose! split split_ifs subst subst_vars
        specialize replace set clear revert generalize unfold delta classical infer_instance
        all_goals any_goals first try repeat iterate swap on_goal pick_goal rotate_left
        rotate_right case next conv conv_lhs conv_rhs enter arg nth_rw nth_rewrite choose choose!
        lift wlog convert convert! apply_fun exacts rename_i rename haveI letI injection inhabit
        nofun nomatch trivial done skip refine_lift and_intros peel rsuffices apply_rules
        solve_by_elim exact_mod_cast mod_cast filter_upwards tfae_have tfae_finish fin_cases
        interval_cases nontriviality borelize subsingleton clear_value introv""",
    "rewrite": """rw rwa rewrite erw grw simp simpa simp_all simp_rw dsimp norm_cast push_cast
        push_neg push pull zify qify field_simp ring_nf simp_arith beta_reduce whnf reduce
        unfold_let simp_wf ac_nf""",
    "decision": """ring ring1 abel group noncomm_ring module linarith nlinarith positivity
        norm_num norm_num1 omega lia grind decide native_decide bv_decide tauto aesop aesop_cat
        cat_disch fun_prop continuity measurability bound finiteness linear_combination polyrith
        cutsat gcongr ac_rfl field itauto compute_degree monicity slice_lhs slice_rhs monoidal
        bicategory cfc_tac cfc_cont_tac volume_tac aesop_mat algebraize mfld_set_tac
        decreasing_tactic""",
}
KIND = {tok: kind for kind, toks in TACTICS.items() for tok in toks.split()}


def load(label):
    table = {}
    with (OUT / f"vocab_{label}.csv").open() as f:
        for r in csv.DictReader(f):
            table.setdefault(r["corpus"], {})[r["token"]] = (int(r["sites"]), int(r["files"]))
    return table


def grouped(table, corpora, keep=None):
    sites, files = Counter(), Counter()
    for c in corpora:
        for tok, (s, f) in table.get(c, {}).items():
            if keep is None or tok in keep:
                sites[tok] += s
                files[tok] += f
    return sites, files


def main():
    tactics, attrs, cmds = load("tactics"), load("attributes"), load("commands")
    with (OUT / "rank_tactics.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group", "rank", "tactic", "kind", "sites", "files", "share", "cumulative"])
        for group, corpora in GROUPS.items():
            sites, files = grouped(tactics, corpora, KIND)
            total, acc = sum(sites.values()), 0
            print(f"== tactics / {group}: {total} sites in vocabulary")
            for rank, (tok, n) in enumerate(sites.most_common(), 1):
                acc += n
                w.writerow([group, rank, tok, KIND[tok], n, files[tok],
                            f"{n / total:.4f}", f"{acc / total:.4f}"])
                if rank in (5, 10, 20, 30, 40, 50, 60, 80, 100):
                    print(f"   top {rank:3d}: {acc / total:6.1%}")
            for kind in TACTICS:
                n = sum(v for t, v in sites.items() if KIND[t] == kind)
                print(f"   {kind:10s}: {n / total:6.1%}")
    for label, table in (("attributes", attrs), ("commands", cmds)):
        with (OUT / f"rank_{label}.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["group", "rank", "token", "sites", "files"])
            for group, corpora in GROUPS.items():
                sites, files = grouped(table, corpora)
                for rank, (tok, n) in enumerate(sites.most_common(150), 1):
                    w.writerow([group, rank, tok, n, files[tok]])
                print(f"== {label} / {group}: " + " ".join(
                    f"{t}:{n}/{files[t]}" for t, n in sites.most_common(45)))
    with (OUT / "meta_usage.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["part"] == "content"]
    users = [r for r in rows if r["corpus"] in USERS]
    print("== users total files", sum(int(r["files"]) for r in users),
          "exec files", sum(int(r["exec_files"]) for r in users),
          "exec+importers", sum(int(r["exec_files_or_importers"]) for r in users))
    for col in ("notation", "notation3", "syntax", "macro_decl", "macro_rules_decl",
                "template_in_do", "macro_proc", "macro_rules_proc", "elab", "simproc", "run",
                "initialize", "delab", "native_decide", "eval"):
        print(f"   {col:18s} files={sum(int(r[col + '_files']) for r in users):5d}"
              f" sites={sum(int(r[col + '_sites']) for r in users):5d}")


if __name__ == "__main__":
    main()
