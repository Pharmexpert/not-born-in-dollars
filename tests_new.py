"""Further tests: borrowing in dollars, how long is long, money with a date, all at once or little by little."""
import json,numpy as np,pandas as pd,tests as T
L=T.wdi('fr_inr_lend'); R={}; FX,P=T.FXR,T.P
S=[x for x in T.SAMPLE if x in L]
US=L['usa']   # US prime rate
# --- 1. a loan repaid in equal yearly parts of principal plus interest, local or dollar; cost in local buying power per 1 borrowed
def loan(x,s,n,extra):
    if x not in L: return None
    fx=np.array([FX[x].get(t,np.nan) for t in range(s,s+n+1)]); p=np.array([P[x].get(t,np.nan) for t in range(s,s+n+1)])
    i=L[x].interpolate(limit=2,limit_area='inside').get(s,np.nan)/100; j=(US.get(s,np.nan)+extra)/100
    if not np.isfinite([*fx,*p,i,j]).all(): return None
    al=i/(1-(1+i)**-n) if i>0 else 1/n; ad=j/(1-(1+j)**-n); k=np.arange(1,n+1)
    loc=(al*p[0]/p[k]).sum(); dol=(ad*fx[k]/fx[0]*p[0]/p[k]).sum(); return loc,dol,i,j,(ad*fx[k]/fx[0]/al).max()
for n in(3,5):
  for ex in(2,4):
    r=[(x,s,*v) for x in S for s in range(1995,2025-n+1) if (v:=loan(x,s,n,ex))]; d=pd.DataFrame(r,columns='c s loc dol i j peak'.split()); d['diff']=d.dol/d['loc']-1; d['gap']=d.i-d.j
    a=d[d.gap>0]
    R[f'loan_{n}y_plus{ex}']=dict(n=len(d),countries=d.c.nunique(),n_cheaper=len(a),dollar_won=round((a['diff']<0).mean(),3),median=round(a['diff'].median(),3),worst20=round(a['diff'].quantile(.95),3),worst100=round(a['diff'].quantile(.99),3),peak_over_150=round((a.peak>=1.5).mean(),3),peak_over_200=round((a.peak>=2).mean(),3),
      by_gap={str(k):dict(n=len(g),won=round((g['diff']<0).mean(),3),median=round(g['diff'].median(),3),worst20=round(g['diff'].quantile(.95),3)) for k,g in a.groupby(pd.cut(a.gap,[0,.03,.06,.1,.2,9]),observed=True)},
      by_start={str(k):[len(g),round((g['diff']<0).mean(),2)] for k,g in a.groupby(pd.cut(a.s,[1994,1999,2004,2009,2014,2022]),observed=True)})
    if n==5 and ex==4: d.to_csv(T.O+'loans_5y.csv',index=False)
# --- 2. how long is long? one sum, world shares, local buying power
G={x:T.path(x,1970,2025) for x in T.SAMPLE}
rs={x:(g.shares/g.prices) for x,g in G.items()}; rg={x:(g.gold/g.prices) for x,g in G.items()}; rd={x:(g.deposit/g.prices) for x,g in G.items()}; ru={x:(g.dollar_deposit/g.prices) for x,g in G.items()}
def roll(r,n): return pd.concat([v.rolling(n).apply(np.prod,raw=True).dropna() for v in r.values()])
R['horizon']={}
for n in(1,2,3,5,7,10,15,20,25):
    q=roll(rs,n); d=roll(rd,n); R['horizon'][n]=dict(n=len(q),lost=round((q<1).mean(),3),lost_fifth=round((q<.8).mean(),3),lost_half=round((q<.5).mean(),3),worst20=round(q.quantile(.05),2),median=round(q.median(),2),dep_n=len(d),dep_lost=round((d<1).mean(),3),dep_lost_fifth=round((d<.8).mean(),3),dep_median=round(d.median(),2),dep_worst20=round(d.quantile(.05),2))
# --- 3. eighteen years of saving for a date
N=18; res={k:[] for k in('shares','deposit','slide5','slide3','dollar_deposit')}; key=[]
for x,g in G.items():
    for s in range(1975,2025-N+1):
        t=range(s,s+N); a=rs[x].reindex(t).values; b=rd[x].reindex(t).values; u=ru[x].reindex(t).values
        if not np.isfinite([*a,*b,*u]).all(): continue
        key.append((x,s))
        def run(w): 
            v=0
            for k in range(N): v=(v+1)*(w[k]*a[k]+(1-w[k])*b[k])
            return v/N
        res['shares'].append(run([1]*N)); res['deposit'].append(run([0]*N)); 
        res['slide5'].append(run([1]*(N-5)+[.8,.6,.4,.2,0])); res['slide3'].append(run([1]*(N-3)+[.67,.33,0]))
        v=0
        for k in range(N): v=(v+1)*u[k]
        res['dollar_deposit'].append(v/N)
