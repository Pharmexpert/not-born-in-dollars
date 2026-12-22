"""Tests suggested by reading three more books (Benito; Marshall and Bansal; Blank). Run after tests.py.
1 is the climate of a currency still a guide in years it was not drawn from?   2 how long must the early saver save?
3 a floor and a share, in place of a fixed sum   4 the daily coffee, before and after prices
5 "count in a strong currency and inflation disappears"   6 changing into dollars after the storm has come"""
import json,numpy as np,pandas as pd,tests as T
S=T.SAMPLE; R={}; q05=lambda s,p:round(float(np.quantile(s,p)),3)
G={x:T.path(x,1970,2025) for x in S}; rs={x:g.shares/g.prices for x,g in G.items()}; rd={x:g.deposit/g.prices for x,g in G.items()}; rn={x:g.dollars/g.prices for x,g in G.items()}
def grow(r,put):
    v=0.
    for q,p in zip(r,put): v=(v+p)*q
    return v
# 1 ---- draw the map from 1995-2010, use it in 2010-2025
Q=pd.concat([T.path(x,1995,2025).assign(c=x) for x in S]).reset_index(names='t'); F=Q.dropna(subset=['dollars'])
cnt=lambda f:f.groupby('c').dollars.apply(lambda s:int((s>=1.2).sum()))
cut=lambda s:pd.cut(s,[-1,0,2,99],labels=['calm','mixed','stormy']).astype(str)
A,B=cnt(F[F.t<2010]),cnt(F[F.t>=2010]); k=pd.DataFrame({'a':A,'b':B}).dropna(); k['A'],k['B']=cut(k.a),cut(k.b)
R['map']=dict(n=len(k),first=k.A.value_counts().to_dict(),second=k.B.value_counts().to_dict(),same=int((k.A==k.B).sum()),moves={f'{a}>{b}':int(((k.A==a)&(k.B==b)).sum()) for a in('calm','mixed','stormy') for b in('calm','mixed','stormy')},storm_later={a:round(float((k[k.A==a].b>0).mean()),3) for a in('calm','mixed','stormy')},calm_then_two_or_more=sorted(T.NAME[c] for c in k.index[(k.A=='calm')&(k.b>=2)]),stormy_then_none=sorted(T.NAME[c] for c in k.index[(k.A=='stormy')&(k.b==0)]))
E=Q.dropna(subset=['dollars','prices','deposit']).copy(); E['A']=E.c.map(k.A)
for w in(0,25,50,75,100): E[f'f{w}']=(w/100*E.dollar_deposit+(1-w/100)*E.deposit)/E.prices-1
R['fund_later']={a:dict(n=len(g),countries=g.c.nunique(),**{str(w):[round(float((g[f'f{w}']<-.1).mean()),3),q05(g[f'f{w}'],.05),q05(g[f'f{w}'],.01),round(float(g[f'f{w}'].median()),3)] for w in(0,25,50,75,100)}) for a,g in E[E.t>=2010].groupby('A')}
sv=pd.DataFrame({x:T.saver(x,2010,2025) for x in S}).T; sv['A']=sv.index.map(k.A); v=sv.dropna(subset=['deposit','dollars'])
R['saver_later']={a:[len(g),int((g.deposit>g.dollars).sum()),round(float(g.deposit.median()),2),round(float(g.dollars.median()),2)] for a,g in v.groupby('A')}
# 2 ---- the first saver puts money in for a years and stops; the second begins then and goes on to the end of n years
def even(a,n):
    f=lambda r:grow([1+r]*n,[1]*a+[0]*(n-a))-grow([1+r]*n,[0]*a+[1]*(n-a)); lo,hi=1e-6,1.
    if f(lo)>0: return 0.
    for _ in range(80):
        m=(lo+hi)/2; lo,hi=(lo,m) if f(m)>0 else (m,hi)
    return round(hi*100,2)
