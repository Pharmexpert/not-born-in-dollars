"""Extra results: how much the conclusions move when the assumptions or the starting years change. Run after tests.py and tests_new.py."""
import json,numpy as np,pandas as pd,tests as T
S=T.SAMPLE; R={}
def real(x,s,n,mix=(.6,.4)):
    if x=='US': return np.array([(mix[0]*T.SHARES[i+1]/T.SHARES[i]*(1-T.LAG)*(1-T.FEE)+mix[1]*T.BONDS[i+1]/T.BONDS[i]*(1-T.FEE))*T.USP[i]/T.USP[i+1] for i in range(s,s+n)])
    g=T.path(x,s,s+n); return ((mix[0]*g.shares+mix[1]*g.bonds)/g.prices).values
def left(r,m):
    v=m
    for q in r:
        v=(v-1)*q
        if v<=0: return 0
    return v
R['us_30y']={s:round(T.multiple('US',s,30),1) for s in range(1970,1996)}; u=np.array(list(R['us_30y'].values())); R['us_ok']={m:int((u<=m).sum()) for m in(25,30,33)}; R['us_max']=float(u.max())
for m in(25,30,33): 
    v=[left(real(x,2000,25),m) for x in S if np.isfinite(real(x,2000,25)).all()]; R[f'left_2000_{m}']=dict(US=round(left(real('US',2000,25),m),1),n=len(v),alive=round(np.mean([q>0 for q in v]),3),five_or_more=round(np.mean([q>=5 for q in v]),3))
# climate split of deposits v notes, saver
clim={}
for x in S:
    d=T.path(x,1995,2025).dollars.dropna(); k=int((d>=1.2).sum()); clim[x]='calm' if k==0 else 'mixed' if k<4 else 'stormy'
R['climate_saver']={}
for s in(1995,2000,2004,2005):
    a=pd.DataFrame({x:T.saver(x,s,s+20) for x in S}).T.dropna(subset=['deposit','dollars']); a['c']=[clim[i] for i in a.index]
    R['climate_saver'][s]={c:dict(n=len(g),dep_beat=int((g.deposit>g.dollars).sum()),dep=round(g.deposit.median(),2),notes=round(g.dollars.median(),2)) for c,g in a.groupby('c')}
# shares and gold in different proportions; and without the two-point discount
def mixrun(w,lag):
    o=[]
    for x in S:
        g=T.path(x,1975,2025,lag); a=(w*g.gold+(1-w)*g.shares)/g.prices; a=a.values; b=(g.gold/g.prices).values; 
        for s in range(31):
            q=a[s:s+20]
            if np.isfinite(q).all() and np.isfinite(b[s:s+20]).all():
                v=0
                for z in q: v=(v+1)*z
                o.append(v/20)
    o=np.array(o); return dict(n=len(o),median=round(np.median(o),2),worst10=round(np.quantile(o,.1),2),lost=round((o<1).mean(),3))
R['gold_part']={f'{int(w*100)}% gold, lag {lag}':mixrun(w,lag) for w in(0,.1,.2,.3,.5,1) for lag in(T.LAG,0)}
A=pd.DataFrame({x:T.saver(x,1995,2015,0) for x in S}).T.dropna(subset=['gold','shares']); R['1995_no_discount']=[len(A),round((A.gold>A.shares).mean(),2),round(A.gold.median(),2),round(A.shares.median(),2)]
L=pd.read_csv(T.O+'loans_5y.csv'); L=L[L.gap>0]; L['c2']=L.c.map(clim); R['loan_climate']={c:dict(n=len(g),won=round((g['diff']<0).mean(),2),worst20=round(g['diff'].quantile(.95),2)) for c,g in L.groupby('c2')}; R['loan_period']={str(k):[len(g),round((g['diff']<0).mean(),2)] for k,g in L.groupby(pd.cut(L.s,[1994,1999,2004,2009,2014,2020]),observed=True)}
p=T.path('uzb',2013,2025); R['uzb_once']={s:p.loc[s:,['deposit','dollars','dollar_deposit','prices']].prod().round(2).to_dict() for s in range(2013,2020)}
P=pd.read_csv(T.O+'panel_1995_2025.csv').dropna(subset=['dollars']); q=(P.dollars>=1.2).groupby(P.t).agg(['sum','size']); R['storms_by_year']={int(i)+1:int(v) for i,v in q['sum'].items()}
PP=P.dropna(subset=['deposit','prices']).copy(); fed=T.FED.reindex(PP.t).values; PP['prem']=PP.deposit/(1+fed/100)-1; PP['win']=PP.deposit>PP.dollar_deposit; hi=PP[PP.prem>.25]; R['over25']=[len(hi),hi.c.nunique(),{T.NAME[c]:[int(g.win.sum()),len(g)] for c,g in hi.groupby('c')}]
json.dump(R,open(T.O+'summary_review.json','w'),indent=1,default=float); print(json.dumps(R,default=float))
