"""Compile the historical guard diagnostic from the post-hoc sensitivity CSV."""
from pathlib import Path
import csv
import subprocess

here = Path(__file__).resolve().parent
with (here.parent/"analysis/guard_boundary_results.csv").open() as f:
    rows = [r for r in csv.DictReader(f) if r["near"]=="True"]
assert len(rows)==3
lines = [r"""\documentclass[tikz,border=6pt]{standalone}
\usepackage[T1]{fontenc}
\begin{document}
\begin{tikzpicture}[x=.82cm,y=.72cm,font=\small]
\fill[gray!12] (4,0.45) rectangle (7,3.6);
\draw[dashed] (5,.45)--(5,3.6);
\node[anchor=west,font=\bfseries] at (-4,4.1){Historical replacements in the 4--7 point loss band};
\draw (2,.45)--(9,.45);
\foreach \x in {2,...,9}{\draw (\x,.45)--(\x,.3) node[below]{\x};}
\node at (5.5,-.55){Accuracy loss (percentage points)};
"""]
for i,row in enumerate(rows):
    y = 3-i
    pair = r"v4 $\to$ Tess." if row["old"]=="rapid_v4" else r"Tess. $\to$ Easy"
    lines.append(r"\node[anchor=west] at (-4,%d){%s, %s};" % (y,row["population"],pair))
    lines.append(r"\draw[blue!45!black,very thick] (%s,%d)--(%s,%d); \fill (%s,%d) circle (2.3pt);" %
                 (row["loss_pp_lo"],y,row["loss_pp_hi"],y,row["loss_pp"],y))
lines.append(r"\end{tikzpicture}\end{document}")
(here/"guard_boundary_figure.tex").write_text("\n".join(lines)+"\n")
subprocess.run(["pdflatex","-interaction=batchmode","-halt-on-error","guard_boundary_figure.tex"],cwd=here,check=True)