R['break_even']={f'{a} of {n}':even(a,n) for a,n in((5,40),(10,40),(12,40),(15,40),(18,40),(20,40),(17,42),(10,30))}
R['early_real']={}
for a,n in((5,40),(10,40),(15,40),(20,40),(17,42)):
    for h,d in(('shares',rs),('deposit',rd)):
        w=[grow(r,[1]*a+[0]*(n-a))/grow(r,[0]*a+[1]*(n-a)) for x in S for s in range(1970,2026-n) if np.isfinite(r:=d[x].reindex(range(s,s+n)).values).all()]
        R['early_real'][f'{a} of {n}, {h}']=[len(w),round(float(np.mean(np.array(w)>1)),3),round(float(np.median(w)),2)] if w else [0]
# 3 ---- every January spend 1/d of what is left, but never less than the floor (a share of the first plan)
def real(x,s,n):
    if x=='US': return np.array([(.6*T.SHARES[i+1]/T.SHARES[i]*(1-T.LAG)*(1-T.FEE)+.4*T.BONDS[i+1]/T.BONDS[i]*(1-T.FEE))*T.USP[i]/T.USP[i+1] for i in range(s,s+n)])
    g=T.path(x,s,s+n); return ((.6*g.shares+.4*g.bonds)/g.prices).values
def floor(r,m,fl,d):
    v=m;c=[]
    for q in r:
        w=max(fl,v/d); w=min(w,v); c.append(w); v=(v-w)*q
    return np.array(c),v
M=[r for x in S for s in range(1970,1996) if np.isfinite(r:=real(x,s,30)).all()]; M5=[r for x in S if np.isfinite(r:=real(x,2000,25)).all()]
R['floor']={}
for m,fl,d in((30,1,1e9),(30,.7,30),(30,.6,30),(30,.8,30),(30,.7,25),(30,.7,20),(25,.7,25),(25,.6,25)):
    o={}
    for nm,L in(('all',M),('class2000',M5)):
        z=[floor(r,m,fl,d) for r in L]; C=[c for c,_ in z]; mn=np.array([c.min() for c in C]); av=np.array([c.mean() for c in C]); at=np.array([(c<=fl+1e-9).mean() for c in C])
        o[nm]=dict(n=len(L),floor_broken=round(float((mn<fl-1e-9).mean()),3),average=round(float(np.median(av)),2),average_low10=q05(av,.1),average_high10=q05(av,.9),years_on_floor=round(float(np.median(at)),2),years_on_floor_mean=round(float(at.mean()),2),below_plan_ever=round(float((mn<1-1e-9).mean()),2),left=round(float(np.median([v for _,v in z])),1),at={str(y):round(float(np.median([c[y] for c in C])),2) for y in(5,10,20)})
    R['floor'][f'start {m}, floor {fl}, share 1/{d:g}']=o
# 4 ---- a coffee a day for ten years: what the pile buys, counted in years of coffee
R['coffee']={}
for h,d in(('shares',rs),('deposit',rd),('notes',rn)):
    w=[(x,s,grow(r,[1]*10)) for x in S for s in range(1970,2016) if np.isfinite(r:=d[x].reindex(range(s,s+10)).values).all()]
    u=np.array([k[2] for k in w]); R['coffee'][h]=dict(n=len(u),countries=len({k[0] for k in w}),median=round(float(np.median(u)),1),low10=q05(u,.1),high10=q05(u,.9),under_ten=round(float((u<10).mean()),3))
no=[]
for x in S:
    g=G[x]
    for s in range(1970,2016):
        z=g.reindex(range(s,s+10)); dep,pr=z.deposit.values.astype(float),z.prices.values.astype(float)
        if not np.isfinite(dep/pr).all(): continue
        p=np.concatenate([[1],np.cumprod(pr)[:-1]]); no.append((grow(dep,p)/p.sum(),grow(dep/pr,[1]*10)/10))
