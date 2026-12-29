#!/usr/bin/env python3
"""Reproduce the source-data audit of Jadiya et al., Nature Communications 2019."""
import os, sys, json, hashlib, re, argparse, subprocess, tempfile, collections, warnings
import xml.etree.ElementTree as ET
import numpy as np
import openpyxl
from openpyxl.utils import column_index_from_string as CI
from openpyxl.utils.cell import range_boundaries
warnings.filterwarnings("ignore")

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,"data")
FIG=os.path.join(ROOT,"figures")
XLSX=os.path.join(DATA,"41467_2019_11813_MOESM4_ESM.xlsx")
PDF=os.path.join(DATA,"PMC6715724.1.pdf")
checks=[]

def check(name,condition):
    checks.append((name,bool(condition)))
    print(("PASS " if condition else "FAIL ")+name)
    if not condition:
        raise AssertionError(name)

def num(v):
    return isinstance(v,(int,float)) and not isinstance(v,bool)

wb=openpyxl.load_workbook(XLSX,read_only=True,data_only=True)
S={ws.title:[list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}
wb.close()

def cell(sh,r,c):
    if isinstance(c,str):c=CI(c)-1
    row=S[sh][r-1]
    return row[c] if c<len(row) else None

def rng(sh,cr):
    c1,r1,c2,r2=range_boundaries(cr)
    return [cell(sh,r,c) for r in range(r1,r2+1) for c in range(c1-1,c2)]

def column(sh,c,start=3):
    return [r[CI(c)-1] for r in S[sh][start-1:] if CI(c)-1<len(r) and num(r[CI(c)-1])]

BEHAVIOR=[
 ("Fig. 3e","E3:E14","Fig. 3e","I3:I14","Figure 3_E","Figure 3_E","Y-maze arm entries","9 mo, Camk2a-tTA","12 mo, Camk2a-tTA"),
 ("Fig. 2d","A3:A12","Fig. 3d","A3:A12","Figure 2_D","Figure 3_D","Y-maze alternation (%)","6 mo, Camk2a-Cre","6 mo, Camk2a-tTA"),
 ("Fig. 2d","A3:A12","Suppl. Fig. 3A","A2:A11","Figure 2_D","Supplementary Figure 3_A","Y-maze alternation (%)","6 mo, Camk2a-Cre","Camk2a-tTA"),
 ("Fig. 2e","A3:A12","Suppl. Fig. 3B","A2:A11","Figure 2_E","Supplementary Figure 3_B","Y-maze arm entries","6 mo, Camk2a-Cre","Camk2a-tTA"),
 ("Fig. 2e","A15:A22","Fig. 3e","A3:A10","Figure 2_E","Figure 3_E","Y-maze arm entries","6 mo, Camk2a-Cre","6 mo, Camk2a-tTA"),
 ("Fig. 2f","A3:A14","Suppl. Fig. 3C","A4:A15","Figure 2_F","Supplementary Figure 3_C","Fear conditioning: training","6 mo, Camk2a-Cre","Camk2a-tTA"),
 ("Fig. 2g","A3:A12","Suppl. Fig. 3D","A4:A13","Figure 2_G","Supplementary Figure 3_D","Fear conditioning: contextual","6 mo, Camk2a-Cre","Camk2a-tTA"),
 ("Fig. 2h","A3:A14","Suppl. Fig. 3E","A4:A15","Figure 2_H","Supplementary Figure 3_E","Fear conditioning: cued","6 mo, Camk2a-Cre","Camk2a-tTA"),
]
TRACES=[
 ("Figure 1_K","C","Con + Ad-NCLX",(2708,2809),(3010,3111)),
 ("Figure 5_A","C","3xTg-AD x Camk2a-Cre",(129,184),(185,240)),
 ("Figure 5_C","B","Camk2a-tTA",(101,156),(129,184)),
]

def repeated_points(sh,c,n=8):
    vals=[(i+1,r[CI(c)-1]) for i,r in enumerate(S[sh]) if i>0 and CI(c)-1<len(r)]
    v=[x[1] for x in vals]
    seen=set();covered=set()
    for i in range(len(v)-n+1):
        w=v[i:i+n]
        if any(not num(x) for x in w):continue
        key=tuple(w)
        if key in seen and len(set(w))>=4:
            covered.update(vals[j][0] for j in range(i,i+n))
        seen.add(key)
    return covered

def svg_paths(page):
    with tempfile.TemporaryDirectory() as td:
        out=os.path.join(td,"p.svg")
        subprocess.run(["pdftocairo","-f",str(page),"-l",str(page),"-svg",PDF,out],check=True)
        root=ET.parse(out).getroot()
    result=[]
    pat=r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?"
    def walk(e):
        if e.tag.endswith("defs"):return
        if e.tag.endswith("path"):
            nums=[float(x) for x in re.findall(pat,e.attrib.get("d",""))]
            a,b,c,d,tx,ty=(1,0,0,1,0,0)
            if e.attrib.get("transform"):
                a,b,c,d,tx,ty=map(float,re.findall(pat,e.attrib["transform"]))
            pts=[(a*x+c*y+tx,b*x+d*y+ty) for x,y in zip(nums[::2],nums[1::2])]
            result.append(dict(pts=pts,fill=e.attrib.get("fill"),stroke=e.attrib.get("stroke")))
        for ch in e:walk(ch)
    walk(root)
    return result

def dots(paths,cx,y0,ytop,scale_pt,halfwidth=2.2):
    out=[]
    for p in paths:
        pts=p["pts"]
        if len(pts)!=13 or p["fill"]!=p["stroke"]:continue
        xs=[q[0] for q in pts];ys=[q[1] for q in pts]
        x=(min(xs)+max(xs))/2;y=(min(ys)+max(ys))/2
        if abs(x-cx)<halfwidth and ytop<=y<=y0+1:
            out.append((x,(y0-y)/scale_pt))
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--figures",action="store_true")
    args=ap.parse_args()
    print("=== Checksums ===")
    for line in open(os.path.join(DATA,"SHA256SUMS")):
        h,name=line.strip().split(None,1)
        actual=hashlib.sha256(open(os.path.join(DATA,name),"rb").read()).hexdigest()
        check("sha256 "+name,actual==h)

    res={}
    print("\n=== Previously reported Figure 1m ===")
    x=np.array(rng("Figure 1_M","D2:D752"),float)
    y=np.array(rng("Figure 1_M","E2:E752"),float)
    err=float(np.max(np.abs(y-x*.973129)))
    print(f"Figure 1_M D2:E752: n={len(x)}, max absolute error against y=0.973129*x: {err:.3g}")
    check("previously reported Fig. 1m scaling reproduced",len(x)==751 and err<1e-6)
    res["public_1m"]={"n":len(x),"max_abs_error":err}

    print("\n=== Behavioral data reused under different labels ===")
    beh=[]
    for a,ar,b,br,sa,sb,assay,la,lb in BEHAVIOR:
        xa=rng(sa,ar);xb=rng(sb,br)
        eq=sum(p==q for p,q in zip(xa,xb))
        print(f"{a} {ar} [{la}] <-> {b} {br} [{lb}] ({assay}): {eq}/{len(xa)} identical")
        check(f"{a} {ar} equals {b} {br}",xa==xb and len(xa)>0)
        beh.append(dict(a=a,a_range=ar,b=b,b_range=br,assay=assay,a_label=la,b_label=lb,n=len(xa),equal=eq,values=xa))
    res["behavioral"]=beh
    check("Fig. 3e age labels",str(cell("Figure 3_E",1,"F")).strip()=="9 mo" and str(cell("Figure 3_E",1,"J")).strip()=="12 mo")
    check("Fig. 2 and Fig. 3 genotype labels",cell("Figure 2_D",2,"A")=="Camk2a-Cre" and cell("Figure 3_D",2,"A")=="Camk2a-tTA")

    print("\n=== Y-maze internal consistency ===")
    # Methods: alternation % = alternations / (entries - 2) * 100.
    # Each alternation and entry count is a non-negative integer.
    pairs=[("Figure 2_D","Figure 2_E",["A","B","C","E","F","G","I","J","K"]),
           ("Figure 3_D","Figure 3_E",["A","B","C","E","F","G","I","J","K"]),
           ("Supplementary Figure 2_D","Supplementary Figure 2_E",["A","B","C"]),
           ("Supplementary Figure 3_A","Supplementary Figure 3_B",["A","B"])]
    ym=[];badgroups=[]
    total=oktotal=0
    for ps,es,cols in pairs:
        for c in cols:
            start=2 if ps=="Supplementary Figure 3_A" else (2 if ps.startswith("Supplementary") and not isinstance(cell(ps,2,c),str) else 3)
            if ps=="Supplementary Figure 2_D":
                start=2
            p=column(ps,c,start);e=column(es,c,start)
            check(f"matching Y-maze lengths {ps} {c}",len(p)==len(e))
            alt=[pp*(ee-2)/100 for pp,ee in zip(p,e)]
            ok=[abs(a-round(a))<.001 and -.001<=a<=ee-2+.001 for a,ee in zip(alt,e)]
            total+=len(ok);oktotal+=sum(ok)
            print(f"{ps} {c}: {sum(ok)}/{len(ok)} percentage/entry pairs give an integer alternation count")
            ym.append(dict(sheet=ps,col=c,ok=int(sum(ok)),n=len(ok)))
            if not all(ok):badgroups.append(f"{ps}:{c}")
    print(f"Total consistent: {oktotal}/{total}")
    res["ymaze"]=dict(groups=ym,total=total,ok=oktotal,inconsistent_groups=badgroups)

    e9=column("Figure 3_E","E");p9=column("Figure 3_D","E")
    e12=column("Figure 3_E","I");p12=column("Figure 3_D","I")
    a12=[p*(e-2)/100 for p,e in zip(p12,e12)]
    alt=column("Figure 3_E","A")
    a3=column("Figure 2_D","A")[:10]
    fit=sum(abs(p*(e-2)/100-round(p*(e-2)/100))<.001 for p,e in zip(a3,alt))
    print("Fig. 3d/3e 12-month control implied alternations:",[round(v,3) for v in a12])
    print(f"Fig. 3d A3:A12 (shared percentages) paired with Fig. 3e A3:A10: {fit}/10 consistent")
    check("Fig. 3e 9-month control is consistent 12/12",sum(abs(p*(e-2)/100-round(p*(e-2)/100))<.001 for p,e in zip(p9,e9))==12)
    check("Fig. 3e 12-month control is consistent only 5/12",sum(abs(a-round(a))<.001 for a in a12)==5)
    check("shared Fig. 2d/Fig. 3d percentages match Fig. 3e 6-month entries",fit==10)
    res["paired_fit"]=fit

    print("\n=== Repeated segments within calcium-retention traces ===")
    tr=[]
    for sh,c,label,a,b in TRACES:
        xa=rng(sh,f"{c}{a[0]}:{c}{a[1]}");xb=rng(sh,f"{c}{b[0]}:{c}{b[1]}")
        d=dict(sheet=sh,col=c,label=label,a=list(a),b=list(b),n=len(xa),
               equal=sum(p==q for p,q in zip(xa,xb)),distinct=len(set(xa)),
               time_a=[cell(sh,a[0],0),cell(sh,a[1],0)],time_b=[cell(sh,b[0],0),cell(sh,b[1],0)])
        print(d)
        check(f"{sh} repeated segment",xa==xb)
        tr.append(d)
    coverage=[]
    for sh in ["Figure 1_K","Figure 5_A","Figure 5_C"]:
        for j in range(1,len(S[sh][0])):
            c=openpyxl.utils.get_column_letter(j+1)
            vals=column(sh,c,2)
            cp=repeated_points(sh,c)
            d=dict(sheet=sh,col=c,label=S[sh][0][j],n=len(vals),repeated=len(cp),percent=100*len(cp)/len(vals),distinct=len(set(vals)))
            print(f"{sh} {c} [{d['label']}]: {len(cp)}/{len(vals)} ({d['percent']:.1f}%) covered by repeated >=8-point sequences; {d['distinct']} distinct values")
            coverage.append(d)
    res["traces"]=tr;res["coverage"]=coverage

    print("\n=== Published PDF figures versus source data ===")
    P={p:svg_paths(p) for p in (3,5,6,9)}
    published=[]
    # Centers and vertical tick calibrations read from the PDF vector graphics.
    panels=[
      (6,"Figure 3_E","Fig. 3e",132.469,90, (132.469-106.254)/20,
       [(478.42,"A"),(499.72,"E"),(521.06,"I")]),
      (6,"Figure 3_D","Fig. 3d",131.902344,90,None,
       [(385.15,"A"),(405.96,"E"),(426.77,"I")]),
      (5,"Figure 2_D","Fig. 2d",133.543,90,(133.543-105.270)/75,
       [(377.78,"A")]),
    ]
    # Derive Fig. 3d calibration from its own axis ticks.
    ticks=[]
    for p in P[6]:
        q=p["pts"]
        if len(q)==2 and abs(q[0][1]-q[1][1])<1e-6 and abs(min(q[0][0],q[1][0])-381.45312556)<.01:
            ticks.append(q[0][1])
    ticks=sorted(set(ticks),reverse=True)
    print("Fig. 3d y-axis tick coordinates:",ticks)
    check("Fig. 3d has five ticks for 0, 25, 50, 75, 100",len(ticks)==5)
    scale3d=(ticks[0]-ticks[4])/100
    panels[1]=(*panels[1][:5],scale3d,panels[1][6])

    dotdata={}
    black="rgb(0%, 0%, 0%)"
    for page,sh,label,y0,ytop,scale,groups in panels:
        bp=[p for p in P[page] if p["fill"]==black]
        for cx,c in groups:
            ds=dots(bp,cx,y0,ytop,scale)
            got=np.array(sorted(d[1] for d in ds))
            want=np.array(sorted(column(sh,c)),float)
            print(f"{label} {c}: published dots={len(got)}, source values={len(want)}")
            check(f"{label} {c} published dot count",len(got)==len(want))
            delta=float(np.max(np.abs(got-want)))
            print(f"  max absolute difference: {delta:.4f}; published mean={got.mean():.4f}; source mean={want.mean():.4f}")
            tolerance=.8 if sh!="Figure 3_E" else .25
            check(f"{label} {c} published dots match source data",delta<tolerance)
            published.append(dict(panel=label,col=c,n=len(want),max_abs_diff=delta,source_mean=float(want.mean()),published_mean=float(got.mean())))
            dotdata[(label,c)]=got.tolist()
    res["published_behavior"]=published

    # Trace comparison. Fit x using the start/end of each recording and y from labeled axis ticks.
    trace_specs=[
      (3,"Figure 1_K","C","rgb(0%, 50.195312%, 0%)",394.5,27.44,None),
      (9,"Figure 5_A","C","rgb(100%, 0%, 0%)",129.02,12.890,None),
      (9,"Figure 5_C","B","rgb(0%, 0%, 0%)",128.21,12.488,None),
    ]
    # Use exact tick coordinates for y calibration.
    calibration={
      "Figure 1_K":(306.465,1.0,(319.820-266.461)/4.0),
      "Figure 5_A":(116.125,1.0,(116.125-77.453)/3.0),
      "Figure 5_C":(115.723,1.0,(115.723-90.746)/2.0),
    }
    pubtr=[];pubcurves={}
    for page,sh,c,color,_,_,_ in trace_specs:
        candidates=[]
        for p in P[page]:
            q=p["pts"]
            if len(q)<400 or p["stroke"]!=color:continue
            xs=[a[0] for a in q];ys=[a[1] for a in q]
            if sh=="Figure 1_K" and not (330<min(xs)<335 and 260<min(ys)<310):continue
            if sh=="Figure 5_A" and not (85<min(xs)<92 and max(ys)<130):continue
            if sh=="Figure 5_C" and not (330<min(xs)<340 and max(ys)<130):continue
            candidates.append(p)
        check(f"{sh} published curve found",len(candidates)==1)
        pts=np.array(candidates[0]["pts"])
        yref,vref,sc=calibration[sh]
        py=vref+(yref-pts[:,1])/sc
        rr=[r for r in S[sh][1:] if len(r)>CI(c)-1 and num(r[0]) and num(r[CI(c)-1])]
        t=np.array([r[0] for r in rr],float);v=np.array([r[CI(c)-1] for r in rr],float)
        px=pts[:,0]
        # The curves share the beginning and end of the deposited recording.
        tt=t[0]+(px-px.min())/(px.max()-px.min())*(t[-1]-t[0])
        interp=np.interp(tt,t,v)
        diff=np.abs(py-interp)
        corr=float(np.corrcoef(py,interp)[0,1])
        d=dict(sheet=sh,col=c,pdf_points=len(pts),correlation=corr,median_abs_diff=float(np.median(diff)),p95_abs_diff=float(np.percentile(diff,95)))
        print(d)
        d["matches"]=bool(corr>.98 and d["median_abs_diff"]<.1)
        if sh=="Figure 5_C":
            print("NOTE: Fig. 5c published curve does not align with the deposited trace under this time mapping; reported as a discrepancy.")
        else:
            check(f"{sh} published curve matches source data",d["matches"])
        pubtr.append(d);pubcurves[sh]=(tt,py)

    res["published_traces"]=pubtr

    if args.figures:
        make_figures(res,P,dotdata,pubcurves)
    with open(os.path.join(ROOT,"results.json"),"w") as f:
        json.dump(res,f,indent=2)
    print(f"\n{sum(ok for _,ok in checks)}/{len(checks)} checks passed.")

def render_crop(page,box,dpi=220):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        base=os.path.join(td,"p")
        subprocess.run(["pdftoppm","-f",str(page),"-l",str(page),"-r",str(dpi),"-png","-singlefile",PDF,base],check=True)
        im=Image.open(base+".png").convert("RGB")
        k=dpi/72
        return im.crop(tuple(int(round(v*k)) for v in box))

def make_figures(res,P,dotdata,pubcurves):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(FIG,exist_ok=True)
    plt.rcParams.update({"font.size":10,"font.family":"DejaVu Sans"})

    fig=plt.figure(figsize=(14,10),layout="constrained")
    gs=fig.add_gridspec(2,1,height_ratios=[1,1.15])
    ax=fig.add_subplot(gs[0]);ax.axis("off")
    ax.set_title("A. Identical behavioral source-data sequences under different group labels",loc="left",fontweight="bold")
    rows=[]
    for b in res["behavioral"]:
        rows.append([b["assay"],f'{b["a"]} {b["a_range"]}\n{b["a_label"]}',f'{b["b"]} {b["b_range"]}\n{b["b_label"]}',f'{b["equal"]}/{b["n"]}'])
    tb=ax.table(cellText=rows,colLabels=["Assay","First occurrence","Second occurrence","Identical values"],
                colWidths=[.23,.31,.31,.15],loc="center",cellLoc="left",bbox=[0,0,1,.94])
    tb.auto_set_font_size(False);tb.set_fontsize(9)
    for (r,c),cl in tb.get_celld().items():
        cl.set_edgecolor("#cccccc")
        if r==0:
            cl.set_facecolor("#e6e6e6");cl.set_text_props(fontweight="bold")
    sub=gs[1].subgridspec(1,3,width_ratios=[1.25,1,1])
    ax=fig.add_subplot(sub[0])
    ax.imshow(render_crop(6,(355,53,540,143)));ax.axis("off")
    ax.set_title("B. Published Fig. 3d–e (PDF crop)",loc="left",fontweight="bold")
    ax=fig.add_subplot(sub[1])
    sc=np.arange(1,13)
    src=column("Figure 3_E","I")
    ax.plot(sc,sorted(src),"o-",color="black",label="Source data: 9 and 12 mo")
    ax.plot(sc,dotdata[("Fig. 3e","E")],"x",ms=9,color="#d95f02",label="Published dots: 9 mo")
    ax.plot(sc,dotdata[("Fig. 3e","I")],"s",ms=11,mfc="none",color="#1f78b4",label="Published dots: 12 mo")
    ax.set(xlabel="Rank",ylabel="Y-maze arm entries",ylim=(0,30),xticks=[1,3,6,9,12])
    ax.set_title("C. Fig. 3e control dots",loc="left",fontweight="bold")
    ax.legend(fontsize=8,loc="upper left")

    ax=fig.add_subplot(sub[2])
    vals=sorted(column("Figure 2_D","A")[:10])
    ax.plot(range(1,11),vals,"o-",color="black",label="Source data: Fig. 2d / 3d")
    ax.plot(range(1,11),dotdata[("Fig. 2d","A")][:10],"x",ms=9,color="#d95f02")
    ax.remove()
    # Fig. 2d has 20 dots, only the first ten rows of which match Fig. 3d.
    ax=fig.add_subplot(sub[2])
    a=np.sort(column("Figure 2_D","A"));pa=np.array(dotdata[("Fig. 2d","A")])
    ax.plot(np.arange(1,len(a)+1),a,"o-",color="black",label="Source data: Fig. 2d")
    ax.plot(np.arange(1,len(pa)+1),pa,"x",ms=9,color="#d95f02",label="Published dots: Fig. 2d")
    ax.set(xlabel="Rank",ylabel="Y-maze alternation (%)",ylim=(0,100),xticks=[1,5,10,15,20])
    ax.set_title("D. Fig. 2d control dots",loc="left",fontweight="bold")
    ax.legend(fontsize=8,loc="lower right")
    fig.savefig(os.path.join(FIG,"fig1_behavioral_reuse.png"),dpi=150)
    plt.close(fig)

    fig,axes=plt.subplots(3,2,figsize=(14,11),layout="constrained",gridspec_kw={"width_ratios":[1.25,1]})
    for i,(sh,c,label,a,b) in enumerate(TRACES):
        rr=S[sh][1:]
        t=[];v=[];rows=[]
        for j,r in enumerate(rr,2):
            if len(r)>=CI(c) and num(r[0]) and num(r[CI(c)-1]):
                t.append(r[0]);v.append(r[CI(c)-1]);rows.append(j)
        t=np.array(t);v=np.array(v);rows=np.array(rows)
        ax=axes[i,0]
        pt,pv=pubcurves[sh]
        ax.plot(pt,pv,color="#9e9e9e",lw=3,label="Published PDF curve (time alignment differs)" if sh=="Figure 5_C" else "Published PDF curve")
        ax.plot(t,v,color="#2166ac",lw=.9,label="Source data")
        cov=repeated_points(sh,c)
        mask=np.array([r in cov for r in rows])
        ax.scatter(t[mask],v[mask],s=6,color="#d7301f",zorder=3,label="Later copy of a repeated segment")
        name=sh.replace("Figure ","Fig. ").replace("_","").lower()
        name="F"+name[1:]
        ax.set(title=f'{name}: {label}',xlabel="Time (s)",ylabel="Calcium signal (F/F0)")
        ax.legend(fontsize=8,loc="upper left")
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax=axes[i,1]
        xa=rng(sh,f"{c}{a[0]}:{c}{a[1]}");xb=rng(sh,f"{c}{b[0]}:{c}{b[1]}")
        k=np.arange(1,len(xa)+1)
        ax.plot(k,xa,"o-",ms=3,lw=1.5,color="#2166ac",label=f"Rows {a[0]}–{a[1]} ({cell(sh,a[0],0):.1f}–{cell(sh,a[1],0):.1f} s)")
        ax.plot(k,xb,"x",ms=4,color="#d7301f",label=f"Rows {b[0]}–{b[1]} ({cell(sh,b[0],0):.1f}–{cell(sh,b[1],0):.1f} s)")
        ax.set(title=f"{name}: {len(xa)} identical consecutive values",xlabel="Position within segment (points)",ylabel="Calcium signal (F/F0)")
        ax.legend(fontsize=8)
    fig.savefig(os.path.join(FIG,"fig2_repeated_calcium_traces.png"),dpi=150)
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(11,4.8),layout="constrained")
    p9=column("Figure 3_D","E");e9=column("Figure 3_E","E")
    p12=column("Figure 3_D","I");e12=column("Figure 3_E","I")
    a9=[p*(e-2)/100 for p,e in zip(p9,e9)]
    a12=[p*(e-2)/100 for p,e in zip(p12,e12)]
    idx=np.arange(1,13)
    ax.plot(idx,a9,"o-",color="#2166ac",label="9 months: Fig. 3d E / Fig. 3e E")
    ax.plot(idx,a12,"s--",color="#d7301f",label="12 months: Fig. 3d I / Fig. 3e I")
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2))
    ax.set(xlabel="Row within control group",ylabel="Implied number of alternations",
           title="Y-maze: alternations implied by percentage × (arm entries − 2) / 100",
           xticks=idx,ylim=(0,16))
    ax.grid(axis="y",alpha=.3);ax.legend()
    fig.savefig(os.path.join(FIG,"fig3_ymaze_consistency.png"),dpi=150)
    plt.close(fig)

if __name__=="__main__":
    main()
