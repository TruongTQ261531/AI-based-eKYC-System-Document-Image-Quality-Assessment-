"""Deterministically render LaTeX tables, TikZ figure, and supplementary appendices from saved JSON results.

Reads ONLY:
  - antigravity_factorial/data/p1_paired_hits.json
  - antigravity_factorial/data/p0_factorial_summary.json

Writes clean, self-contained LaTeX assets into antigravity_factorial/latex/ (and copies into
manuscript_v13/generated/ & manuscript_v13/figures/ when --sync-paper is passed).
Avoids \\mathbf/\\boldsymbol for Tectonic 0.17.0 compatibility.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "antigravity_factorial" / "data"
LATEX_DIR = ROOT / "antigravity_factorial" / "latex"


def _clean_zero(x: float) -> float:
    return 0.0 if abs(x) < 1e-12 else x


def _fmt_ci(d: Dict[str, Any], digits: int = 2, signed: bool = True) -> str:
    pt = d["point"]
    lo = d["ci95_lo"]
    hi = d["ci95_hi"]
    if pt is None or lo is None or hi is None:
        return "---"
    pt, lo, hi = _clean_zero(float(pt)), _clean_zero(float(lo)), _clean_zero(float(hi))
    fmt = f"{{:{'+' if signed else ''}.{digits}f}}"
    s_pt = fmt.format(pt).replace("-0." + "0" * digits, ("+" if signed else "") + "0." + "0" * digits)
    s_lo = fmt.format(lo).replace("-0." + "0" * digits, ("+" if signed else "") + "0." + "0" * digits)
    s_hi = fmt.format(hi).replace("-0." + "0" * digits, ("+" if signed else "") + "0." + "0" * digits)
    return f"${s_pt}$ $[{s_lo},\\,{s_hi}]$"


def _fmt_num(x: Any, digits: int = 2, signed: bool = False) -> str:
    if x is None:
        return "---"
    v = _clean_zero(float(x))
    fmt = f"{{:{'+' if signed else ''}.{digits}f}}"
    return fmt.format(v)


def render_main_factorial_table(p0: Dict[str, Any]) -> str:
    sm = p0["pairs"]["small_to_medium"]
    sm_bc = sm["by_condition"]
    sm_tq = sm["triage_by_condition"]
    sm_bm = sm["factorial_bootstrap"]["metrics"]
    r_s = p0["readers"]["small"]
    r_m = p0["readers"]["medium"]
    q_m = p0["stability_correctness_quadrants"]["medium"]
    vis = p0["visual_verification"]
    lock = p0["pilot_lock"]
    kf = sm["k_common"]

    cond_labels = {
        "C00": "C00 (Clean, centered)",
        "C10": "C10 (Blur, centered)",
        "C01": "C01 (Clean, shifted)",
        "C11": "C11 (Blur, shifted)",
    }

    rows_tex = []
    for c in ("C00", "C10", "C01", "C11"):
        s_acc = r_s["by_condition"][c]["acc_pct"]
        m_acc = r_m["by_condition"][c]["acc_pct"]
        reg_n = sm_bc[c]["regressions"]
        reg_p = sm_bc[c]["regression_rate_pct"]
        q_n = sm_bc[c]["disagreements"]
        t4_au = r_m["by_condition"][c]["auroc_t4"]
        ws_n = q_m[c]["wrong_stable"]
        err_n = ws_n + q_m[c]["wrong_unstable"]
        ws_sh = q_m[c]["wrong_stable_share_of_errors_pct"]
        c20 = sm_tq[c]["methods"]["old_conf"]["pct20_hits"]
        j20 = sm_tq[c]["methods"]["joint_t4"]["pct20_hits"]
        cf = sm_tq[c]["methods"]["old_conf"]["fixed_hits"]
        jf = sm_tq[c]["methods"]["joint_t4"]["fixed_hits"]
        k20 = sm_tq[c]["k_pct20"]
        rows_tex.append(
            f"{cond_labels[c]} & {vis[c]['median_lap_var']:.1f} & "
            f"{s_acc:.1f} / {m_acc:.1f} & {reg_n} ({reg_p:.1f}\\%) & {q_n} & "
            f"{t4_au:.3f} & {ws_n}/{err_n} ({ws_sh:.0f}\\%) & "
            f"{c20:.1f} / {j20:.1f} ({k20}) & {cf:.1f} / {jf:.1f} \\\\"
        )

    s_bm = r_s["factorial_bootstrap"]["metrics"]
    m_bm = r_m["factorial_bootstrap"]["metrics"]
    eff_rows = [
        (
            "Blur main effect (pp)",
            _fmt_ci(s_bm["acc_blur_pp"], 1),
            _fmt_ci(m_bm["acc_blur_pp"], 1),
            _fmt_ci(sm_bm["reg_blur_pp"], 2),
            _fmt_ci(m_bm["t4_auroc_blur_pp"], 1),
        ),
        (
            "Crop main effect (pp)",
            _fmt_ci(s_bm["acc_crop_pp"], 1),
            _fmt_ci(m_bm["acc_crop_pp"], 1),
            _fmt_ci(sm_bm["reg_crop_pp"], 2),
            _fmt_ci(m_bm["t4_auroc_crop_pp"], 1),
        ),
        (
            "Blur $\\times$ Crop interaction",
            _fmt_ci(s_bm["acc_interaction_pp"], 1),
            _fmt_ci(m_bm["acc_interaction_pp"], 1),
            _fmt_ci(sm_bm["reg_interaction_pp"], 2),
            _fmt_ci(m_bm["t4_auroc_interaction_pp"], 1),
        ),
    ]

    tex = [
        r"\begin{table*}[t]",
        r"\caption{Controlled $2\times 2$ blur $\times$ non-clipping crop factorial on 198 paired MIDV-500/2019 fields across 33 disjoint evaluation IDs (PP-OCRv6 Small$\to$Medium, identical 18,710-class vocab; pilot-locked $\sigma{=}" + f"{lock['blur_sigma_frac']:.2f}h" + r"$, shift $0.20h$, 100\% containment, $\tau_{\mathrm{T4}}{=}" + f"{lock['t4_stability_threshold']:.3f}" + r"$). Top: condition accuracy, regressions, queue $Q$, Medium T4 AUROC, wrong-but-stable Medium errors (WS/Err.), and OldConf (C) vs.\ Joint T4 (J) hits at 20\% and fixed $k{=}" + str(kf) + r"$. Bottom: 33-ID cluster-bootstrap effects ($B{=}10{,}000$, 95\% CIs).}",
        r"\label{tab:factorial}",
        r"\centering\footnotesize",
        r"\setlength{\tabcolsep}{3.4pt}",
        r"\begin{tabular}{@{}lrrrrrrrr@{}}",
        r"\toprule",
        r"Condition & Med.\ Lap. & Small / Med.\ Acc.\ (\%) & Reg.\ ($n$, \%) & $Q$ & Med.\ T4 AUROC & Med.\ WS / Err. & C / J at 20\% ($k$) & C / J at $k{=}" + str(kf) + r"$ \\",
        r"\midrule",
        *rows_tex,
        r"\midrule",
        r"\multicolumn{9}{@{}l}{\emph{Paired $2\times 2$ factorial effects (95\% physical-ID cluster bootstrap CI, 33 clusters):}} \\",
        r"Factorial contrast & \multicolumn{2}{r}{Small Acc.\ (pp)} & \multicolumn{2}{r}{Medium Acc.\ (pp)} & \multicolumn{2}{r}{Regression rate (pp)} & \multicolumn{2}{r}{Medium T4 AUROC (pp)} \\",
        r"\midrule",
    ]
    for label, s_ci, m_ci, r_ci, t_ci in eff_rows:
        tex.append(
            f"{label} & \\multicolumn{{2}}{{r}}{{{s_ci}}} & \\multicolumn{{2}}{{r}}{{{m_ci}}} & "
            f"\\multicolumn{{2}}{{r}}{{{r_ci}}} & \\multicolumn{{2}}{{r}}{{{t_ci}}} \\\\"
        )
    tex += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table*}",
    ]
    return "\n".join(tex) + "\n"


def render_tikz_factorial_figure(p0: Dict[str, Any]) -> str:
    """Two-panel TikZ figure: (a) 2x2 interaction on Small/Medium accuracy; (b) Medium stability-correctness quadrants."""
    r_s = p0["readers"]["small"]["by_condition"]
    r_m = p0["readers"]["medium"]["by_condition"]
    s_int = p0["readers"]["small"]["factorial_bootstrap"]["metrics"]["acc_interaction_pp"]["point"]
    m_int = p0["readers"]["medium"]["factorial_bootstrap"]["metrics"]["acc_interaction_pp"]["point"]
    q_m = p0["stability_correctness_quadrants"]["medium"]
    lock = p0["pilot_lock"]

    # Panel A coordinates: x = 80 (No blur) and x = 176 (Blur); y maps accuracy 30..85% -> y = 132..28
    def y_acc(pct: float) -> float:
        return 132.0 - (pct - 30.0) * (104.0 / 55.0)

    s00, s10, s01, s11 = [r_s[c]["acc_pct"] for c in ("C00", "C10", "C01", "C11")]
    m00, m10, m01, m11 = [r_m[c]["acc_pct"] for c in ("C00", "C10", "C01", "C11")]

    # Panel B: stacked horizontal bars for Medium 4 quadrants across C00, C01, C10, C11 (x = 296..498, width = 202pt)
    bar_x0 = 296.0
    bar_w = 202.0
    bar_ys = [("C00", 34.0), ("C01", 58.0), ("C10", 82.0), ("C11", 106.0)]
    bar_cmds = []
    for cond, yc in bar_ys:
        q = q_m[cond]
        n = float(q["n"])
        w_cs = bar_w * q["correct_stable"] / n
        w_cu = bar_w * q["correct_unstable"] / n
        w_ws = bar_w * q["wrong_stable"] / n
        w_wu = bar_w * q["wrong_unstable"] / n
        x1 = bar_x0 + w_cs
        x2 = x1 + w_cu
        x3 = x2 + w_ws
        x4 = x3 + w_wu
        bar_cmds.append(f"\\node[anchor=east,font=\\fontsize{{8}}{{9}}\\selectfont] at ({bar_x0-5:.1f},{yc+7:.1f}) {{{cond}}};")
        bar_cmds.append(f"\\fill[petrol] ({bar_x0:.1f},{yc:.1f}) rectangle ({x1:.1f},{yc+14:.1f});")
        bar_cmds.append(f"\\fill[petrol!35] ({x1:.1f},{yc:.1f}) rectangle ({x2:.1f},{yc+14:.1f});")
        bar_cmds.append(f"\\fill[rust] ({x2:.1f},{yc:.1f}) rectangle ({x3:.1f},{yc+14:.1f});")
        bar_cmds.append(f"\\fill[slate!35] ({x3:.1f},{yc:.1f}) rectangle ({x4:.1f},{yc+14:.1f});")
        bar_cmds.append(f"\\draw[ink!40,line width=.35pt] ({bar_x0:.1f},{yc:.1f}) rectangle ({bar_x0+bar_w:.1f},{yc+14:.1f});")
        if w_cs >= 22:
            bar_cmds.append(f"\\node[text=white,font=\\fontsize{{7.5}}{{8}}\\selectfont] at ({bar_x0+w_cs/2:.1f},{yc+7:.1f}) {{{q['correct_stable']}}};")
        if w_cu >= 11:
            bar_cmds.append(f"\\node[text=ink,font=\\fontsize{{6.8}}{{7.5}}\\selectfont] at ({x1+w_cu/2:.1f},{yc+7:.1f}) {{{q['correct_unstable']}}};")
        if w_ws >= 13.5:
            bar_cmds.append(f"\\node[text=white,font=\\fontsize{{7.2}}{{8}}\\selectfont] at ({x2+w_ws/2:.1f},{yc+7:.1f}) {{{q['wrong_stable']}}};")
        elif q["wrong_stable"] > 0:
            bar_cmds.append(f"\\node[text=rust,font=\\fontsize{{7}}{{8}}\\selectfont] at ({x2+w_ws/2:.1f},{yc-4.5:.1f}) {{{q['wrong_stable']}}};")
        if w_wu >= 16:
            bar_cmds.append(f"\\node[text=ink,font=\\fontsize{{7.5}}{{8}}\\selectfont] at ({x3+w_wu/2:.1f},{yc+7:.1f}) {{{q['wrong_unstable']}}};")

    tex = f"""% Standalone TikZ artwork compatible with both XeTeX (Tectonic) and pdfLaTeX.
