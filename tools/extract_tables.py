#!/usr/bin/env python3
"""Write the paper's tables as CSV files, straight from the manuscript source, so that the numbers in results/tables are
exactly the printed ones.

    python3 tools/extract_tables.py MANUSCRIPT.tex OUTDIR

For every table with a \\label{tab:...}: OUTDIR/<label>.csv (header row as printed; LaTeX turned into plain text; an empty
first cell filled down from the row above, so that every row names its material; footnote marks moved to a 'notes'
column; cells still being computed left empty with 'pending' in 'notes') and one OUTDIR/README.md with every caption and
footnote. Rows that only announce pending results are listed in the README, not in the CSV. Standard library only.
"""
import csv
import os
import re
import sys

GREEK = {"Delta": "Δ", "delta": "δ", "kappa": "κ", "lambda": "λ", "beta": "β", "varepsilon": "ε", "Phi": "Φ",
         "perp": "⊥", "pm": "±", "le": "≤", "ge": "≥", "AA": "Å", "sim": "~"}


def plain(t):
    """LaTeX fragment -> plain text (only the constructs the manuscript's tables use)."""
    t = re.sub(r"\\footnotemark\[\d+\]", "", t)
    t = re.sub(r"\\pending\{[^{}]*\}", "", t)
    t = re.sub(r"\\(?:mathrm|rm|text|emph|textit|textbf)\{([^{}]*)\}", r"\1", t)
    t = t.replace(r"{\rm eff}", "eff").replace(r"\rm ", "")
    t = re.sub(r"\$_(\d)\$", r"\1", t)                       # chemical subscripts: BaTiO$_3$ -> BaTiO3
    t = re.sub(r"Table~\\ref\{tab:([^{}]*)\}", r"table_\1.csv", t)
    t = re.sub(r"Sec\.~\\ref\{sec:([^{}]*)\}", r"paper section '\1'", t)
    t = re.sub(r"\\cite\{([^{}]*)\}", r"[\1]", t)
    t = re.sub(r"\\ref\{([^{}]*)\}", r"\1", t)
    t = t.replace(r"^\circ", "°").replace(r"\circ", "°")
    t = re.sub(r"\\(" + "|".join(sorted(GREEK, key=len, reverse=True)) + r")(?![A-Za-z])\s*", lambda m: GREEK[m.group(1)], t)
    t = t.replace(r"\fe", "f").replace(r"\,", " ").replace(r"\%", "%").replace("~", " ")
    t = t.replace("---", "—").replace("--", "–")
    t = re.sub(r"\^\{([^{}]*)\}", r"^\1", t)
    t = re.sub(r"_\{([^{}]*)\}", r"_\1", t)
    t = t.replace("$", "").replace("{", "").replace("}", "").replace("\\", "")
    return re.sub(r"\s+", " ", t).strip()


def marks(cell):
    m = re.findall(r"\\footnotemark\[(\d+)\]", cell)
    notes = ["note " + "abcdefgh"[int(i) - 1] for i in m]
    if r"\pending" in cell:
        notes.append("pending")
    return notes


def tables(src):
    for m in re.finditer(r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", src, re.S):
        body = m.group(1)
        lab = re.search(r"\\label\{(tab:[^{}]*)\}", body)
        if not lab:
            continue
        cap = re.search(r"\\caption\{(.*?)\}\s*\\label", body, re.S)
        tab = re.search(r"\\begin\{tabular\}\{[^{}]*\}(.*?)\\end\{tabular\}", body, re.S)
        foot = re.findall(r"\\footnotetext\[(\d+)\]\{(.*?)\}\s*(?=\\footnotetext|\\end\{table|\Z)", body, re.S)
        yield lab.group(1), plain(cap.group(1)) if cap else "", tab.group(1), foot


def main(texf, outdir):
    src = open(texf, encoding="utf-8").read()
    os.makedirs(outdir, exist_ok=True)
    readme = ["# Tables of the paper as CSV", "",
              f"Written by tools/extract_tables.py from the manuscript source ({os.path.basename(texf)}); the numbers are the printed",
              "ones. In each CSV an empty first cell is filled down from the row above, footnote marks are in the 'notes' column,",
              "and cells still being computed are empty with 'pending' in 'notes'.", ""]
    for lab, cap, tab, foot in tables(src):
        rows, pend, last = [], [], ""
        for raw in re.split(r"\\\\", tab):
            raw = raw.replace(r"\hline", "").strip()
            if not raw:
                continue
            if raw.startswith(r"\multicolumn"):
                pm = re.search(r"\\pending\{(.*?)\}\}\s*$", raw, re.S)
                pend.append(plain(pm.group(1)) if pm else plain(raw))
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)&", raw)]
            notes = sorted({n for c in cells for n in marks(c)})
            txt = [plain(c) for c in cells]
            if not rows:                                   # header
                txt[0] = txt[0] or "material"
                rows.append(txt + ["notes"]); continue
            if txt[0]:
                last = txt[0]
            else:
                txt[0] = last
            rows.append(txt + ["; ".join(notes)])
        name = lab.replace("tab:", "table_") + ".csv"
        with open(os.path.join(outdir, name), "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(rows)
        readme += [f"## {name} ({lab})", "", cap, ""]
        for i, t in foot:
            readme.append(f"- note {'abcdefgh'[int(i) - 1]}: {plain(t)}")
        for p in pend:
            readme.append(f"- not yet in the table: {p}")
        readme.append("")
        print(f"{name}: {len(rows) - 1} rows")
    open(os.path.join(outdir, "README.md"), "w", encoding="utf-8").write("\n".join(readme))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