no=np.array(no); R['coffee']['deposit_money']=dict(n=len(no),money_gain=round(float(np.median(no[:,0])-1),3),real_gain=round(float(np.median(no[:,1])-1),3),looked_up=round(float((no[:,0]>1).mean()),3),was_up=round(float((no[:,1]>1).mean()),3))
# 5 ---- ten years on: the dollar's buying power here against its buying power in America
w=[]
for x in S:
    for s in range(1970,2016):
        a=T.FXR[x].get(s+10,np.nan)/T.FXR[x].get(s,np.nan)/(T.P[x].get(s+10,np.nan)/T.P[x].get(s,np.nan))*T.USP[s+10]/T.USP[s]
        if np.isfinite(a) and a>0: w.append((x,s,a))
w=pd.DataFrame(w,columns='c s a'.split())
f=lambda d:dict(n=len(d),countries=d.c.nunique(),within_tenth=round(float(((d.a>.9)&(d.a<1.1)).mean()),3),within_fifth=round(float(((d.a>.8)&(d.a<1.2)).mean()),3),over_fifth_less=round(float((d.a<=.8).mean()),3),over_fifth_more=round(float((d.a>=1.2).mean()),3),median=round(float(d.a.median()),2),low10=q05(d.a,.1),high10=q05(d.a,.9))
R['strong_currency']=dict(all=f(w),since_1995=f(w[w.s>=1995]),by_start={str(s):round(float(g.a.median()),2) for s,g in w.groupby('s')},prices_up_10pc_a_year=f(w[[T.P[c].get(s+10,np.nan)/T.P[c].get(s,np.nan)>=1.1**10 for c,s in zip(w.c,w.s)]]))
# 6 ---- a storm in year t to t+1. Somebody changes local money into dollars at the average rate of year t+1 and compares it with the local deposit, 1, 3 and 5 years on
R['after_storm']={}
for n in(1,3,5):
    w=[]
    for x in S:
        g=G[x]
        for s in range(1995,2025):
            if g.dollars.get(s,np.nan)>=1.2:
                z=g.reindex(range(s+1,s+1+n))
                if len(z)==n and np.isfinite(z[['dollars','prices']].values.astype(float)).all(): w.append((x,s,float((z.dollars/z.prices).prod()),float((z.deposit/z.prices).prod(skipna=False))))
    w=pd.DataFrame(w,columns='c s note dep'.split()); d=w.dropna()
    q=pd.DataFrame([(x,float((h.dollars/h.prices).prod())) for x in S for s in range(1995,2026-n) if np.isfinite((h:=G[x].reindex(range(s,s+n)))[['dollars','prices']].values.astype(float)).all()],columns='c note'.split())
    R['after_storm'][n]=dict(n=len(w),countries=w.c.nunique(),note_median=round(float(w.note.median()),2),note_lost=round(float((w.note<1).mean()),3),note_lost_fifth=round(float((w.note<.8).mean()),3),any_year_note_median=round(float(q.note.median()),2),any_year_note_lost=round(float((q.note<1).mean()),3),n_dep=len(d),deposit_ahead=round(float((d.dep>d.note).mean()),3),dep_median=round(float(d.dep.median()),2),note_median_same=round(float(d.note.median()),2))
m25=[T.multiple(x,2000,25,lag=.025) for x in S]; m25=np.array([v for v in m25 if v==v]); m95=[T.multiple(x,1995,30,lag=.025) for x in S]; m95=np.array([v for v in m95 if v==v])
R['class_2000_lag_0.025']=dict({str(k):round(float((m25<=k).mean()),3) for k in(25,30,33)},US=round(T.multiple('US',2000,25,lag=.025),1),began_1995_ok25=round(float((m95<=25).mean()),3))
json.dump(R,open(T.O+'summary_more.json','w'),indent=1,default=float)
if __name__=='__main__': print(json.dumps(R,default=float))
