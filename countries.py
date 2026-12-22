"""One-page country files: figures and small charts."""
import json,sys,numpy as np,pandas as pd,tests as T,tests_new as N
import matplotlib; matplotlib.use('Agg'); import figures as F; plt=F.plt
CC='aus bgd bra can col egy geo gha idn ind jpn kaz ken mar mex mys nga pak phl pol tur ukr uzb vnm zaf gbr tha lka sen per'.split()
O={}
for c in CC:
    g=T.path(c,1995,2025); u=g.dollars.dropna(); dp=g.dropna(subset=['deposit','prices']); f=g.dropna(subset=['dollars','prices']); o={'name':T.NAME[c],'rate':{y:round(T.FXR[c].get(y,np.nan),4) for y in(1995,2000,2010,2025)},'first':int(u.index[0])}
    o['storms']=[int(t)+1 for t in u.index[u>=1.2]]; o['years']=len(u); o['worst']=[int(u.idxmax())+1,round((u.max()-1)*100)]; o['dep_beat']=[int((dp.deposit>dp.prices).sum()),len(dp),int(dp.index[-1])+1 if len(dp) else None]
    o['prices_x']=round(f.prices.prod(),2); o['dollar_x']=round(f.dollars.prod(),2); o['span']=[int(f.index[0]),int(f.index[-1])+1]; o['avg_infl']=round((f.prices.prod()**(1/len(f))-1)*100,1); o['infl_last5']=round((g.prices.dropna().iloc[-5:].prod()**(1/5)-1)*100,1); o['dep_last']=round((dp.deposit.iloc[-1]-1)*100,1) if len(dp) else None
    for s in(1995,2000,2004,2005): o[f's{s}']={k:(None if np.isnan(v) else round(v*100)) for k,v in T.saver(c,s,s+20).items() if k!='cash'}
    o['need']={f'{s}/{n}':(None if np.isnan(m:=T.multiple(c,s,n)) else round(m,1)) for s,n in((1995,30),(2000,25),(2005,20))}
    o['crash']={a:(lambda q:None if np.isnan(q) else round((q-1)*100))(T.path(c,a,z).shares.prod(skipna=False)) for a,z in((2000,2003),(2007,2009),(2021,2022))}
    L=[N.loan(c,s,5,4) for s in range(1995,2021)]; L=[(s,l) for s,l in zip(range(1995,2021),L) if l and l[2]>l[3]]; o['loan']=[len(L),sum(l[1]<l[0] for _,l in L),(max(((round(l[1]/l[0]-1,2),s) for s,l in L),default=None))]
    k=T.FXR[c][2012]/T.FXR[c][2000]/(T.P[c][2012]/T.P[c][2000]); o['usd2000_2012']=None if np.isnan(k) else round(k*100)
    O[c]=o
    h=T.path(c,1995,2025); s0=h.dropna(subset=['dollars','prices']).index[0]; h=h.loc[s0:]; 
    fig,a=plt.subplots(figsize=(F.W,1.75),constrained_layout=True); ends=[]
    for k,col,ls,nm in(('deposit',F.INK,'-','deposit'),('dollars',F.MID,(0,(4,1.5)),'dollar notes')):
        r=(h[k]/h.prices); r=r[:r.isna().values.argmax()] if r.isna().any() else r
        if len(r)<8: continue
        v=np.concatenate([[1],r.cumprod()])*100; x=np.arange(s0,s0+len(v)); a.plot(x,v,color=col,ls=ls,lw=1.6); ends.append([x[-1],v[-1],nm])
    a.plot([1995,2025],[100,100],color=F.INK,lw=.6,ls=(0,(1,2))); a.set_ylim(0,max(a.get_ylim()[1],125)); rng=a.get_ylim()[1]
    if len(ends)==2 and abs(ends[0][1]-ends[1][1])<rng*.13:
        m=(ends[0][1]+ends[1][1])/2; hi=0 if ends[0][1]>=ends[1][1] else 1; ends[hi].append(m+rng*.075); ends[1-hi].append(m-rng*.075)
    for e in ends: a.text(max(z[0] for z in ends)+.4 if len(e)>3 else e[0]+.4,e[-1] if len(e)>3 else e[1],f'{e[2]} {e[1]:.0f}',fontsize=8.5,va='center')
    a.set_xlim(1995,2032.5); a.set_xticks([1995,2005,2015,2025]); a.tick_params(length=2); a.spines['bottom'].set_bounds(1995,2025); F.save(fig,f'c_{c}')
json.dump(O,open(T.O+'country_files.json','w'),indent=0,default=float)
if __name__=='__main__':
    for c,o in O.items(): print(c,json.dumps(o,default=float))
