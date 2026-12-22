"""Five more claims that well-known money books make, run on the same data.
1 a tenth of all you earn   2 start early   3 borrow to invest, and "inflation pays your debts"
4 what is left over when the 25/30 times rule works   5 the doubling promise   6 the best years"""
import json,numpy as np,pandas as pd,tests as T
S=T.SAMPLE; R={}; G={x:T.path(x,1970,2025) for x in S}
rs,rg,rd={},{},{}
for x,g in G.items(): rs[x]=g.shares/g.prices; rg[x]=g.gold/g.prices; rd[x]=g.deposit/g.prices
d95={x:T.path(x,1995,2025).dollars.dropna() for x in S}; clim={x:(lambda k:'calm' if k==0 else 'mixed' if k<4 else 'stormy')(int((d>=1.2).sum())) for x,d in d95.items()}
us=pd.Series({i:T.SHARES[i+1]/T.SHARES[i]*(1-T.LAG)*(1-T.FEE)*T.USP[i]/T.USP[i+1] for i in range(1970,2025)})
def grow(r,put=None):
    v=0
    for k,q in enumerate(r): v=(v+(1 if put is None else put[k]))*q
    return v
q05=lambda s,p:round(float(np.quantile(s,p)),3)
# 1 ---- a tenth: pot after n years, in years of spending (spending = income - saving)
HY={'shares':lambda x:rs[x],'deposit':lambda x:rd[x],'half gold half shares':lambda x:(rs[x]+rg[x])/2}
R['tenth']={}
for n,last in((20,2005),(30,1995),(40,1985)):
    for h,f in HY.items():
        v=[(x,s,grow(a)) for x in S for s in range(1970,last+1) if np.isfinite(a:=f(x).reindex(range(s,s+n)).values).all()]
        if len(v)<30: continue
        w=np.array([k[2] for k in v]); o=dict(n=len(w),countries=len({k[0] for k in v}),starts=len({k[1] for k in v}))
        for r in(.1,.15,.2):
            p=w*r/(1-r); o[f'{r}']=dict(median=round(np.median(p),1),low10=q05(p,.1),high10=q05(p,.9),over5=round((p>=5).mean(),3),over10=round((p>=10).mean(),3),over30=round((p>=30).mean(),3))
        R['tenth'][f'{n}y {h}']=o
    w=np.array([grow(us.reindex(range(s,s+n)).values) for s in range(1970,last+1)]); R['tenth'][f'{n}y US shares']=round(float(np.median(w))/9,1)
# 2 ---- start early: ten years then nothing, or nothing for ten years and then thirty
a=[1]*10+[0]*30; b=[0]*10+[1]*30; v=[]
for x in S:
    for s in range(1970,1986):
        r=rs[x].reindex(range(s,s+40)).values
        if np.isfinite(r).all(): v.append((x,s,grow(r,a),grow(r,b)))
d=pd.DataFrame(v,columns='c s early late'.split()); d['won']=d.early>d.late; d['ratio']=d.early/d.late
R['early']=dict(n=len(d),countries=d.c.nunique(),early_won=round(d.won.mean(),3),median_ratio=round(d.ratio.median(),2),low10=q05(d.ratio,.1),high10=q05(d.ratio,.9),by_start={int(s):[len(g),round(g.won.mean(),2),round(g.ratio.median(),2)] for s,g in d.groupby('s')},
  textbook={k:round(grow([1+k]*40,a)/grow([1+k]*40,b),2) for k in(.03,.04,.05,.06,.07,.08,.1,.12)},break_even=next(k/1000 for k in range(1,200) if grow([1+k/1000]*40,a)>grow([1+k/1000]*40,b)),US=[int(sum(grow(z:=us.reindex(range(s,s+40)).values,a)>grow(z,b) for s in range(1970,1986))),16])
