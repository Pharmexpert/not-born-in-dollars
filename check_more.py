"""A second, separately written run of the tests in tests_more.py. Plain Python on the raw files; shares only the list of countries and the assumptions."""
import csv,json,os,statistics as st
H=os.path.dirname(os.path.abspath(__file__))
def load(n):
    d={}
    for r in csv.DictReader(open(f'{H}/data/wdi_{n}.csv')):
        if r[n] not in('','nan'): d.setdefault(r['geo'],{})[int(float(r['time']))]=float(r[n])
    return d
FX,CP,IN,DP,PO=map(load,('pa_nus_fcrf','fp_cpi_totl','fp_cpi_totl_zg','fr_inr_dpst','sp_pop_totl'))
OUT='aut bel cyp deu esp est fin fra grc hrv irl ita ltu lux lva mlt nld prt svk svn usa ecu slv pan pri tls zwe lbr irn irq mmr syr sdn ssd ven lby lbn yem prk cub som afg eri tkm'.split()
C=sorted(c for c in FX if PO.get(c,{}).get(2024,0)>=1e6 and c not in OUT)
for c in C:
    FX[c]={y:v for y,v in FX[c].items() if v>=.001}; p=dict(CP.get(c,{}))
    if len(p)<5:
        p={};v=1.
        for y in sorted(IN.get(c,{})): v*=1+IN[c][y]/100; p[y]=v
    else:
        for y in sorted((y for y in p if p[y]<.1),reverse=True):
            if y+1 in p and y+1 in IN.get(c,{}): p[y]=p[y+1]/(1+IN[c][y+1]/100)
            else: del p[y]
    CP[c]=p; d=dict(DP.get(c,{})); ys=sorted(d)
    for a,b in zip(ys,ys[1:]):
        for y in range(a+1,min(b,a+3)): d[y]=DP[c][a]+(DP[c][b]-DP[c][a])*(y-a)/(b-a)
    DP[c]=d
sh=[];cp={};bo=[];w=v=1.;last=None;div=0.
for r in csv.DictReader(open(H+'/data/sp500_shiller_monthly.csv')):
    y=int(r['Date'][:4]); p=float(r['SP500']); div=float(r['Dividend']) if r['Dividend'] not in('','nan') else div; i=float(r['Long Interest Rate'])/100
    if last: w*=(p+div/12)/last[0]; v*=sum(last[1]/2/(1+i/2)**(k-1/6) for k in range(1,21))+(1+i/2)**(1/6-20)
    last=(p,i); sh.append((y,w)); bo.append((y,v)); cp.setdefault(y,[]).append(float(r['Consumer Price Index']))
yr=lambda L:{y:st.mean(b for a,b in L if a==y) for y in {a for a,_ in L}}
SH,BO=yr(sh),yr(bo); US={y:st.mean(k) for y,k in cp.items()}; ff={}
for r in csv.DictReader(open(H+'/data/fed_funds_monthly.csv')): ff.setdefault(int(r['date'][:4]),[]).append(float(r['fed_funds_rate']))
FF={y:st.mean(k) for y,k in ff.items()}
def real(c,y,k):           # growth of buying power from year y to y+1: n notes, u dollar deposit, d local deposit, s world shares, b American bonds
    try:
        q=CP[c][y]/CP[c][y+1]
        if k=='d': return (1+DP[c][y]/100)*q
        q*=FX[c][y+1]/FX[c][y]; return q*{'n':1,'u':1+FF[y]/100,'s':SH[y+1]/SH[y]*.98*.995,'b':BO[y+1]/BO[y]*.995}[k]
    except KeyError: return None
def run(c,s,n,k):
    z=[real(c,y,k) for y in range(s,s+n)]; return None if None in z else z
def pile(z,a,b):
    t=0.
    for i,q in enumerate(z): t=(t+(a<=i<b))*q
    return t
O={}; share=lambda L,f:round(sum(map(f,L))/len(L),3)
# the map of 1995-2010 and the years after it
up=lambda c,y:FX[c][y+1]/FX[c][y] if y in FX[c] and y+1 in FX[c] else None
lab=lambda n:'calm' if n==0 else 'mixed' if n<3 else 'stormy'
one={c:lab(sum((up(c,y) or 0)>=1.2 for y in range(1995,2010))) for c in C}; two={c:lab(sum((up(c,y) or 0)>=1.2 for y in range(2010,2025))) for c in C}
O['map_same']=[len(C),sum(one[c]==two[c] for c in C)]; O['fund_later']={}
for l in('calm','mixed','stormy'):
    r=[(real(c,y,'u'),real(c,y,'d')) for c in C if one[c]==l for y in range(2010,2025)]; r=[k for k in r if None not in k]
    O['fund_later'][l]=[len(r)]+[share(r,lambda k:x*k[0]+(1-x)*k[1]<.9) for x in(0,.25,.5,.75,1)]
# dollars bought after a storm
a=[run(c,y+1,3,'n') for c in C for y in range(1995,2022) if (up(c,y) or 0)>=1.2]; a=[k[0]*k[1]*k[2] for k in a if k]; O['after_storm_3y']=[len(a),round(st.median(a),2),share(a,lambda k:k<.8)]
# early savers, coffee
for n,A in((40,(5,10,15,20)),(42,(17,))):
    for k in 'sd':
        z=[run(c,s,n,k) for c in C for s in range(1970,2026-n)]; z=[q for q in z if q]
        for x in A: O[f'early {x} of {n} {k}']=[len(z),share(z,lambda q:pile(q,0,x)>pile(q,x,n))]
for k in 'sdn':
    z=[run(c,s,10,k) for c in C for s in range(1970,2016)]; z=[pile(q,0,10) for q in z if q]; O['coffee '+k]=[len(z),round(st.median(z),1),share(z,lambda q:q<10)]
# floor of seven tenths and a share of one thirtieth
def life(c,s,n):
    p,q=run(c,s,n,'s'),run(c,s,n,'b')
    if not p or not q: return None
    v=30.;sp=[]
    for i,j in zip(p,q): g=min(v,max(.7,v/30)); sp.append(g); v=(v-g)*(.6*i+.4*j)
    return min(sp)<.7-1e-9,st.mean(sp)
for nm,L in(('older',[life(c,s,30) for c in C for s in range(1970,1996)]),('class of 2000',[life(c,2000,25) for c in C])):
    L=[k for k in L if k]; O['floor '+nm]=[len(L),share(L,lambda k:k[0]),round(st.median(k[1] for k in L),2)]
# the dollar as a yardstick
z=[]
for c in C:
    for s in range(1970,2016):
        try: z.append(FX[c][s+10]/FX[c][s]*CP[c][s]/CP[c][s+10]*US[s+10]/US[s])
        except KeyError: pass
O['yardstick']=[len(z),share(z,lambda k:.9<k<1.1),share(z,lambda k:.8<k<1.2),share(z,lambda k:k<=.8),share(z,lambda k:k>=1.2)]
if __name__=='__main__': [print(k,v) for k,v in O.items()]
