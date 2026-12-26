"""Draw the round 2 results chart shown in the README, from the published reports.

Intervals are a bootstrap over tasks, because repeats of one task are not independent.

Usage: python benchmark/chart.py   (needs matplotlib)
"""
import re,random
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent; R=HERE/"results"; d={}
for f in("round-2","round-2-local"):
    tab=(R/f/"report.md").read_text(encoding="utf-8").split("## By task")[1].split("## Failed")[0]
    rows=[[c.strip() for c in l.split("|")[1:-1]] for l in tab.splitlines() if l.startswith("| ")]
    for r in rows[1:]:
        v=[int(c.split("/")[0]) for c in r[2:]]
        for i in range(0,len(v),2): d.setdefault(rows[0][2+i].rsplit(",",1)[0],{})[r[0]]=(v[i],v[i+1])
names=[("sonnet","Claude Sonnet 4.6","cloud"),("haiku","Claude Haiku 4.5","cloud, smaller"),("qwen","Qwen3 14B","runs on a PC"),("gemma","Gemma 2 9B","runs on a PC")]
rng=random.Random(20261224); data=[]
def ci(g):
    b=sorted(sum(rng.choices(g,k=len(g)))/len(g)*100 for _ in range(20000)); return b[500],b[19499]
allm=[]
for k,n,s in names:
    t=next(v for m,v in d.items() if k in m); assert len(t)==15
    g=[(b-a)/3 for a,b in t.values()]; allm.append(t)
    data.append((n,s,sum(a for a,_ in t.values())/45*100,sum(b for _,b in t.values())/45*100,sum(g)/15*100,*ci(g)))
avg=[sum((t[k][1]-t[k][0])/3 for t in allm)/4 for k in allm[0]]
data.append(("Average of all four","",None,None,sum(avg)/15*100,*ci(avg)))
for r in data: print(r)
INK,MUT,GRID,BLUE,GRAY="#191919","#666666","#e4e4e4","#257de0","#8c8c8c"
plt.rcParams.update({"font.family":["Segoe UI","Arial","DejaVu Sans"],"font.size":15,"text.color":INK})
fig=plt.figure(figsize=(12,9),dpi=150,facecolor="white")
A=fig.add_axes([.215,.245,.41,.475]); B=fig.add_axes([.685,.245,.285,.475]); Y=[4.3,3.3,2.3,1.3,0]
for ax in(A,B):
    ax.set_ylim(-.6,4.9); ax.set_yticks([]); ax.tick_params(length=0,colors=MUT,labelsize=13)
    [s.set_visible(False) for s in ax.spines.values()]; ax.grid(axis="x",color=GRID,lw=1); ax.set_axisbelow(True)
A.set_xlim(-3,108); A.set_xticks([0,25,50,75,100],["0","25","50","75","100%"]); B.set_xlim(-14,56); B.set_xticks([0,25,50],["0","+25","+50"])
B.axvline(0,color="#9a9a9a",lw=1.5)
for y,(n,s,a,b,g,lo,hi) in zip(Y,data):
    last=a is None
    A.text(-6,y+(0 if last else .12),n,ha="right",va="center",fontweight="semibold",fontsize=15)
    if s: A.text(-6,y-.23,s,ha="right",va="center",color=MUT,fontsize=12.5)
    if last: A.text(0,y,"9 of 15 tasks improved, 1 got worse, 5 same",va="center",color=MUT,fontsize=13,bbox=dict(fc="white",ec="none",pad=3))
    else:
        A.plot([a,b],[y,y],color="#a9cdf6",lw=5,solid_capstyle="round",zorder=2)
        A.scatter([a],[y],s=150,color=GRAY,ec="white",lw=2,zorder=3); A.scatter([b],[y],s=150,color=BLUE,ec="white",lw=2,zorder=3)
        A.text(a,y+.27,f"{a:.0f}%",ha="center",color=MUT,fontsize=13.5); A.text(b,y+.27,f"{b:.0f}%",ha="center",fontweight="semibold",fontsize=14.5)
    c=INK if last else BLUE
    B.plot([lo,hi],[y,y],color=c,lw=2); [B.plot([x,x],[y-.09,y+.09],color=c,lw=2) for x in(lo,hi)]
    B.scatter([g],[y],s=150,color=c,marker="D" if last else "o",ec="white",lw=2,zorder=3)
    B.text(g,y+.27,f"{g:+.0f}",ha="center",fontweight="semibold",fontsize=14.5)
fig.text(.035,.935,"Tested reference material makes AI models write better SQL",fontsize=25,fontweight="bold")
fig.text(.035,.888,"Share of correct answers on 15 SQL Server tasks. Every answer was run on a real database.",fontsize=15.5,color=MUT)
fig.text(.215,.785,"A   Correct answers",fontsize=16,fontweight="semibold"); fig.text(.685,.785,"B   Gain in percentage points",fontsize=16,fontweight="semibold")
for x,c,t in((.222,GRAY,"Without"),(.322,BLUE,"With the knowledge base")):
    fig.text(x,.746,"●",color=c,fontsize=15,va="center"); fig.text(x+.019,.747,t,fontsize=13.5,color=MUT,va="center")
fig.text(.685,.747,"with 95% confidence interval",fontsize=13.5,color=MUT,va="center")
fig.text(.035,.048,"n = 45 answers per model and condition (15 tasks × 3 repeats). Intervals: bootstrap over tasks. Average gain: p = 0.006, exact sign-flip test.\n"
 "The two models on a PC were given the matching topic; the Claude models had to find it. Tested 24 December 2026, before later corrections.\n"
 "Data and method: github.com/dataandbytes/ms-sqlserver-knowledgebase",fontsize=11.8,color=MUT,linespacing=1.55)
fig.savefig(HERE/"results-chart.png",facecolor="white")