# 3 ---- borrow at the local lending rate and invest, against investing the same payments as they fall due
L=T.wdi('fr_inr_lend'); o=[]; real=[]
for x in S:
    if x not in L: continue
    i_=L[x].interpolate(limit=2,limit_area='inside')
    for n in(5,10):
        for s in range(1980,2026-n):
            i=i_.get(s,np.nan)/100; g=G[x].reindex(range(s,s+n)); p=np.concatenate([[1],np.cumprod(g.prices.values)])
            if not(np.isfinite(i) and i>0 and np.isfinite(p).all()): continue
            pay=i/(1-(1+i)**-n); real.append((x,s,n,(pay/p[1:]).sum(),(1+i)/g.prices.values[0]))
            for h in('shares','gold'):
                q=g[h].values
                if not np.isfinite(q).all(): continue
                A=q.prod(); B=sum(pay*np.prod(q[k:]) for k in range(1,n+1)); o.append((x,s,n,h,A/p[-1],B/p[-1]))
o=pd.DataFrame(o,columns='c s n h A B'.split()); o['adv']=o.A-o.B; o['cl']=o.c.map(clim)
R['borrow_invest']={f'{h} {n}y':dict(n=len(g),countries=g.c.nunique(),starts=[int(g.s.min()),int(g.s.max())],won=round((g.adv>0).mean(),3),median=round(g.adv.median(),3),worst20=q05(g.adv,.05),worst10=q05(g.adv,.1),best10=q05(g.adv,.9),by_climate={c:[len(k),round((k.adv>0).mean(),2),round(k.adv.median(),2)] for c,k in g.groupby('cl')},by_start={str(b):[len(k),round((k.adv>0).mean(),2)] for b,k in g.groupby(pd.cut(g.s,[1979,1989,1994,1999,2004,2009,2014,2020]),observed=True)}) for (h,n),g in o.groupby(['h','n'])}
r=pd.DataFrame(real,columns='c s n cost real1'.split()); r['cl']=r.c.map(clim)
for n,g in r.groupby('n'): R[f'loan_real_cost_{n}y']=dict(n=len(g),countries=g.c.nunique(),starts=[int(g.s.min()),int(g.s.max())],inflation_paid=round((g.cost<1).mean(),3),median=round(g.cost.median(),3),cheap10=q05(g.cost,.1),dear10=q05(g.cost,.9),by_climate={c:[len(k),round((k.cost<1).mean(),2),round(k.cost.median(),2)] for c,k in g.groupby('cl')},by_start={str(b):[len(k),round((k.cost<1).mean(),2),round(k.cost.median(),2)] for b,k in g.groupby(pd.cut(g.s,[1979,1989,1994,1999,2004,2009,2014,2020]),observed=True)})
z=r[(r.n==5)&(r.s>=1995)]; R['loan_real_one_year_from_1995']=dict(n=len(z),below_prices=round((z.real1<1).mean(),3),median=round(z.real1.median(),3)); R['loan_real_5y_from_1995']=dict(n=len(z),inflation_paid=round((z.cost<1).mean(),3),median=round(z.cost.median(),3),climate={c:[len(k),round((k.cost<1).mean(),2),round(k.cost.median(),2)] for c,k in z.groupby('cl')})
# 4 ---- what is left when it works: 60/40, thirty years, spending taken at the start of each year
def left(r,m):
    v=m
    for q in r:
        v=(v-1)*q
        if v<=0: return 0.
    return v
def mix(x,s,n):
    if x=='US': return np.array([(.6*T.SHARES[i+1]/T.SHARES[i]*(1-T.LAG)*(1-T.FEE)+.4*T.BONDS[i+1]/T.BONDS[i]*(1-T.FEE))*T.USP[i]/T.USP[i+1] for i in range(s,s+n)])
    g=G[x].reindex(range(s,s+n)); return ((.6*g.shares+.4*g.bonds)/g.prices).values
M=[(x,s,q) for x in S for s in range(1970,1996) if np.isfinite(q:=mix(x,s,30)).all()]; R['left_over']={}
for m in(20,25,30,33,40):
    w=np.array([left(q,m) for _,_,q in M]); U=np.array([left(mix('US',s,30),m) for s in range(1970,1996)])
    R['left_over'][m]=dict(n=len(w),countries=len({k[0] for k in M}),failed=round((w<=0).mean(),3),median=round(np.median(w),1),as_much_as_began=round((w>=m).mean(),3),double=round((w>=2*m).mean(),3),low25=q05(w,.25),US=[int((U<=0).sum()),round(float(np.median(U)),1),int((U>=m).sum()),int((U>=2*m).sum())])
