"""Not Born in Dollars, second edition: the tests behind the book.
Run:  python3 tests.py      (needs pandas and numpy; reads ./data, writes ./results)
All prices, exchange rates and asset values are averages for the calendar year.
Method and limits: METHOD.md. Sources and licences: DATA_SOURCES.md"""
import os, json, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/data/'; O=H+'/results/'; os.makedirs(O,exist_ok=True)
def wdi(n):
    d=pd.read_csv(D+f'wdi_{n}.csv'); return d.pivot(index='time',columns='geo',values=n).astype(float)
CPI,INF,FXR,DEP,POP=[wdi(n) for n in('fp_cpi_totl','fp_cpi_totl_zg','pa_nus_fcrf','fr_inr_dpst','sp_pop_totl')]
C=pd.read_csv(D+'countries.csv',keep_default_na=False).set_index('country'); NAME=C['name'].to_dict()
NAME.update({'tur':'Türkiye','civ':"Côte d'Ivoire",'kgz':'Kyrgyzstan','hkg':'Hong Kong','cog':'Congo (Brazzaville)','cod':'Congo (Kinshasa)','lao':'Laos','cze':'Czechia','swz':'Eswatini'})
# ---- who is in the sample -------------------------------------------------
EURO='aut bel cyp deu esp est fin fra grc hrv irl ita ltu lux lva mlt nld prt svk svn'.split()      # changed currency to the euro
DOLLAR='usa ecu slv pan pri tls zwe lbr'.split()                                                     # use the dollar, or two currencies
BROKEN='irn irq mmr syr sdn ssd ven lby lbn yem prk cub som afg eri tkm'.split()                     # official rate or prices not usable for long periods
SAMPLE=[x for x in FXR.columns if POP.loc[2024].get(x,0)>=1e6 and x not in EURO+DOLLAR+BROKEN]
# The public copy keeps five decimals. After a hyperinflation the older price levels and exchange rates are printed as 0.00003 or 0.
# Prices: where the index is below 0.1 it is rebuilt backwards from the published yearly rate of inflation, which is not rounded that way.
# Exchange rates: there is no second series to rebuild them from, so a rate below 0.001 counts as not recorded.
FXR=FXR.where(FXR>=.001)
def price(x):
    s=CPI[x].copy() if x in CPI else pd.Series(dtype=float,index=FXR.index)
    if s.notna().sum()<5 and x in INF: return (1+INF[x]/100).cumprod()
    for t in sorted(s.index[s<.1],reverse=True): s[t]=s.get(t+1,np.nan)/(1+INF[x].get(t+1,np.nan)/100) if x in INF else np.nan
    return s
P={x:price(x) for x in SAMPLE}
# ---- dollar assets ----------------------------------------------------------
sp=pd.read_csv(D+'sp500_shiller_monthly.csv',parse_dates=['Date']).set_index('Date')
tr=((sp['SP500']+sp['Dividend'].ffill()/12)/sp['SP500'].shift()).fillna(1).cumprod(); SHARES=tr.groupby(tr.index.year).mean()
USP=sp['Consumer Price Index'].groupby(sp.index.year).mean()
y=sp['Long Interest Rate']/100; b=[1.0]
for a,z in zip(y.values[:-1],y.values[1:]):
    k=np.arange(1,21); b.append((a/2/(1+z/2)**(k-1/6)).sum()+1/(1+z/2)**(20-1/6))
