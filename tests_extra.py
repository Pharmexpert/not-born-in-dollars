"""Extra tests used in chapters 3, 4, 5 and 9. Run after tests.py."""
import json, numpy as np, pandas as pd, tests as T
R={}
Q=pd.read_csv(T.O+'panel_1995_2025.csv'); E=Q.dropna(subset=['dollars','prices','deposit']).copy()
bad=Q.dropna(subset=['dollars']).groupby('c').dollars.apply(lambda s:(s>=1.2).sum())
clim=pd.cut(bad,[-1,0,3,99],labels=['calm','mixed','stormy']); R['climates']=clim.value_counts().to_dict()
E['clim']=E.c.map(clim).astype(str)
for w in(0,25,50,75,100): E[f'f{w}']=(w/100*E.dollar_deposit+(1-w/100)*E.deposit)/E.prices-1
for k,g in E.groupby('clim'): R[f'fund_{k}']={f'{w}':dict(worst20=round(g[f'f{w}'].quantile(.05),3),worst100=round(g[f'f{w}'].quantile(.01),3),median=round(g[f'f{w}'].median(),3),lost10=round((g[f'f{w}']<-.1).mean(),3)) for w in(0,25,50,75,100)}|{'n':len(g)}
# does old weather forecast new weather?
F=Q.dropna(subset=['dollars']); a=F[F.t<2010].groupby('c').dollars.apply(lambda s:(s>=1.2).sum()); b=F[F.t>=2010].groupby('c').dollars.apply(lambda s:(s>=1.2).any())
d=pd.DataFrame({'a':a,'b':b}).dropna(); R['forecast']={str(k):[len(g),round(float(g.b.mean()),3)] for k,g in d.groupby(pd.cut(d.a,[-1,0,2,99],labels=['none 1995-2010','one or two','three or more']))}
# mixes of homes, twenty-year savers, many starts (each year's money split, no rebalancing)
def mix(x,s,parts):
    o=T.saver(x,s,s+20); return sum(w*o[h] for h,w in parts.items())
MIX={'shares':{'shares':1},'gold':{'gold':1},'deposit':{'deposit':1},'half shares half gold':{'shares':.5,'gold':.5},'half shares half deposit':{'shares':.5,'deposit':.5},'thirds':{'shares':1/3,'gold':1/3,'deposit':1/3}}
rows=[]
for s in range(1975,2006):
    for x in T.SAMPLE:
        o=T.saver(x,s,s+20)
        if np.isfinite([o['shares'],o['gold']]).all(): rows.append(dict(s=s,c=x,**{k:sum(w*o[h] for h,w in p.items()) for k,p in MIX.items()}))
M=pd.DataFrame(rows); M.to_csv(T.O+'mixes.csv',index=False)
R['mix_all']={k:dict(n=int(M[k].notna().sum()),median=round(M[k].median(),2),worst_1_in_10=round(M[k].quantile(.1),2),worst_1_in_20=round(M[k].quantile(.05),2),lost=round((M[k].dropna()<1).mean(),3)) for k in MIX}
B=M.dropna(); R['mix_same_cases']={k:dict(n=len(B),median=round(B[k].median(),2),worst_1_in_10=round(B[k].quantile(.1),2),lost=round((B[k]<1).mean(),3)) for k in MIX}
R['mix_by_start_median']={k:M.groupby('s')[k].median().round(2).to_dict() for k in('shares','gold','half shares half gold')}
# spending that bends: 10% less in the year after savings lost buying power
def lasts(x,s,n,m,bend):
    g=T.path(x,s,s+n); r=((.6*g.shares+.4*g.bonds)/g.prices).values
    if not np.isfinite(r).all(): return np.nan
    pot=m; cut=0; spent=0
    for v in r:
        w=1-bend*cut; pot-=w; spent+=w
        if pot<-1e-9: return 0
        cut=1 if v<1 else 0; pot*=v
    return 1
for s,n in((1995,30),(2000,25)):
    for m in(25,30): R[f'bend_{s}_{m}']={f'{int(b*100)}%':round(pd.Series({x:lasts(x,s,n,m,b) for x in T.SAMPLE}).dropna().mean(),3) for b in(0,.1,.2)}
# selling in the crash: a 2000-2020 and a 2005-2025 saver who moves everything to a dollar deposit in 2009 (and new money too) for k years
def panic(x,s,e,out,k):
    g=T.path(x,s,e); 
    if g[['shares','dollar_deposit','prices']].isna().any().any(): return np.nan
    r=np.where((g.index>=out)&(g.index<out+k),g.dollar_deposit,g.shares); p=np.cumprod(g.prices.values[::-1]); return (np.cumprod(r[::-1])/p).mean()
for s in(2000,2005):
    a=pd.Series({x:panic(x,s,s+20,2009,0) for x in T.SAMPLE}).dropna()
    R[f'panic_{s}']={'stayed':round(a.median(),2)}|{f'out {k} years':[round(pd.Series({x:panic(x,s,s+20,2009,k) for x in a.index}).median(),2),round((pd.Series({x:panic(x,s,s+20,2009,k) for x in a.index})<a).mean(),3)] for k in(1,2,3)}
json.dump(R,open(T.O+'summary_extra.json','w'),indent=1,default=float,ensure_ascii=False)
for k,v in R.items(): print(k,json.dumps(v,default=float,ensure_ascii=False))