# halfway check: 30 times; after ten years, what did the pile in years of spending say about the end?
k=[(lambda a,b:(a,b))(left(q[:10],30),left(q,30)) for _,_,q in M]; k=pd.DataFrame(k,columns=['ten','end']); R['ten_year_exam']={str(b):dict(n=len(g),failed=round((g.end<=0).mean(),3),median_end=round(g.end.median(),1)) for b,g in k.groupby(pd.cut(k.ten,[-1,15,20,25,30,40,999]),observed=True)}
M5=[(x,s,q) for x in S for s in (2000,) if np.isfinite(q:=mix(x,s,25)).all()]; k=pd.DataFrame([(left(q[:10],30),left(q,30)) for _,_,q in M5],columns=['ten','end']); R['ten_year_exam_2000']={str(b):dict(n=len(g),failed=round((g.end<=0).mean(),3)) for b,g in k.groupby(pd.cut(k.ten,[-1,15,20,25,30,999]),observed=True)}
# 5 ---- the doubling promise
o=[]
for x in S:
    g=T.path(x,1995,2025)
    for s in range(1995,2021):
        n=1.;p=1.
        for t in range(s,2025):
            a,b=g.deposit.get(t,np.nan),g.prices.get(t,np.nan)
            if not(np.isfinite(a) and np.isfinite(b)): break
            n*=a;p*=b
            if n>=2: o.append((x,s,t-s+1,n/p,g.deposit[s]-1)); break
d=pd.DataFrame(o,columns='c s years real rate'.split()); R['doubling']=dict(n=len(d),countries=d.c.nunique(),years=float(d.years.median()),real_median=round(d.real.median(),2),lost=round((d.real<1).mean(),3),really_doubled=round((d.real>=2).mean(),3),low10=q05(d.real,.1),high10=q05(d.real,.9),by_speed={str(b):[len(g),round(g.real.median(),2),round((g.real<1).mean(),2)] for b,g in d.groupby(pd.cut(d.years,[0,5,8,12,18,30]),observed=True)})
# 6 ---- how much came from the best years: one sum left for twenty years, starts 1975-2005
o=[]
for x in S:
    for s in range(1975,2006):
        q=rs[x].reindex(range(s,s+20)).values
        if np.isfinite(q).all(): z=np.sort(q); o.append((q.prod(),z[:-1].prod(),z[:-2].prod(),z[:-3].prod(),z[1:].prod(),z[2:].prod()))
o=np.array(o); R['best_years']=dict(n=len(o),**{k:round(float(np.median(o[:,i])),2) for i,k in enumerate(['all','without_best_1','without_best_2','without_best_3','without_worst_1','without_worst_2'])},lost_without_best2=round((o[:,2]<1).mean(),3))
# where do the best years stand? the two best of each twenty, and the year before them
b=[0,0,0]
for x in S:
    for s in range(1975,2006):
        q=rs[x].reindex(range(s-1,s+20)).values
        if np.isfinite(q).all():
            for j in np.argsort(q[1:])[-2:]: b[0]+=1; b[1]+=q[j]<1; b[2]+=(q[max(j-1,0):j+1]<1).any()
R['best_years'].update(best_follow_a_fall=round(b[1]/b[0],3),fall_in_two_years_before=round(b[2]/b[0],3),all_years_follow_a_fall=round(float(np.mean([v<1 for r in rs.values() for v in r.reindex(range(1975,2024)).dropna().values])),3))
# early or late, in deposits
v=[(grow(r,a),grow(r,b_)) for a,b_ in(([1]*10+[0]*30,[0]*10+[1]*30),) for x in S for s in range(1970,1986) if np.isfinite(r:=rd[x].reindex(range(s,s+40)).values).all()]; v=np.array(v)
R['early_deposit']=dict(n=len(v),early_won=round((v[:,0]>v[:,1]).mean(),3),ratio=round(float(np.median(v[:,0]/v[:,1])),2))
# ten years early AND going on: what each decade of a forty-year saver was worth at the end
v=np.array([[grow(r,[1 if d*10<=k<d*10+10 else 0 for k in range(40)]) for d in range(4)] for x in S for s in range(1970,1986) if np.isfinite(r:=rs[x].reindex(range(s,s+40)).values).all()]); w=v/v.sum(1,keepdims=True); R['decades']=[round(float(k),2) for k in w.mean(0)]
# 7 ---- a rule with two rails: start at 1/m; below LO years of current spending cut a tenth, above HI raise a tenth
def rails(r,m,lo,hi):
    v=m;c=1.;t=0.;low=1.
    for q in r:
        if v<lo*c: c*=.9
        elif v>hi*c: c*=1.1
        c_=min(c,v); t+=c_; low=min(low,c_); v=(v-c_)*q
        if v<=1e-9 and c_<c: return 0.,t/len(r),0.,c
    return v,t/len(r),low,c