b=pd.Series(np.cumprod(b),index=y.index); BONDS=b.groupby(b.index.year).mean()
GOLD=pd.read_csv(D+'gold_annual_usd.csv',header=0,names=['t','g']).set_index('t').g
f=pd.read_csv(D+'fed_funds_monthly.csv',parse_dates=['date']); FED=f.groupby(f.date.dt.year).fed_funds_rate.mean()
FEE=.005; LAG=.02      # yearly cost of owning a fund; yearly amount by which world shares are assumed to trail US shares
HOMES=['cash','deposit','dollars','dollar_deposit','gold','shares']
def path(x,s,e,lag=LAG):
    """yearly growth factors in local currency, year t to t+1, t=s..e-1"""
    t=np.arange(s,e); g=lambda S:np.array([S.get(i+1,np.nan)/S.get(i,np.nan) for i in t])
    usd=g(FXR[x]); dep=DEP[x].interpolate(limit=2,limit_area='inside') if x in DEP else pd.Series(dtype=float)
    return pd.DataFrame({'cash':1.0,'deposit':1+dep.reindex(t).values/100,'dollars':usd,'dollar_deposit':usd*(1+FED.reindex(t).values/100),
      'gold':usd*g(GOLD),'shares':usd*g(SHARES)*(1-lag)*(1-FEE),'bonds':usd*g(BONDS)*(1-FEE),'prices':g(P[x])},index=t)
def saver(x,s,e,lag=LAG):
    """puts aside the same buying power at the start of each year; returns buying power left per unit put in"""
    g=path(x,s,e,lag); p=np.cumprod(g.prices.values[::-1]); out={}
    for h in HOMES: out[h]=np.nan if g[[h,'prices']].isna().any().any() else (np.cumprod(g[h].values[::-1])/p).mean()
    return out
def multiple(x,s,n,mix=(.6,.4,0),lag=LAG):
    """savings, as a multiple of first-year spending, needed to pay the same buying power for n years"""
    if x=='US':
        t=np.arange(s,s+n); r=np.array([(mix[0]*SHARES[i+1]/SHARES[i]*(1-lag)*(1-FEE)+(mix[1]+mix[2])*BONDS[i+1]/BONDS[i]*(1-FEE))*USP[i]/USP[i+1] for i in t])
    else:
        g=path(x,s,s+n,lag); r=mix[0]*g.shares+mix[1]*g.bonds+(mix[2]*g.deposit if mix[2] else 0); r=(r/g.prices).values
    return np.nan if not np.isfinite(r).all() else np.concatenate([[1],np.cumprod(1/r)[:-1]]).sum()
