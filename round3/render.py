"""Generate the supplement from verified Round 3 comparisons."""

from validate import HERE, REP, read, ref


def render():
    pages = []
    put = pages.append

    def table(header):
        put(
            r"\begin{center}\small\setlength{\tabcolsep}{5pt}\begin{tabular}{@{}l"
            + "r" * header.count("&")
            + r"@{}}\toprule"
        )
        put(header + r"\\\midrule")

    def row(*cells):
        put(" & ".join(map(str, cells)) + r" \\")

    def end():
        put(r"\bottomrule\end{tabular}\end{center}")

    tags = ["S_to_M", "M_to_S", "v5_to_M"]
    names = [r"S$\to$M", r"M$\to$S", r"v5$\to$M"]
    p = ref["phase1B_purge_val_scenes"]
    d = read(HERE / "out/tails.json")
    put(r"""\clearpage
\section*{S41. Sensitivity of fixed-budget review}
\noindent\textbf{A. Observed DocXPand queues.} S and M denote Small and Medium. C ranks by incumbent confidence, E by low incumbent entropy and J by Joint T4. We exclude the 481 \emph{test} fields from 433 scenes shared with validation. This leaves 1,319 fields on 1,135 scenes across the same nine layouts. S33c instead removes 485 \emph{validation} rows for fitting. Neither exercise establishes independence from the layouts. In a separate check we remove only the 64 out-of-frame boxes, leaving 1,736 fields. Positive gaps favor C.""")
    table(
        r"Restriction & Pair & Changes $Q$ & Regressions $R$ & Reviews $k$ & C hits & E hits & J hits & C minus J (pp)"
    )
    for title, subset in [
        ("Exclude shared scenes", None),
        ("In frame, 20\\%", "pct20"),
        ("In frame, fixed count", "fixed_k"),
    ]:
        for tag, name in zip(tags, names):
            z = p[tag] if subset is None else ref["phase1B_in_frame_only"][tag][subset]
            a, e, j = [
                z["methods"][m]["hits"] for m in ["OldConf", "LowEnt", "JointT4"]
            ]
            row(
                title,
                name,
                z["Q"],
                z["R"],
                z["k"],
                int(a),
                int(e),
                int(j),
                f"${100 * (a - j) / z['R']:+.2f}$",
            )
    end()
    put(
        r"""\paragraph{Paired resampling after scene exclusion.} Each draw samples 1,135 intact scenes with replacement, including those without changes. Rebuild the queue and both rankings at 50 reviews or the nearest 20\% of that draw. All 10,000 draws per comparison were usable (seeds 20270305 forward and 20270306 reverse). The observed recall difference is $100(C-J)/R$ in percentage points. The mean over resamples can differ because each resample changes the ordering boundary and the regression count."""
    )
    table(
        r"Pair & Budget & Observed & Bootstrap mean & Pointwise 95\% limits & Zero gaps & Strict tail & Inclusive tail"
    )
    for tag, name in zip(tags[:2], names[:2]):
        z = p[tag]
        for key, label in [("k50", "50"), ("pct20", r"20\%")]:
            r = d[f"boot_{tag}_{key}"]
            delta = (
                z["methods"]["OldConf"]["recall_pp"]
                - z["methods"]["JointT4"]["recall_pp"]
            )
            row(
                name,
                label,
                f"{delta:+.2f}",
                f"{r['mean_pp']:+.2f}",
                f"$[{r['lo_pp']:+.2f},{r['hi_pp']:+.2f}]$",
                r["zeros"],
                f"{r['strict_tail']:.4f}",
                f"{r['inclusive_tail']:.4f}",
            )
    end()
    put(r"""\noindent The strict bootstrap sign tail is $\min(1,2(1+\min(n_{<0},n_{>0}))/(B+1))$. The inclusive version counts zero gaps in both tails. Both are exploratory summaries without multiplicity correction. Neither is a test of equivalence. For comparison, on the complete 68-review queues the observed C minus J gaps are 19.28 and 12.99\,pp. The separate resampling means of 18.08 and 14.04\,pp do not replace them.

\paragraph{Allocation at fixed volume (S39).} For the same 503 v5 to Medium changes, pooled C/E/J yields 26/31/25 hits at 101 reviews and 24/31/25 at 99. Assigning those 99 reviews to layouts in advance yields 10/11/16. A quota changes who competes for a slot even when the reviewer workload stays fixed.""")
    put(r"""\clearpage
\section*{S41 (continued). Deleting one layout at a time}
\noindent\textbf{B. Observed sensitivity.} Delete a layout, then rank the remaining eight together. No model is fitted. Circles show the nearest 20\% of remaining changes, squares the full-queue review count (68 for both S/M directions, 101 for v5 to M). The same remaining regressions are used at both budgets. Negative values favor Joint T4. Each panel shows OldConf minus Joint T4 recall in percentage points.
\begin{center}
\begin{tikzpicture}[x=1mm,y=1.25mm,font=\small]
\definecolor{inkblue}{HTML}{175878}
\definecolor{brick}{HTML}{A13F23}
\fill[orange!12] (-13,-20.2) rectangle (229,-15.3);""")
    l = ref["phase1B_leave_one_layout_out"]
    for j, (tag, name) in enumerate(zip(tags, names)):
        put(r"\begin{scope}[xshift=" + str(j * 80) + "mm]")
        put(r"\node[font=\small\bfseries] at (34,7) {" + name + r"};")
        for tick in [-20, -10, 0, 10, 20]:
            x = (tick + 20) * 1.5
            put(
                r"\draw["
                + ("black!60" if tick == 0 else "black!16")
                + f"] ({x},2) -- ({x},-50);"
            )
            put(
                r"\node[font=\footnotesize] at ("
                + str(x)
                + r",-53) {$"
                + str(tick)
                + r"$};"
            )
        for i, z in enumerate(l[tag]):
            y = -2 - 5.25 * i
            x, u = [
                round((20 + z[k]) * 1.5, 3)
                for k in ["k20_C_minus_JT4_pp", "fk_C_minus_JT4_pp"]
            ]
            if j == 0:
                put(r"\node[anchor=east] at (-2," + str(y) + ") {L" + str(i + 1) + "};")
            put(rf"\draw[black!50] ({x},{y + 0.65}) -- ({u},{y - 0.65});")
            put(rf"\fill[inkblue] ({x},{y + 0.65}) circle (1mm);")
            put(rf"\fill[brick] ({u - 0.93},{y - 1.58}) rectangle ++(1.86,1.86);")
        put(r"\end{scope}")
    put(r"""\end{tikzpicture}
\end{center}
\noindent L4 (highlighted) contains all 64 out-of-frame boxes and 136 in-frame fields. Each entry below gives the remaining $Q/R$, the reduced $k$, then C/J hits at the reduced and fixed budgets.""")
    table(
        r"Omitted & S$\to$M $Q/R$ & $k$ & 20\% & 68 & M$\to$S $Q/R$ & $k$ & 20\% & 68 & v5$\to$M $Q/R$ & $k$ & 20\% & 101"
    )
    for i, layout in enumerate(
        [
            "ID TD1 A",
            "ID TD1 B",
            "ID TD2 A",
            "ID TD2 B",
            "PP TD3 A",
            "PP TD3 B",
            "PP TD3 C",
            "RP TD1",
            "RP TD2",
        ]
    ):
        cells = [f"L{i + 1}  {layout}"]
        for tag in tags:
            z = l[tag][i]
            cells.extend(
                [f"{z['Q']}/{z['R']}", z["k20"]]
                + [
                    f"{z[k + '_OldConf']:g}/{z[k + '_JointT4']:g}"
                    for k in ["k20", "fk"]
                ]
            )
        row(*cells)
    end()
    put(
        r"""\noindent Removing L4 changes the reverse gap from $-1.79$ at 36 reviews to $+3.57$ at 68, and the v5 to Medium gap from $-16.67$ at 62 to $+2.08$ at 101. L8 also reverses v5 to Medium at 20\% ($-2.70$). C leads in 9/9, 8/9 and 4/9 deletions at 20\%, versus 9/9, 9/9 and 8/9 at fixed counts. The remaining fixed-count comparison ties. These overlapping deletions cannot isolate clipping as a cause."""
    )
    put(r"""\clearpage
\section*{S41 (continued). Fusion and prospective sizing}
\noindent\textbf{C. Observed hits, no fitted labels.} For the first two screens retain the best half (round up) by confidence C or low entropy E. The third uses S19c's top $2k$ by C including ties. Rerank survivors by Joint T4 (J). The last two methods sum within-queue midranks of C or E and J with equal weights. Allocate boundary ties uniformly. These operational definitions recover all candidate hits.""")
    table(
        r"Pair & $Q$ & $R$ & $k$ & C & E & J & C half & E half & S19c & Rank C+J & Rank E+J"
    )
    cand = read(REP / "round3_cycle2_candidates.json")["cycle2_candidates"]
    keys = [
        "Q",
        "R",
        "k",
        "OldConf",
        "LowEnt",
        "JT4",
        "ConfG50",
        "EntG50",
        "S19c",
        "RankConfJT4",
        "RankEntJT4",
    ]
    for z in cand:
        row(z["pair"].replace("->", r"$\to$"), *(f"{z[k]:g}" for k in keys))
    row("Sum", *(f"{sum(r[k] for r in cand):g}" for k in keys))
    end()
    put(r"""\noindent \textbf{Decision.} We retain none of the five combinations for a claim of improved aggregate yield. Rank C+J finds 28 vs.\ 26 for C on v5 to Medium, but E finds 31 there. All totals are descriptive. The queues reuse fields, scenes and readers, including both directions of the same pair. They describe 314 regression occurrences, not 314 independent trials.

\paragraph{Counting checks.} In S37, 26 of 40 Small to Medium regressions preserve output length. The S37 classifier checks case and whitespace before comparing lengths. One equal-length case differs only in case, leaving 25 in the same-length substitution category and 14 length changes. Equal length alone does not identify an edit path. In A1, 1,559 images include 180 without field rows. In our projection, one image-only placeholder for each of these explains the 4,065 export rows versus 3,885 annotated fields. Removing 93 invalid and 70 outside fields leaves 3,722 fields across 1,379 images. For 24 events, the 48.33\,pp continuous planning threshold in S40 first passes at 48.4\,pp on a 0.1\,pp grid.

\paragraph{D. Simulation only.} For a future independent cohort, simulate 22 fields per cluster with a beta-binomial regression count (mean incidence $r$, intracluster correlation $\rho$). Conditional on regressions, paired gains and losses have probabilities $(d+0.10)/2$ and $(d-0.10)/2$. The ICC applies to incidence, not the conditional swaps. Each cell estimates rejection frequency (\%) for a 10\,pp gain with a two-sided 5\% cluster-linearized $t$ rule ($G-1$ df, 2,000 draws, seed 20270303).""")
    table(
        r"Scenario & $r$ & $\rho$ & $d$ & $G=33$ & 100 & 200 & 304 & 450 & MC SE at 304 / 450 (pp)"
    )
    for name, v in zip(
        ["Neutral", "Sparse, high ICC", "Balanced", "Degradation mix"],
        ref["phase2_simulation_power"]["regimes"].values(),
    ):
        a = v["params"]
        g = v["results_by_G"]
        row(
            name,
            a["p_reg"],
            a["icc_sim"],
            a["p_disc"],
            *(f"{g[k]['power_pct']:.2f}" for k in ["33", "100", "200", "304", "450"]),
            f"{g['304']['mc_se_pct']:.2f} / {g['450']['mc_se_pct']:.2f}",
        )
    end()
    put(
        r"""\noindent Fewer than two events count as no rejection. The simulation counts a nonzero estimate with zero estimated SE as a rejection, a concern in sparse cells. We propose a minimum of 304 independent templates and a contingency of 450, with a new design calculation if incidence is sparse. The adverse scenario misses 80\% at both sizes. These projections add no observed documents or external validation."""
    )
    return "\n".join(pages) + "\n"


if __name__ == "__main__":
    print(render(), end="")