R['rails']={}
for m in(25,30):
    for lo,hi in((0,1e9),(20,1e9),(20,40),(20,35),(15,40)):
        w=np.array([rails(q,m,lo,hi) for _,_,q in M]); U=np.array([rails(mix('US',s,30),m,lo,hi) for s in range(1970,1996)])
        w2=np.array([rails(q,m,lo,hi) for _,_,q in M5])
        R['rails'][f'start {m}, cut under {lo}, raise over {hi}']=dict(failed=round((w[:,2]<=0).mean(),3),under_70pc=round((w[:,2]<.7).mean(),3),under_80pc=round((w[:,2]<.8).mean(),3),lowest_median=round(float(np.median(w[:,2])),2),lowest_worst10=q05(w[:,2],.1),average_spending=round(float(np.median(w[:,1])),2),avg_low10=q05(w[:,1],.1),left=round(float(np.median(w[:,0])),1),left_in_years=round(float(np.median(w[:,0]/w[:,3])),1),class2000=dict(n=len(w2),failed=round((w2[:,2]<=0).mean(),3),lowest_median=round(float(np.median(w2[:,2])),2),lowest_worst10=q05(w2[:,2],.1),avg=round(float(np.median(w2[:,1])),2)))
# 8 ---- further checks on the results above
F1=(1-T.LAG)
def sh(x,s,n,lag=True): return rs[x].reindex(range(s,s+n)).values/(1 if lag else F1)
a=[1]*10+[0]*30; b=[0]*10+[1]*30; v=[(grow(r,a),grow(r,b)) for x in S for s in range(1970,1986) if np.isfinite(r:=sh(x,s,40,False)).all()]; v=np.array(v)
R['early_no_markdown']=dict(n=len(v),won=round((v[:,0]>v[:,1]).mean(),3),ratio=round(float(np.median(v[:,0]/v[:,1])),2),US=int(sum(grow(z:=us.reindex(range(s,s+40)).values/F1,a)>grow(z,b) for s in range(1970,1986))))
k=pd.Series({x:(T.FXR[x].get(2000,np.nan)/T.FXR[x].get(1980,np.nan))/(T.P[x].get(2000,np.nan)/T.P[x].get(1980,np.nan))*(T.USP[2000]/T.USP[1980]) for x in S}).replace(np.inf,np.nan).dropna(); R['real_dollar_1980_2000']=dict(n=len(k),median=round(k.median(),2),dearer=round((k>1).mean(),2))
R['reach30_any_year_to_40']={}
for r in(.1,.15,.2):
    h=[]
    for x in S:
        for s in range(1970,1986):
            q=sh(x,s,40)
            if not np.isfinite(q).all(): continue
            p=0;ok=False
            for z in q: p=(p+r)*z; ok|=p>=30*(1-r)
            h.append(ok)
    R['reach30_any_year_to_40'][r]=round(np.mean(h),3)