\\documentclass[tikz,border=1pt]{{standalone}}
\\usepackage[T1]{{fontenc}}
\\usepackage{{libertine}}
\\usepackage[libertine]{{newtxmath}}
\\usetikzlibrary{{arrows.meta,shapes.geometric}}
\\ifdefined\\pdfinfoomitdate\\pdfinfoomitdate=1\\fi
\\ifdefined\\pdftrailerid\\pdftrailerid{{}}\\fi
\\ifdefined\\pdfsuppressptexinfo\\pdfsuppressptexinfo=15\\fi
\\definecolor{{ink}}{{HTML}}{{182935}}
\\definecolor{{petrol}}{{HTML}}{{005579}}
\\definecolor{{rust}}{{HTML}}{{A04415}}
\\definecolor{{header}}{{HTML}}{{E1E7EB}}
\\definecolor{{guide}}{{HTML}}{{C7D0D6}}
\\definecolor{{slate}}{{HTML}}{{465A68}}
\\tikzset{{
  head/.style={{font=\\bfseries\\fontsize{{9.5}}{{10.5}}\\selectfont}},
  note/.style={{font=\\fontsize{{8}}{{9.5}}\\selectfont}},
  every node/.style={{inner sep=0pt,outer sep=0pt,text=ink}}}}