q=pd.DataFrame(res); q['s']=[k[1] for k in key]; R['date18']={'n':len(q),'countries':len({k[0] for k in key}),**{k:dict(median=round(q[k].median(),2),worst10=round(q[k].quantile(.1),2),worst20=round(q[k].quantile(.05),2),lost=round((q[k]<1).mean(),3)) for k in res}}
R['date18_end_2002_2009']={k:round(q[q.s.isin([1985,1991])][k].median(),2) for k in res}
R['date18_by_end']={int(s)+N:{k:round(g[k].median(),2) for k in res} for s,g in q.groupby('s')}
# --- 4. all at once, or in three yearly parts (waiting money in local deposit / dollar deposit), after 10 years
r=[]
for x in T.SAMPLE:
    for s in range(1975,2016):
        a=rs[x].reindex(range(s,s+10)).values; u=ru[x].reindex(range(s,s+10)).values; b=rd[x].reindex(range(s,s+10)).values
        if not np.isfinite([*a,*u]).all(): continue
        once=a.prod()
        def parts(m,w): return sum(np.prod(w[:k])*np.prod(a[k:]) for k in range(m))/m
        r.append((x,s,once,parts(3,u),parts(5,u),a[0],np.mean([a[:3].prod(),u[0]*a[1:3].prod(),u[:2].prod()*a[2]]),a[:3].prod()))
d=pd.DataFrame(r,columns='c s once p3 p5 y1 v3 o3'.split())
R['lump']=dict(n=len(d),countries=d.c.nunique(),once_beat3=round((d.once>d.p3).mean(),3),once_beat5=round((d.once>d.p5).mean(),3),**{k:dict(median=round(d[k].median(),2),worst10=round(d[k].quantile(.1),2),worst20=round(d[k].quantile(.05),2),lost=round((d[k]<1).mean(),3)) for k in('once','p3','p5')},after3_once_lost_fifth=round((d.o3<.8).mean(),3),after3_parts_lost_fifth=round((d.v3<.8).mean(),3))
R['lump_by_start_beat3']={int(s):round((g.once>g.p3).mean(),2) for s,g in d.groupby('s')}
# waiting: if the pot is worth less than was put in, wait up to three more years (no new savings)
w=[]; hab={x:(rd[x].reindex(range(1995,2025)).dropna()>=1).mean() for x in rd}
for (x,s),v0,v5,dp in zip(key,res['shares'],res['slide5'],res['deposit']):
    z=rs[x].reindex(range(s+N,s+N+3)).values
    if not np.isfinite(z).all(): continue
    v=v0; k=0
    while v<1 and k<3: v*=z[k]; k+=1
    w.append((x,s,v0,v,k,v5,dp,hab[x]))
w=pd.DataFrame(w,columns='c s v0 v k v5 dep hab'.split()); R['date18_wait']=dict(n=len(w),lost_before=round((w.v0<1).mean(),3),lost_after=round((w.v<1).mean(),3),slide_same=round((w.v5<1).mean(),3))
q['hab']=[hab[k[0]] for k in key]; R['date18_by_habit']={str(k):dict(n=len(g),**{m:[round(g[m].median(),2),round((g[m]<1).mean(),2),round(g[m].quantile(.1),2)] for m in('shares','slide5','deposit')}) for k,g in q.groupby(pd.cut(q.hab,[-1,.5,.7,1.01]))}
R['lump_start_years']=[int(d.s.nunique()),int((d.groupby('s').apply(lambda g:(g.once>g.p3).mean())>.5).sum())]
g=pd.read_csv(T.O+'loans_5y.csv'); g=g[g.gap>0]; g['name']=g.c.map(T.NAME); R['loan_worst']=g.sort_values('diff',ascending=False).drop_duplicates('c').head(12)[['name','s','diff']].round(2).values.tolist()
json.dump(R,open(T.O+'summary_new.json','w'),indent=1,default=float); 
if __name__=='__main__': print(json.dumps(R,default=float))