o_=[(x,s,grow(sh(x,s,n))/9,grow(rd[x].reindex(range(s,s+n)).values)/9,n) for n,l in((20,2005),(30,1995),(40,1985)) for x in S for s in range(1970,l+1) if np.isfinite(sh(x,s,n)).all() and np.isfinite(rd[x].reindex(range(s,s+n)).values).all()]; o_=pd.DataFrame(o_,columns='x s sh dep n'.split()); R['tenth_same_cases']={int(n):[len(g),round(g.sh.median(),1),round(g.dep.median(),1)] for n,g in o_.groupby('n')}
w=[sum(1.052**(40-k) for k in range(d*10,d*10+10)) for d in range(4)]; R['decades_at_5.2']=[round(k/sum(w),2) for k in w]
# borrow and invest: no markdown; by first-year real rate; both assets by start
bi=[]
for x in S:
    if x not in L: continue
    i_=L[x].interpolate(limit=2,limit_area='inside')
    for n in(5,10):
        for s in range(1980,2026-n):
            i=i_.get(s,np.nan)/100; g=G[x].reindex(range(s,s+n)); p=np.concatenate([[1],np.cumprod(g.prices.values)])
            if not(np.isfinite(i) and i>0 and np.isfinite(p).all() and np.isfinite(g.shares.values).all()): continue
            pay=i/(1-(1+i)**-n); prev=G[x].prices.get(s-1,np.nan) if s>1970 else np.nan; row=[x,s,n,(1+i)/g.prices.values[0]-1,(1+i)/prev-1 if np.isfinite(prev) else np.nan,(pay/p[1:]).sum(),i-(g.prices.values[0]-1),i-(prev-1)]
            for lagf in(1,F1):
                q=g.shares.values/lagf; row.append((q.prod()-sum(pay*np.prod(q[k:]) for k in range(1,n+1)))/p[-1])
            bi.append(row)
bi=pd.DataFrame(bi,columns='c s n r1 r0 cost g1 g0 adv adv0'.split())
R['borrow_no_markdown']={int(n):[len(g),round((g.adv0>0).mean(),3),round(g.adv0.median(),3)] for n,g in bi.groupby('n')}
R['borrow_2000_2002_no_markdown']=round((bi[(bi.n==5)&bi.s.between(2000,2002)].adv0>0).mean(),3)
for nm,col in(('first_year','g1'),('year_before','g0')):
    g5=bi[bi.n==5].dropna(subset=[col]); R[f'borrow_by_gap_{nm}']={str(k):[len(g),round((g.adv>0).mean(),2),round((g.cost<1).mean(),2),round(g.cost.median(),2)] for k,g in g5.groupby(pd.cut(g5[col],[-9,0,.05,.1,.2,9]),observed=True)}
g5=bi[(bi.n==5)].dropna(subset=['g0']); win=g5[g5.cost<1]; R['inflation_winners']=dict(n=len(win),rate_below_last_year=round((win.g0<0).mean(),2),of_1980s=round((win[win.s<1990].g0<0).mean(),2),won_if_below=round((g5[g5.g0<0].cost<1).mean(),2),n_below=int((g5.g0<0).sum()),won_if_above=round((g5[g5.g0>=0].cost<1).mean(),2))
# January division in detail (30, 15, 40)
Z=[]
for x,s,q in M:
    v=30.;c=1.;cs=[]
    for z in q:
        if v<15*c: c*=.9
        elif v>40*c: c*=1.1
        p=min(c,v); cs.append(p); v=(v-p)*z
    cs=np.array(cs); Z.append((s,(cs<.7).sum(),left(q,30)<=0,*[cs[k] for k in(4,9,14,19,29)]))
Z=pd.DataFrame(Z,columns='s below rigid_failed y5 y10 y15 y20 y30'.split()); b7=Z[Z.below>0]; R['january']=dict(cases_below=len(b7),share=round(len(b7)/len(Z),3),years_below_median=float(b7.below.median()),would_have_been_fine=round((~b7.rigid_failed).mean(),2),median_spending={k:round(Z[k].median(),2) for k in('y5','y10','y15','y20','y30')},starts_of_low_ten=None)
kk=pd.DataFrame([(s,left(q[:10],30),left(q,30)) for x,s,q in M],columns='s ten end'.split()); R['exam_more']=dict(low_n=int((kk.ten<=15).sum()),low_1970_73=int(((kk.ten<=15)&kk.s.between(1970,1973)).sum()),lowest_end_above25=round(kk[kk.ten>25].end.min(),1))
# posters: deposits that began at 11-13%, doubled within six years?
h=[]
for x in S:
    g=T.path(x,1995,2025).deposit
    for s in range(1995,2020):
        z=g.reindex(range(s,s+6)).values
        if np.isfinite(z).all() and .11<=z[0]-1<=.13: h.append(z.prod()>=2)
R['doubled_in_six']=[len(h),round(np.mean(h),2)]
json.dump(R,open(T.O+'summary_books.json','w'),indent=1,default=float)
if __name__=='__main__': print(json.dumps(R,indent=0,default=float))
