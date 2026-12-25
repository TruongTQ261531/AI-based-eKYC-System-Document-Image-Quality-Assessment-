"""Render publication figures from hash-locked JSON only; no experiments."""
from pathlib import Path
import json, hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=Path(__file__).resolve().parent.parent
R=P.parent
agg=R/"research/evidence_contract/novelty_expansion/confirmatory_novelty_aggregate.json"
boot=R/"rene_upgrade_out/fixed_budget_bootstrap_results_v2.json"
expected={agg:"4f66d4c6dc6b02c101a994fb060ed0a4e5c0f32e35d19448b4066e68c96c346a",boot:"e28c1c2b97df49499db6f9aabac7559b8fa7b5858642df4d7ba382d3cb987bb5"}
for p,h in expected.items():
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p.name
D=json.loads(agg.read_text()); V=json.loads(boot.read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9.3,"axes.titlesize":10.1,"axes.labelsize":9.5,"xtick.labelsize":9,"ytick.labelsize":9.1,"legend.fontsize":9,"pdf.fonttype":42,"axes.linewidth":.65})
B="#0072B2"; O="#B74718"; G="#56585B"; L="#D1D5DB"
ENG=["rapid_v4","rapid_v5","pp_v6","easyocr_en_g2","tesseract_v5"]
NAMES=["PP-OCRv4","PP-OCRv5","PP-OCRv6","EasyOCR","Tesseract"]
SHORT=dict(zip(ENG,["v4","v5","v6","EasyOCR","Tess."]))
meta={"Title":"Optical probing in identity-document OCR upgrades","Author":"","Creator":"","Producer":"Matplotlib"}
fig,axes=plt.subplots(1,2,figsize=(7.05,2.70),sharey=True)
panels=[("Mobile (M519-PROSP)",D["m519_prosp"]["h1_h2_field_prediction"]),("Studio (M20-SHARED)",D["m20"]["h1_h2_field_prediction_shared"])]
all_ci=[]
for ax,(title,d) in zip(axes,panels):
    for j,(name,k,c,m) in enumerate([("Standalone","na_t4_vs_native_conf",B,"s"),("Hybrid","hybrid_stream_t4_vs_conf",O,"o")]):
        for i,e in enumerate(ENG):
            z=d[e]["contrasts"][k]["auroc"]
            est,lo,hi=(100*z[t] for t in ("diff","ci_lo","ci_hi")); all_ci += [lo,hi]
            ax.errorbar(est,i+(-.13 if j==0 else .13), xerr=[[est-lo],[hi-est]],fmt=m,color=c,ms=5.2,lw=1.1,capsize=2,markerfacecolor=c if z["p_holm"]<.05 else "white",mew=1)
    ax.axvline(0,color="#20242A",linestyle="--",lw=.9)
    ax.set_title(title,pad=5,loc="left",fontweight="semibold")
    ax.grid(axis="x",color="#E1E4E7",lw=.65);ax.set_axisbelow(True)
    ax.set_yticks(range(5),NAMES)
    ax.tick_params(axis="y",length=0,pad=5)
    for k in ["top","right","left"]:ax.spines[k].set_visible(False)
axes[0].set_ylim(4.6,-.6)
xmin=min(-40,min(all_ci)-2);xmax=max(15,max(all_ci)+2)
for ax in axes:ax.set_xlim(xmin,xmax)
fig.supxlabel("AUROC difference vs. native confidence (pp)",x=.57,y=.015,fontsize=9.3)
fig.legend(handles=[
    Line2D([0],[0],color=B,marker="s",ls="",label="Standalone T4"),
    Line2D([0],[0],color=O,marker="o",ls="",label="Hybrid T4"),
    Line2D([0],[0],color=G,marker="o",ls="",mfc=G,label=r"$p_H<0.05$"),
    Line2D([0],[0],color=G,marker="o",ls="",mfc="white",label=r"$p_H\geq0.05$")
],loc="upper center",ncol=4,frameon=False,bbox_to_anchor=(.52,1.015),columnspacing=1.1,handletextpad=.4)
fig.subplots_adjust(left=.157,right=.989,top=.80,bottom=.19,wspace=.12)
fig.savefig(P/"figures/fig1_regime_association.pdf",metadata=meta);plt.close(fig)