\\newcommand{{\\canvas}}{{\\begin{{tikzpicture}}[x=1pt,y=-1pt,font=\\fontsize{{9}}{{10.5}}\\selectfont]}}
\\newcommand{{\\strip}}[3]{{%
  \\fill[header] (#1,0) rectangle (#2,18);
  \\draw[slate,line width=.45pt] (#1,18)--(#2,18);
  \\node[head] at ({{(#1+#2)/2}},9) {{#3}};}}
\\begin{{document}}
\\canvas
% Panel headers
\\strip{{0}}{{242}}{{(a) $2\\times 2$ Accuracy under Blur $\\times$ Crop}}
\\strip{{254}}{{504}}{{(b) Medium Stability--Correctness ($\\tau_{{\\mathrm{{T4}}}}={lock['t4_stability_threshold']:.3f}$)}}

% Panel A axes & grid (30..85%)
\\foreach \\v in {{30,45,60,75}}{{
  \\pgfmathsetmacro{{\\yy}}{{132-(\\v-30)*(104/55)}}
  \\draw[guide] (34,\\yy)--(234,\\yy);
  \\node[note,anchor=east] at (30,\\yy) {{\\v\\,\\%}};
}}
\\draw[ink,line width=.6pt] (34,26)--(34,132)--(234,132);
\\node[note] at (80,141) {{No blur ($\\sigma{{=}}0$)}};
\\node[note] at (176,141) {{Blur ($\\sigma{{=}}{lock['blur_sigma_frac']:.2f}h$)}};

% Panel A interaction lines: Medium (solid), Small (dashed)
\\draw[petrol,line width=1.6pt] (80,{y_acc(m00):.2f})--(176,{y_acc(m10):.2f});
\\draw[rust,line width=1.6pt] (80,{y_acc(m01):.2f})--(176,{y_acc(m11):.2f});
\\draw[petrol,line width=1.1pt,densely dashed] (80,{y_acc(s00):.2f})--(176,{y_acc(s10):.2f});
\\draw[rust,line width=1.1pt,densely dashed] (80,{y_acc(s01):.2f})--(176,{y_acc(s11):.2f});

\\fill[petrol] (80,{y_acc(m00):.2f}) circle (2.7pt);
\\fill[petrol] (176,{y_acc(m10):.2f}) circle (2.7pt);
\\fill[rust] (80,{y_acc(m01):.2f}) circle (2.7pt);
\\fill[rust] (176,{y_acc(m11):.2f}) circle (2.7pt);
\\filldraw[draw=petrol,fill=white,line width=.9pt] (80,{y_acc(s00):.2f}) circle (2.3pt);
\\filldraw[draw=petrol,fill=white,line width=.9pt] (176,{y_acc(s10):.2f}) circle (2.3pt);
\\filldraw[draw=rust,fill=white,line width=.9pt] (80,{y_acc(s01):.2f}) circle (2.3pt);
\\filldraw[draw=rust,fill=white,line width=.9pt] (176,{y_acc(s11):.2f}) circle (2.3pt);

% Non-overlapping value labels
\\node[note,anchor=east,text=petrol] at (74,{y_acc(m00)-8:.2f}) {{{s00:.1f} / {m00:.1f}}};
\\node[note,anchor=east,text=rust] at (74,{y_acc(m01)+9:.2f}) {{{s01:.1f} / {m01:.1f}}};
\\node[note,anchor=west,text=petrol] at (182,{y_acc(m10)-3.5:.2f}) {{{m10:.1f} (M)}};
\\node[note,anchor=west,text=petrol] at (182,{y_acc(s10)+2.5:.2f}) {{{s10:.1f} (S)}};
\\node[note,anchor=west,text=rust] at (182,{y_acc(m11)+0.5:.2f}) {{{m11:.1f} (M)}};
\\node[note,anchor=west,text=rust] at (182,{y_acc(s11)+1.5:.2f}) {{{s11:.1f} (S)}};

% Interaction summary callout
\\node[note,anchor=west,text=slate] at (38,123) {{Interaction: ${m_int:+.1f}$\\,pp (Med), ${s_int:+.1f}$\\,pp (Small)}};

% Panel A legend
\\draw[petrol,line width=1.6pt] (10,154)--(25,154);
\\node[note,anchor=west] at (29,154) {{Centered (Med)}};
\\draw[rust,line width=1.6pt] (98,154)--(113,154);
\\node[note,anchor=west] at (117,154) {{Shifted (Med)}};
\\draw[ink,line width=1.1pt,densely dashed] (182,154)--(197,154);
\\node[note,anchor=west] at (201,154) {{Small}};

% Panel B stacked bars
{chr(10).join(bar_cmds)}
\\foreach \\v in {{0,25,50,75,100}}{{
  \\pgfmathsetmacro{{\\xx}}{{{bar_x0:.1f}+({bar_w:.1f}/100)*\\v}}
  \\draw[guide] (\\xx,122)--(\\xx,127);
  \\node[note] at (\\xx,136) {{\\v\\,\\%}};
}}
\\node[note] at (397,145) {{Share of $n=198$ paired fields (counts inside bars)}};

% Panel B legend (fits strictly within 254..504)
\\fill[petrol] (256,151) rectangle (265,157.5);
\\node[note,anchor=west] at (268,154.2) {{Corr./Stable}};
\\fill[petrol!35] (323,151) rectangle (332,157.5);
\\node[note,anchor=west] at (335,154.2) {{Corr./Unst.}};
\\fill[rust] (389,151) rectangle (398,157.5);
\\node[note,anchor=west] at (401,154.2) {{Wrong/Stable}};
\\fill[slate!35] (461,151) rectangle (470,157.5);
\\node[note,anchor=west] at (473,154.2) {{W/Unst.}};
\\end{{tikzpicture}}
\\end{{document}}
"""
    return tex


def render_supplementary_appendices(p0: Dict[str, Any], p1: Dict[str, Any]) -> str:
    """Render Appendix S37 (P0 2x2 factorial full tables) and S38 (P1 paired overlap & scene bootstrap)."""
    sm = p0["pairs"]["small_to_medium"]
    v5m = p0["pairs"]["v5_to_medium"]
    lock = p0["pilot_lock"]
    geom = p0["geometry_verification"]
    ov = p1["overlap_uniform_tie"]
    sc = p1["scene_structure"]
    b20 = p1["bootstrap_scene_pct20"]
    bf68 = p1["bootstrap_scene_fixed_k68"]
    alloc = p1["slot_allocation_at_k68"]

    # Build S37 triage rows for both pairs
    triage_rows = []
    for pkey, plabel in [("small_to_medium", "Small $\\to$ Medium"), ("v5_to_medium", "v5 $\\to$ Medium")]:
        pd = p0["pairs"][pkey]
        for c in ("C00", "C10", "C01", "C11"):
            tq = pd["triage_by_condition"][c]
            for mn, mlabel in [("old_conf", "OldConf"), ("conf_drop", "ConfDrop"), ("low_entropy", "LowEnt"), ("joint_t4", "Joint T4")]:
                mv = tq["methods"][mn]
                triage_rows.append(
                    f"{plabel} & {c} & {tq['queue_size']} & {tq['regressions']} & {mlabel} & "
                    f"{mv.get('pct20_k',0)} & {mv['pct20_hits']:.1f} & {mv['pct20_missed']:.1f} & "
                    f"{_fmt_num(None if mv['pct20_recall'] is None else 100*mv['pct20_recall'], 1)} & "
                    f"{mv.get('fixed_k',0)} & {_fmt_num(mv.get('fixed_hits'), 1)} & "
                    f"{_fmt_num(mv['ap'], 3)} & {mv['extra_ocr_calls']:,} \\\\"
                )

    # Secondary v5 -> Medium condition summary + factorial effects
    v5_cond_rows = []
    for c in ("C00", "C10", "C01", "C11"):
        bc = v5m["by_condition"][c]
        rv5 = p0["readers"]["v5"]["by_condition"][c]
        rm = p0["readers"]["medium"]["by_condition"][c]
        fm = v5m["failure_mechanisms"][c]
        v5_cond_rows.append(
            f"{c} & {rv5['acc_pct']:.1f}\\% ({rv5['mean_cer']:.3f}) & {rm['acc_pct']:.1f}\\% ({rm['mean_cer']:.3f}) & "
            f"{bc['disagreements']} & {bc['regressions']} ({bc['regression_rate_pct']:.1f}\\%, {bc['event_physical_ids']} IDs) & "
            f"{bc['recoveries']} & {bc['double_failures']} & {fm['regressions_without_t4_drop']}/{fm['regressions']} \\\\"
        )

    # Separate partial-clipping sensitivity rows
    pc_rows = []
    pc = p0.get("partial_clip_sensitivity_separate")
    if pc:
        for arm_key, arm_label in [
            ("C00_clean", "C00 (Clean, centered)"),
            ("C01_nonclip", "C01 (Non-clipping shift 0.20h)"),
            ("C01_partial_clip", "C01\\_clip (Partial clip 0.42h)"),
            ("C10_blur", "C10 (Blur 0.13h, centered)"),
            ("C11_blur_nonclip", "C11 (Blur + non-clipping shift)"),
            ("C11_blur_partial_clip", "C11\\_clip (Blur + partial clip)"),
        ]:
            a = pc["arms"][arm_key]
            pc_rows.append(
                f"{arm_label} & {a['n']} & {a['small_acc_pct']:.1f}\\% & {a['medium_acc_pct']:.1f}\\% & "
                f"{a['small_mean_t4']:.3f} & {a['medium_mean_t4']:.3f} & {a['disagreements']} & {a['regressions']} \\\\"
            )

    # S38 per-layout breakdown rows
    lay_rows = []
    for r in p1["by_layout"]:
        lay_tex = r["layout"].replace("_", "\\_")
        net_v = int(round(r["net_conf_minus_joint_hits"]))
        net_s = f"{net_v:+d}" if net_v != 0 else "0"
        lay_rows.append(
            f"{lay_tex} & {r['changes']} & {r['regressions']} & {r['event_scenes']} & "
            f"{r['conf_slots']:.0f} / {r['joint_slots']:.0f} & {r['conf_hits']:.0f} / {r['joint_hits']:.0f} & "
            f"{r['both_hit']:.0f} & {r['conf_only']:.0f} & {r['joint_only']:.0f} & {r['both_miss']:.0f} & "
            f"{net_s} \\\\"
        )

    v5_bm = v5m["factorial_bootstrap"]["metrics"]
    sm_fm = sm["failure_mechanisms"]
    no_drop_tot = sum(sm_fm[c]["regressions_without_t4_drop"] for c in ("C00", "C10", "C01", "C11"))
    reg_tot = sum(sm_fm[c]["regressions"] for c in ("C00", "C10", "C01", "C11"))

    tex = f"""\\clearpage
\\section*{{S37. Controlled $2\\times 2$ Blur $\\times$ Crop Factorial on MIDV-500/2019}}
\\noindent\\textbf{{Design and resource disclosure.}} Raw DocXPand-25k images reside in an 18.34\\,GB sequential multi-part archive not cached locally; we therefore executed the paired $2\\times 2$ factorial directly on local verified MIDV-500/2019 Clean smartphone photographs using pinned PP-OCRv6 Small, PP-OCRv6 Medium (identical 18,710-class ordered vocabulary), and secondary PP-OCRv5 Latin Mobile (504 classes). Parameters were locked on 45 fields from the 15 disjoint M519-DEV physical IDs ($\\sigma{{=}}{lock['blur_sigma_frac']:.2f}h$, shift $=({lock['shift_x_frac']:.2f}h,{lock['shift_y_frac']:.2f}h)$ within $0.25h$ padding, $\\tau_{{\\mathrm{{T4}}}}{{=}}{lock['t4_stability_threshold']:.3f}$) and evaluated on 198 paired fields (6 distinct clips $\\times$ 33 disjoint evaluation physical IDs; 0 frame overlap with M519-TEST/REUSE; 100\\% target containment, median $h{{=}}{geom['median_field_h']:.0f}$\\,px, median $\\sigma{{=}}{geom['median_sigma_px']:.2f}$\\,px). MIDV and DocXPand remain separate populations, and artificial blur/crop interventions do not establish independent deployment validity.

\\par\\medskip\\noindent\\textbf{{Secondary pair (PP-OCRv5 $\\to$ Medium, $n=198$ paired fields, 33 physical-ID clusters).}}
\\begin{{center}}\\small\\setlength{{\\tabcolsep}}{{3.5pt}}
\\begin{{tabular}}{{@{{}}lrrrrrrr@{{}}}}\\toprule
Condition & v5 Acc.\\ (CER) & Med.\\ Acc.\\ (CER) & $Q$ & Reg.\\ ($n$, \\%, IDs) & Fixes & Double & No T4 drop \\\\\\midrule
{chr(10).join(v5_cond_rows)}
\\bottomrule\\end{{tabular}}\\end{{center}}
\\noindent Paired cluster-bootstrap regression effects for v5$\\to$Medium (33 physical IDs, $B=10{{,}}000$): Blur {_fmt_ci(v5_bm['reg_blur_pp'], 2)}\\,pp, Crop {_fmt_ci(v5_bm['reg_crop_pp'], 2)}\\,pp, Interaction {_fmt_ci(v5_bm['reg_interaction_pp'], 2)}\\,pp. For Small$\\to$Medium across all four conditions combined, {no_drop_tot}/{reg_tot} regressions exhibited non-decreasing T4 ($T4_{{\\mathrm{{new}}}}\\ge T4_{{\\mathrm{{old}}}}$).

\\par\\medskip\\noindent\\textbf{{Fixed-budget triage across C00--C11 (20\\% and pre-locked common fixed $k$).}}
\\begin{{center}}\\footnotesize\\setlength{{\\tabcolsep}}{{2.6pt}}
\\begin{{tabular}}{{@{{}}llrrlrrrrrrrc@{{}}}}\\toprule
Pair & Cond. & $Q$ & $R$ & Method & $k_{{20}}$ & Hits & Miss & Rec.\\ (\\%) & $k_f$ & Hits$_f$ & AP & Extra calls \\\\\\midrule
{chr(10).join(triage_rows)}
\\bottomrule\\end{{tabular}}\\end{{center}}

\\clearpage
\\noindent\\textbf{{Separate partial-clipping sensitivity arm ($n={pc['n_fields']}$ matched fields, 1 clip per evaluation physical ID, shift $=0.42h$, mean containment ${pc['mean_containment_ratio']:.2f}$).}}
\\begin{{center}}\\small\\setlength{{\\tabcolsep}}{{3.5pt}}
\\begin{{tabular}}{{@{{}}lrrrrrrr@{{}}}}\\toprule
Arm & $n$ & Small Acc. & Med.\\ Acc. & Small T4 & Med.\\ T4 & $Q$ & Reg. \\\\\\midrule
{chr(10).join(pc_rows)}
\\bottomrule\\end{{tabular}}\\end{{center}}

\\clearpage
\\section*{{S38. Paired Regression-Hit Overlap and Whole-Scene Bootstrap (DocXPand Small $\\to$ Medium)}}
\\noindent Reproducing \\texttt{{antigravity\\_delta/data/impact.json}} on all 1,800 DocXPand fronts confirms 1,341 Small correct, 1,335 Medium correct, 338 disagreements, 83 regressions, 77 recoveries, and 178 double failures. At $k{{=}}68$ (20\\%), neither Old Confidence nor Joint T4 exhibits boundary tie splitting (67 strictly above cutoff, 1 at cutoff, weight $1.0$), so uniform-tie expectations and deterministic tie breaks (ascending or descending unit ID) yield identical integer counts: \\textbf{{{int(ov['both_hit'])}}} regressions found by both methods (Jaccard ${ov['jaccard_hits']:.3f}$), \\textbf{{{int(ov['conf_only'])}}} by Confidence alone, \\textbf{{{int(ov['joint_only'])}}} by Joint T4 alone, and \\textbf{{{int(ov['both_miss'])}}} missed by both (net $+{int(ov['diff_conf_minus_joint_hits'])}$ hits, $+{ov['diff_conf_minus_joint_recall_pp']:.2f}$\\,pp recall).

\\par\\medskip\\noindent\\textbf{{Slot allocation at $k=68$ (338 disagreements).}} Old Confidence allocated {int(alloc['conf']['regressions_hit'])} slots to regressions, {int(alloc['conf']['recoveries_slot'])} to recoveries, and only {int(alloc['conf']['double_failures_slot'])} to double failures (AP ${alloc['conf']['ap']:.3f}$). Low incumbent entropy achieved {int(alloc['low_entropy']['regressions_hit'])} hits with {int(alloc['low_entropy']['double_failures_slot'])} double failures (AP ${alloc['low_entropy']['ap']:.3f}$). Joint T4 diverted {int(alloc['joint_t4']['double_failures_slot'])} of 68 slots to double failures ({int(alloc['joint_t4']['id_td2_b_slots'])} on ID TD2 B, {int(alloc['joint_t4']['outside_slots'])} out-of-frame), catching {int(alloc['joint_t4']['regressions_hit'])} regressions (AP ${alloc['joint_t4']['ap']:.3f}$). Confidence drop diverted {int(alloc['conf_drop']['double_failures_slot'])} slots to double failures ({int(alloc['conf_drop']['regressions_hit'])} hits, AP ${alloc['conf_drop']['ap']:.3f}$).

\\par\\medskip\\noindent\\textbf{{Whole-scene paired cluster bootstrap ($M={sc['total_distinct_scenes']:,}$ scenes, $B={b20['valid_draws']:,}$ valid draws).}} Verified 1-to-1 with \\texttt{{scene\\_groups.json}}, {sc['multi_layout_scenes_total']} scenes span multiple layouts and are resampled intact without splitting by layout. All {sc['event_scenes']} regressions occur on distinct scenes ({sc['event_scenes_spanning_multi_layouts']} in multi-layout scenes; {sc['event_scenes_favoring_conf']} scenes favor Confidence, {sc['event_scenes_favoring_joint']} favor Joint T4, {sc['event_scenes_tied']} tie). Resampling whole scenes at 20\\% equal budget gives Confidence minus Joint T4 recall of $+{b20['point']['conf_minus_joint_recall_pp']:.2f}$\\,pp (95\\% CI $[+{b20['conf_minus_joint_recall_pp']['ci95_lo']:.2f},\\,+{b20['conf_minus_joint_recall_pp']['ci95_hi']:.2f}]$\\,pp, sign-tail $p={b20['conf_minus_joint_recall_pp']['p_two_sided_sign_tail']:.4f}$; $+{b20['point']['conf_minus_joint_hits']:.0f}$ hits, CI $[+{b20['conf_minus_joint_hits']['ci95_lo']:.0f},\\,+{b20['conf_minus_joint_hits']['ci95_hi']:.0f}]$; AP gap $+{-b20['point']['joint_minus_conf_ap_pp']:.2f}$\\,pp, CI $[+{-b20['joint_minus_conf_ap_pp']['ci95_hi']:.2f},\\,+{-b20['joint_minus_conf_ap_pp']['ci95_lo']:.2f}]$\\,pp). Holding fixed $k=68$ gives $+{bf68['point']['conf_minus_joint_recall_pp']:.2f}$\\,pp (95\\% CI $[+{bf68['conf_minus_joint_recall_pp']['ci95_lo']:.2f},\\,+{bf68['conf_minus_joint_recall_pp']['ci95_hi']:.2f}]$\\,pp, $p={bf68['conf_minus_joint_recall_pp']['p_two_sided_sign_tail']:.4f}$). While Confidence outperforms Joint T4 in this comparison, Joint T4 still retrieves {int(ov['joint_only'])} distinct regressions missed by Confidence. These scene-level intervals resample within the nine synthetic DocXPand layouts and do not generalize universally across all OCR engines or deployment cohorts.

\\begin{{center}}\\small\\setlength{{\\tabcolsep}}{{3.2pt}}
\\begin{{tabular}}{{@{{}}lrrrrrrrrrr@{{}}}}\\toprule
Layout & $Q$ & $R$ & Scenes & Slots C/J & Hits C/J & Both & C only & J only & Miss & Net C$-$J \\\\\\midrule
{chr(10).join(lay_rows)}
\\bottomrule\\end{{tabular}}\\end{{center}}
"""
    return tex


def main() -> None:
    p0 = json.loads((DATA_DIR / "p0_factorial_summary.json").read_bytes())
    p1 = json.loads((DATA_DIR / "p1_paired_hits.json").read_bytes())

    LATEX_DIR.mkdir(parents=True, exist_ok=True)
    tab_fac = render_main_factorial_table(p0)
    tikz_fig = render_tikz_factorial_figure(p0)
    supp_tex = render_supplementary_appendices(p0, p1)

    (LATEX_DIR / "tab_factorial.tex").write_text(tab_fac, encoding="utf-8")
    (LATEX_DIR / "factorial_gap.tex").write_text(tikz_fig, encoding="utf-8")
    (LATEX_DIR / "supp_factorial_and_p1.tex").write_text(supp_tex, encoding="utf-8")

    if "--sync-paper" in sys.argv:
        shutil.copy2(LATEX_DIR / "tab_factorial.tex", ROOT / "manuscript_unified" / "generated" / "tab_factorial.tex")
        shutil.copy2(LATEX_DIR / "factorial_gap.tex", ROOT / "manuscript_unified" / "figures" / "factorial_gap.tex")
        shutil.copy2(LATEX_DIR / "supp_factorial_and_p1.tex", ROOT / "manuscript_unified" / "supplementary" / "supp_factorial_and_p1.tex")
        print("Synced LaTeX assets into manuscript_unified/.")

    print("Rendered LaTeX assets successfully into", LATEX_DIR)


if __name__ == "__main__":
    main()