R={}
def main():
    R['sample']=len(SAMPLE)
    # Test 1: twenty years of saving, five homes
    for s in(1995,2000,2004,2005):
        T=pd.DataFrame({x:saver(x,s,s+20) for x in SAMPLE}).T; T.insert(0,'country',[NAME[i] for i in T.index]); T.to_csv(O+f'saver_{s}_{s+20}.csv')
        A=T.dropna(subset=['dollars','gold','shares']); B=A.dropna()
        R[f'saver_{s}']=dict(n=len(A),n_dep=len(B),median_all=A[['cash','dollars','dollar_deposit','gold','shares']].median().round(2).to_dict(),median_dep=B[HOMES].median().round(2).to_dict(),
          keeps_up_all=(A[['cash','dollars','dollar_deposit','gold','shares']]>=1).mean().round(3).to_dict(),keeps_up_dep=(B[HOMES]>=1).mean().round(3).to_dict(),
          deposit_beats_notes=round((B.deposit>B.dollars).mean(),3),deposit_beats_dollar_deposit=round((B.deposit>B.dollar_deposit).mean(),3),gold_beats_shares=round((A.gold>A.shares).mean(),3))
    for s in range(1975,2006,5):
        for lag in(0,LAG):
            A=pd.DataFrame({x:saver(x,s,s+20,lag) for x in SAMPLE}).T.dropna(subset=['gold','shares']); R[f'gold_shares_{s}_lag{lag}']=dict(n=len(A),gold=round(A.gold.median(),2),shares=round(A.shares.median(),2),gold_lost=round((A.gold<1).mean(),2),shares_lost=round((A.shares<1).mean(),2))
    # Test 2: single years 1995-2025
    Q=[]
    for x in SAMPLE:
        g=path(x,1995,2025); g['c']=x; Q.append(g.reset_index(names='t'))
    Q=pd.concat(Q); F=Q.dropna(subset=['dollars']); FP=Q.dropna(subset=['dollars','prices']); E=FP.dropna(subset=['deposit']).copy(); Q.to_csv(O+'panel_1995_2025.csv',index=False)
    m=F.groupby('c').dollars.max(); R['weather']=dict(country_years=len(F),countries=F.c.nunique(),**{f'dollar_up_{int(k*100-100)}pc':[round((F.dollars>=k).mean(),3),round((m>=k).mean(),3)] for k in(1.1,1.2,1.3,1.5,2)},dollar_fell=round((F.dollars<1).mean(),3),dollar_did_not_rise=round((F.dollars<=1).mean(),3),notes_lost_to_prices=round((FP.dollars<FP.prices).mean(),3))
    R['deposits']=dict(country_years=len(E),countries=E.c.nunique(),below_prices=round((E.deposit<E.prices).mean(),3),beat_dollar_deposit=round((E.deposit>E.dollar_deposit).mean(),3),beat_notes=round((E.deposit>E.dollars).mean(),3))
    E['premium']=E.deposit/(1+FED.reindex(E.t).values/100)-1; E['edge']=E.deposit/E.dollar_deposit-1; E['win']=E.edge>0
    b=E.groupby(pd.cut(E.premium,[-1,0,.03,.06,.1,.15,.25,99])).agg(n=('win','size'),win=('win','mean'),median=('edge','median'),worst_1_in_20=('edge',lambda s:s.quantile(.05)),worst=('edge','min')).round(3); b.index=b.index.astype(str); b.to_csv(O+'premium.csv'); R['premium']=b.T.to_dict()
    # Test 3: emergency fund, what one year did to it
    for w in(0,.25,.5,.75,1): E[f'fund_{int(w*100)}']=(w*E.dollar_deposit+(1-w)*E.deposit)/E.prices-1; 
    fc=[c for c in E if c.startswith('fund_')]; R['fund']={c:dict(worst_1_in_100=round(E[c].quantile(.01),3),worst_1_in_20=round(E[c].quantile(.05),3),median=round(E[c].median(),3),lost_10pc=round((E[c]<-.1).mean(),3),lost_20pc=round((E[c]<-.2).mean(),3)) for c in fc}
    big=E[E.dollars>=1.2]; R['fund_bad_years']=dict(n=len(big),**{c:round(big[c].median(),3) for c in fc}); cal=E[E.dollars<1.2]; R['fund_other_years']=dict(n=len(cal),**{c:round(cal[c].median(),3) for c in fc})
    # Test 4: the 25 times rule
    for s,n in((1995,30),(2000,25),(2005,20)):
        for lag in(0,.014,LAG):
            M=pd.Series({x:multiple(x,s,n,lag=lag) for x in SAMPLE}).dropna(); R[f'rule_{s}_{n}y_lag{lag}']=dict(n=len(M),ok25=round((M<=25).mean(),3),ok30=round((M<=30).mean(),3),ok33=round((M<=33).mean(),3),ok40=round((M<=40).mean(),3),median=round(M.median(),1),US=round(multiple('US',s,n,lag=lag),1))
            if lag==LAG: pd.DataFrame({'country':[NAME[i] for i in M.index],'multiple':M.round(1)}).sort_values('multiple').to_csv(O+f'multiple_{s}_{n}y.csv')
    M=pd.Series({(x,s):multiple(x,s,30) for x in SAMPLE for s in range(1970,1996)}).dropna(); M=M[np.isfinite(M)]; R['rule_all_30y']=dict(n=len(M),countries=M.index.get_level_values(0).nunique(),ok25=round((M<=25).mean(),3),ok30=round((M<=30).mean(),3),ok33=round((M<=33).mean(),3),ok40=round((M<=40).mean(),3))
    R['rule_all_30y_US']={s:round(multiple('US',s,30),1) for s in range(1970,1996)}
    # what local prices did to a dollar
    for a,z in((2000,2012),(2000,2025)):
        k=pd.Series({x:FXR[x].get(z,np.nan)/FXR[x].get(a,np.nan)/(P[x].get(z,np.nan)/P[x].get(a,np.nan)) for x in SAMPLE}).replace(np.inf,np.nan).dropna(); R[f'dollar_buys_{a}_{z}']=dict(n=len(k),US=round(USP[a]/USP[z],2),median=round(k.median(),2),worse_than_US=round((k<USP[a]/USP[z]).mean(),3),lowest={NAME[i]:round(v,2) for i,v in k.sort_values().head(12).items()})
    # Test 5: a local slice
    MIX={'60 shares, 40 US bonds':(.6,.4,0),'60, 20, 20 local deposit':(.6,.2,.2),'40, 20, 40 local deposit':(.4,.2,.4),'all local deposit':(0,0,1)}
    for s,n in((1995,30),(2000,25),(2005,20)):
        T=pd.DataFrame({k:pd.Series({x:multiple(x,s,n,v) for x in SAMPLE}) for k,v in MIX.items()}).dropna(); R[f'slice_{s}']=dict(n=len(T),**{k:dict(ok25=round((T[k]<=25).mean(),2),ok30=round((T[k]<=30).mean(),2),needed_by_9_in_10=round(T[k].quantile(.9),1)) for k in T})
    # Test 6: crashes seen from here
    for a,z in((2000,2003),(2007,2009),(2021,2022)):
        q=pd.Series({x:path(x,a,z).shares.prod(skipna=False) for x in SAMPLE}).dropna(); us=SHARES[z]/SHARES[a]*((1-LAG)*(1-FEE))**(z-a); R[f'crash_{a}_{z}']=dict(n=len(q),in_dollars=round(us-1,3),median_local=round(q.median()-1,3),smaller_loss=round((q>us).mean(),3),no_loss=round((q>=1).mean(),3))
    # Test 7: years to thirty times spending, steady saver
    def years(x,s,rate):
        pot=0; g=path(x,s,2025); r=(g.shares/g.prices).values
        if not np.isfinite(r).all(): return np.nan
        for i,v in enumerate(r):
            pot=(pot+rate)*v
            if pot>=30*(1-rate): return i+1
        return 99
    for s in(1990,1995):
        for rate in(.2,.3,.4,.5):
            q=pd.Series({x:years(x,s,rate) for x in SAMPLE}).dropna(); R[f'years_{s}_{int(rate*100)}']=dict(n=len(q),reached=round((q<99).mean(),2),median=float(q.median()),fast=float(q.quantile(.1)),slow=float(q.quantile(.9)))
    # Uzbekistan
    u=path('uzb',2013,2025); u.round(4).to_csv(O+'uzbekistan.csv'); R['uzb']=dict(growth=u.prod().round(2).to_dict(),saver_2013=pd.Series(saver('uzb',2013,2025)).round(2).to_dict(),from_2016=u.loc[2016:,['deposit','dollars','dollar_deposit','prices']].cumprod().round(2).to_dict())
    # Appendix: your country on one line
    rows=[]
    s20=pd.read_csv(O+'saver_2005_2025.csv',index_col=0)
    for x in SAMPLE:
        g=path(x,1995,2025); u=g.dollars.dropna()
        if len(u)<20: continue
        d=g.dropna(subset=['deposit','prices']); m=multiple(x,2000,25); a=s20.loc[x]
        rows.append(dict(country=NAME[x],worst_year=int(u.idxmax())+1,worst=round((u.max()-1)*100),bad_years=int((u>=1.2).sum()),years=len(u),dep_beat=int((d.deposit>d.prices).sum()) if len(d)>=10 else np.nan,dep_years=len(d) if len(d)>=10 else np.nan,**{h:a[h] for h in('deposit','dollars','gold','shares')},multiple=m))
    pd.DataFrame(rows).sort_values('country').to_csv(O+'country_table.csv',index=False); R['country_table_rows']=len(rows)
    json.dump(R,open(O+'summary.json','w'),indent=1,default=float,ensure_ascii=False)
if __name__=='__main__':
    main(); print(json.dumps(R,indent=0,default=float,ensure_ascii=False))