suite_map={
"m519_prosp":("M519-PROSP",D["m519_prosp"]["h4_regression_triage"]["full_observable_3way_queue"]),
"m519_test":("M519-TEST",D["m519"]["h4_regression_triage"]["full_observable_3way_queue"]),
"m20_conf_shared":("M20-SHARED",D["m20"]["h4_regression_triage"]["full_observable_3way_queue"]),
"m20_conf_all":("M20-ALL1644",D["m20"]["h4_regression_triage_all_1644"]["full_observable_3way_queue"])}
rows=[]; headers=[]; y=0
for pan in V["panels"]:
    name,q=suite_map[pan["suite"]]; headers.append((y,name)); y+=.95
    lookup={(x["src"],x["tgt"]):x["capability_regime"] for x in q}
    for p in pan["pairs"]:
        if p["status"]!="cluster_support_ge_10":continue
        k=(p["source"],p["target"]);ci=p["paired_delta_ci95"]
        rows.append((y,f"{SHORT[k[0]]} → {SHORT[k[1]]}",lookup[k]=="degrading",ci["J-CODH T4 minus OLD CONF"]["delta_recall_at_20_pct"],ci["J-CODH T4 minus OLD H"]["delta_recall_at_20_pct"]))
        y+=1
    y+=.3
assert len(rows)==23
fig,axes=plt.subplots(1,2,figsize=(7.05,4.95),sharey=True)
for ax,t,ix in zip(axes,["(a) Joint − incumbent confidence","(b) Joint − incumbent headroom"],[3,4]):
    ax.axvline(0,color="#24262B",ls="--",lw=.85)
    for hy,name in headers:ax.axhspan(hy-.45,hy+.46,color="#EEF1F4",zorder=0)
    for row in rows:
        pos,label,deg,d=row[0],row[1],row[2],row[ix]
        e,l,h=[100*d[k] for k in ["estimate","ci95_low","ci95_high"]]
        c=B if l>0 else O if h<0 else G
        ax.plot([l,h],[pos,pos],color=c,lw=1.15)
        ax.plot(e,pos,"D" if deg else "o",color=c,ms=4.4,mec="#222222",mew=.3)
    ax.set_xlim(-55,105);ax.set_xticks([-50,-25,0,25,50,75,100])
    ax.grid(axis="x",color="#E5E7EB",linewidth=.6);ax.set_axisbelow(True)
    ax.set_title(t,loc="left",pad=7,fontweight="semibold",fontsize=9.6)
    ax.tick_params(axis="y",length=0,pad=5)
    for k in ["top","right","left"]:ax.spines[k].set_visible(False)
ticks=sorted([(x,n,True) for x,n in headers]+[(r[0],r[1],False) for r in rows])
axes[0].set_yticks([x for x,_,_ in ticks],[n for _,n,_ in ticks])
for label,(_,_,ishead) in zip(axes[0].get_yticklabels(),ticks):
    if ishead:label.set_fontweight("bold");label.set_color("#26354D")
axes[0].set_ylim(y-.3,-.6)
fig.legend(handles=[
    Line2D([0],[0],color=B,marker="o",label="CI above zero"),
    Line2D([0],[0],color=O,marker="o",label="CI below zero"),
    Line2D([0],[0],color=G,marker="o",label="CI includes zero"),
    Line2D([0],[0],color=G,marker="D",ls="",label="Degrading swap")
],loc="upper center",frameon=False,ncol=4,bbox_to_anchor=(.52,1.005),columnspacing=1.0,handletextpad=.4)
fig.supxlabel("Recall@20% difference (percentage points)",x=.58,y=.013,fontsize=9.5)
fig.subplots_adjust(left=.185,right=.989,top=.91,bottom=.085,wspace=.09)
fig.savefig(P/"figures/fig2_fixed_budget_forest.pdf",metadata=meta);plt.close(fig)
manifest={"source_sha256":{p.name:h for p,h in expected.items()},"figures":[{"file":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((P/"figures").glob("*.pdf"))],"figure2_supported_pairs":23,"pooled_estimate":False,"new_experiments":False}
(P/"figures/asset_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
