"""Render S40 and the A6 time rows from verified tables."""

from audit import ROOT
from ledger import table

target = ROOT / "manuscript_unified/supplementary"
out = []


def emit(s):
    out.append(s)


def begin(header):
    emit(
        r"\begin{center}\small\setlength{\tabcolsep}{4pt}\begin{tabular}{@{}l"
        + "r" * header.count("&")
        + r"@{}}\toprule"
    )
    emit(header + r"\\\midrule")


def line(*cells):
    emit(" & ".join(map(str, cells)) + r" \\")


def end():
    emit(r"\bottomrule\end{tabular}\end{center}")


def label(q):
    a, b, *c = q.split("_")
    return (
        {"fact": "FACT", "doc": "Doc", "reuse": "REUSE"}[a]
        + " "
        + b[0]
        + r"$\to$"
        + b[1]
        + (" " + c[0].replace("99", "") if c else "")
    )


def fmt(x):
    return f"{float(x):.2f}".rstrip("0").rstrip(".")


def interval(x):
    return "$[" + f"{float(x['lo_pp']):.2f},{float(x['hi_pp']):.2f}" + "]$"


def render():
    import csv
    with (ROOT/"round7/matrix.csv").open() as f:
        matrix=list(csv.DictReader(f))
    emit(r"""\clearpage
\section*{S40. Which regressions survive a confidence screen?}
\noindent\textbf{A. One pooled budget per direction.} We compare expected regression hits at $k=\mathrm{round}(Q/5)$, sharing ties uniformly. C ranks by incumbent confidence. H2/H4 probe the incumbent and T2/T4 probe both readers. GRC5 uses five views. G and L are the two screens in panel B. Dashes mean unavailable paired scores. The final columns compare Joint T4 alone with C.""")
    for idx,block in enumerate([matrix[:7],matrix[7:]]):
        if idx:
            emit(r"\par\noindent\textbf{Paired perturbation controls.} These eight conditions reuse the same 33 physical IDs. Joint T4 loses once, ties twice and gains five times. We keep them outside the seven-direction total.")
        begin(r"Queue & $Q$ & $R$ & $k$ & C & H2 & H4 & T2 & T4 & GRC5 & G & L & T4 $-$ C & Outcome")
        for row in block:
            diff=float(row["Joint4"])-float(row["OldConf"])
            line(label(row["queue"]),row["Q"],row["R"],row["k"],
                 *(fmt(row[m]) if row[m] else "---" for m in
                   ("OldConf","H2","H4","Joint2","Joint4","GRC5","Gate50","S19c")),
                 "$"+fmt(diff)+"$", "loss" if diff<0 else "gain" if diff>0 else "tie")
        end()
    emit(r"""\noindent\textbf{Counting rule.} Joint T4 retrieves fewer regressions on six of seven directions (142 vs.\ 174 summed hits). Small and Medium in reverse share a change set. Totals count occurrences across overlapping directions. Five queues support all four depth scores, giving 16 losses, zero ties and four gains in 20 comparisons. Adding the three available GRC5 comparisons gives 19 losses in 23. This retrospective inventory is descriptive. The two 99-slot allocations of the 503-change queue remain in S39 only as sensitivities. We do not pool screens or perturbations with the depth comparisons.
\paragraph{Why a fixed budget matters.} Let $R_k,F_k,D_k$ count regressions, fixes and double failures reviewed. Because $R_k+F_k+D_k=k$, moving slots away from fixes helps only if double failures absorb fewer slots than were freed. At 68 reviews, T4 relative to C changes $(F_k,D_k)$ by $(-6,+22)$ forward and $(-29,+39)$ in reverse. The next panel traces individual hits through screening.""")
    emit(r"""\clearpage
\section*{S40 (continued). Retention, overlap and query counts}
\noindent\textbf{B. Fixed 50\% screen G versus the S19c rule L.} Rank by decreasing incumbent confidence. G keeps exactly $\lceil Q/2\rceil$ (input order for boundary ties, none split here). L keeps the first $2k$ including all boundary ties. Rank survivors by incumbent T4 times one minus candidate T4, sharing final ties uniformly. Full uses all $Q$. Loss counts regressions discarded before probing. Overlap counts regressions found only by C, by both C and G, or only by G. Calls are additional OCR queries in Full/G/L order, summed from per-field records for FACT and upper bounds of 26 per probed field for Doc.""")
    methods = {(x["queue"], x["method"]): x for x in table("methods")}
    common = {(x["queue"], x["A"], x["B"]): x for x in table("overlap")}
    begin(
        r"Queue & $k$ & $R$ & G kept & Loss & C only & Both & G only & Full & G & L & Calls (Full/G/L)"
    )
    for row in table("queues")[4:]:
        q = row["queue"]
        z = common[q, "OldConf", "Gate50"]
        a = [methods[q, m] for m in ("JointT4", "Gate50", "S19c")]
        line(
            label(q),
            row["k"],
            row["R"],
            row["kept"],
            row["dropped"],
            *(fmt(z[m]) for m in ("A_only", "both", "B_only")),
            *(fmt(x["hits"]) for x in a),
            "/".join(x["extra_calls"] for x in a),
        )
    end()
    emit(r"""\noindent In C11 the full and half screens retrieve the same regression sets in both directions shown. With Small as incumbent, L finds one more than G for 312 fewer calls. With v5, G finds one more than L for 312 additional calls. The value of that extra hit must exceed the cost of those calls to justify the difference under equal query prices. For Doc v5 to Medium, all three retrieve the same 25 regressions, although the reviewed sets differ. S35 measures a separate, exact schedule that preserves all weights. We did not time these screens.

\paragraph{DocXPand matched vocabulary.} Entries are reviewed regressions/fixes/double failures. Intervals are paired differences in recall percentage points at 68 reviews. J uses base confidence on both readers. G drops 6/83 (7.2\%) forward and 20/77 (26.0\%) in reverse.""")
    boot = {
        (x["queue"], x["method"], x["vs"]): x
        for x in table("bootstrap")
        if x["budget"] == "fixed"
    }
    begin(
        "Queue & G slots & J slots & G minus C & G minus Full & G minus L & J minus C & J minus Full"
    )
    for q in ["doc_SM", "doc_MS"]:
        line(
            label(q),
            *(
                "/".join(fmt(methods[q, m][k]) for k in ["hits", "F_slots", "D_slots"])
                for m in ["Gate50", "J_CONF"]
            ),
            *(
                interval(boot[q, m, k])
                for m, k in [
                    ("Gate50", "OldConf"),
                    ("Gate50", "JointT4"),
                    ("Gate50", "S19c"),
                    ("J_CONF", "OldConf"),
                    ("J_CONF", "JointT4"),
                ]
            ),
        )
    end()
    emit(
        r"""\noindent Each of 10,000 paired draws samples 1,568 whole scenes or 33 physical IDs with replacement, including clusters without changes. We rebuild queues and screens with multiplicity. The seed is 20270301 plus the cluster count, shared across conditions within each dataset. All Doc draws here were valid. Limits are pointwise 2.5th and 97.5th percentiles without multiplicity correction. The accompanying tables also recalculate budgets at the nearest 20\% in each draw."""
    )
    emit(r"""\clearpage
\section*{S40 (continued). Cluster diagnostics and boundaries}
\noindent\textbf{C. Fixed-budget FACT resampling.} Each ID contributes its six fields together. Exclude draws without regressions or enough survivors to fill $k$. We withhold inferential intervals for fewer than ten event IDs. The ranges below are descriptive bootstrap diagnostics (recall pp) for all cells, including sparse ones.""")
    begin(r"Queue & Event IDs & Valid draws & G minus C & G minus Full & G minus L")
    for row in table("queues")[7:]:
        q = row["queue"]
        a = [boot[q, "Gate50", k] for k in ("OldConf", "JointT4", "S19c")]
        line(label(q), a[0]["event_clusters"], a[0]["valid"], *map(interval, a))
    end()
    emit(r"""\paragraph{Scene and layout dependence.} We estimate a separate one-way random-effects ICC on binary regression incidence over all 1,800 test fields. With $n$ fields in $g$ clusters, $n_0=(n-\sum_i n_i^2/n)/(g-1)$ and ICC $=(MS_B-MS_W)/(MS_B+(n_0-1)MS_W)$. Forward/reverse estimates are 0.216/$-0.052$ by scene (214 of 1,568 scenes repeat) and 0.025/0.039 by layout (nine groups). The negative moment estimate is untruncated. Each direction has only one regression per affected scene, so these estimates do not describe within-scene dependence of regression hits.

\paragraph{Field composition in 366 validation-unseen scenes.} MRZ contributes 718 of 1,045 changes (68.7\%) and 3 of 24 regressions (12.5\%). Number, birth and expiry fields contribute 14/239, 6/40 and 1/48 regressions per change. The crude MRZ versus other odds ratio is 0.061. Fields and layout sides are unbalanced. A uniform draw of 209 changes without replacement has hypergeometric mean 4.8 and central 95\% range [1,9] hits. No ranking was measured on this extension. For planning only, assume independent events with paired discordance probabilities $0.12$ and $0.12+\Delta$. Averaging a two-sided exact McNemar test at 5\% over the binomial discordance count for 24 events gives 21.1\% power at $\Delta=0.20$ and 80\% at 48.3\,pp. The latter ranges from 40.0 to 58.0\,pp if the first probability ranges from 0.05 to 0.20.

\paragraph{Paired ROC sensitivity (S18).} On Shared, compare each correct score with each error (half credit for ties) and subtract confidence placements from T4 placements. Center row and column means by the overall difference and sum by ID, dividing by 1,474 and 18 respectively to obtain $u_i,v_i$. The clustered placement variance (Obuchowski, Biometrics 53, 1997, 567--578) is $\frac{316}{315}\sum u_i^2+\frac{14}{13}\sum v_i^2+2\frac{319}{318}\sum u_i v_i$. At $-22.73$\,pp, SE is 8.67\,pp. The statistic $-2.623$ gives raw two-sided $p=0.0211$ with 13 df and $0.0087$ under a normal reference. Neither replaces the adjusted bootstrap and jackknife results ($p_H=0.0040$ and $0.0696$).

\paragraph{Geometry (A3).} Matching frozen image digests, field order, layouts, scenes and padded box dimensions gave projected widths $48w/h$ of 113.3--280.9 pixels. All 140 Medium string changes and 946 T4 shifts among 1,660 unchanged strings occur below 320. The wider stratum is empty, so no between-stratum test is defined.""")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(render(), end="")
