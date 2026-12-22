"""Second, separately written computation of the main results: plain Python, no pandas, no import from tests*.py.
It shares with the first program the data files, the list of countries left out and the stated assumptions (Appendix B)."""
import csv,json,os,statistics as st
from collections import defaultdict
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/data/'; NAN=None
def read(name):
    out=defaultdict(dict)
    with open(f'{D}wdi_{name}.csv') as f:
        for row in csv.DictReader(f): out[row['geo']][int(row['time'])]=float(row[name])
    return out
cpi=read('fp_cpi_totl'); infl=read('fp_cpi_totl_zg'); fx=read('pa_nus_fcrf'); dep=read('fr_inr_dpst'); lend=read('fr_inr_lend'); pop=read('sp_pop_totl')
OUT=set('aut bel cyp deu esp est fin fra grc hrv irl ita ltu lux lva mlt nld prt svk svn usa ecu slv pan pri tls zwe lbr irn irq mmr syr sdn ssd ven lby lbn yem prk cub som afg eri tkm'.split())
C=sorted(c for c in fx if pop[c].get(2024,0)>=1e6 and c not in OUT)
price={}
for c in C:
    fx[c]={y:v for y,v in fx[c].items() if v>=.001}                 # rounded to five decimals in the file: smaller rates are unusable
    if len(cpi[c])>=5:
        price[c]=dict(cpi[c])
        for y in range(2025,1959,-1):                               # tiny index values are rounded too: go back with the inflation rate
            if y in price[c] and price[c][y]<.1:
                if y+1 in price[c] and y+1 in infl[c]: price[c][y]=price[c][y+1]*100/(100+infl[c][y+1])
                else: del price[c][y]
    else:
        lvl=1.0; price[c]={}
        for y in sorted(infl[c]): lvl*=1+infl[c][y]/100; price[c][y]=lvl
def bridge(s):          # fill gaps of one or two years on a straight line
    s=dict(s); ys=sorted(s)
    for a,b in zip(ys,ys[1:]):
        for k in range(a+1,min(b,a+3)): s[k]=s[a]+(s[b]-s[a])*(k-a)/(b-a)
    return s
dep={c:bridge(dep[c]) for c in C}; 
stock=defaultdict(list); bond=defaultdict(list); usp=defaultdict(list); wealth=1.0; bw=1.0; prev=None; last_d=0
with open(D+'sp500_shiller_monthly.csv') as f:
    for r in csv.DictReader(f):
        y=int(r['Date'][:4]); p=float(r['SP500']); last_d=float(r['Dividend']) if r['Dividend'] else last_d; i=float(r['Long Interest Rate'])/100 if r['Long Interest Rate'] else NAN
        if prev:
            wealth*=(p+last_d/12)/prev[0]
            if i is not None and prev[1] is not None:       # price of last month's par bond, one month older, at this month's yield
                q=0
                for k in range(1,21): q+=prev[1]/2/(1+i/2)**(k-1/6)
                bw*=q+1/(1+i/2)**(20-1/6)
        prev=(p,i); stock[y].append(wealth); bond[y].append(bw)
        if r['Consumer Price Index']: usp[y].append(float(r['Consumer Price Index']))
avg=lambda d:{y:sum(v)/len(v) for y,v in d.items()}
stock,bond=avg(stock),avg(bond); fed=defaultdict(list)
for r in csv.DictReader(open(D+'fed_funds_monthly.csv')): fed[int(r['date'][:4])].append(float(r['fed_funds_rate']))
fed=avg(fed); gold={}
for r in list(csv.reader(open(D+'gold_annual_usd.csv')))[1:]: gold[int(float(r[0]))]=float(r[1])
def step(c,y,home):     # real growth in local buying power from year y to y+1
    try:
        if home=='deposit': g=1+dep[c][y]/100
        elif home=='note': g=fx[c][y+1]/fx[c][y]
        elif home=='usdep': g=fx[c][y+1]/fx[c][y]*(1+fed[y]/100)
        elif home=='share': g=fx[c][y+1]/fx[c][y]*stock[y+1]/stock[y]*.98*.995
        elif home=='bond': g=fx[c][y+1]/fx[c][y]*bond[y+1]/bond[y]*.995
        elif home=='gold': g=fx[c][y+1]/fx[c][y]*gold[y+1]/gold[y]
        return g*price[c][y]/price[c][y+1]
    except (KeyError,ZeroDivisionError): return NAN
def save(c,s,n,home):
    pot=0
    for y in range(s,s+n):
        g=step(c,y,home)
        if g is None: return NAN
        pot=(pot+1)*g
    return pot/n
def need(c,s,n):
    tot,disc=0,1
    for y in range(s,s+n):
        a,b=step(c,y,'share'),step(c,y,'bond')
        if a is None or b is None: return NAN
        tot+=disc; disc/=.6*a+.4*b
    return tot
ok=lambda L:[x for x in L if x is not None]; pc=lambda L:round(100*sum(L)/len(L),1); R={}
def have(c,s,n,*hs): return all(step(c,y,h) is not None for h in hs for y in range(s,s+n))
for s in(1995,2000,2004,2005):
    A=[c for c in C if have(c,s,20,'note','gold','share')]; B=[c for c in A if have(c,s,20,'deposit')]
    R[f'savers {s}']=(len(A),pc([save(c,s,20,'note')>=1 for c in A]),round(st.median(save(c,s,20,'share') for c in A),2),round(st.median(save(c,s,20,'gold') for c in A),2),len(B),pc([save(c,s,20,'deposit')>=1 for c in B]),pc([save(c,s,20,'deposit')>save(c,s,20,'note') for c in B]))
for s,n in((1995,30),(2000,25)):
    m=ok([need(c,s,n) for c in C]); R[f'rule {s}']=(len(m),*[pc([x<=k for x in m]) for k in(25,30,33,40)])
m=ok([need(c,s,30) for c in C for s in range(1970,1996)]); R['rule 1970-95']=(len(m),*[pc([x<=k for x in m]) for k in(25,30,33,40)])
F=[]; pre=[]
for c in C:
    for y in range(1995,2025):
        a,b=step(c,y,'deposit'),step(c,y,'usdep')
        if a and b: F.append((a,b)); pre.append(((1+dep[c][y]/100)/(1+fed[y]/100)-1,a>b))
R['fund lost over a tenth, 0/25/50/75/100% dollars']=(len(F),*[pc([w*b+(1-w)*a<.9 for a,b in F]) for w in(0,.25,.5,.75,1)])
R['deposit beat dollar deposit by premium']=[pc([w for p,w in pre if lo<p<=hi]) for lo,hi in((-9,0),(0,.03),(.03,.06),(.06,.1),(.1,.15),(.15,.25),(.25,99))]
def prod(L):
    v=1
    for x in L: v*=x
    return v
for h in('share','deposit'):
    G={c:{y:step(c,y,h) for y in range(1970,2025)} for c in C}; o=[]
    for n in(1,5,10,15,20):
        q=[prod(G[c][y] for y in range(s,s+n)) for c in C for s in range(1970,2026-n) if all(G[c][y] is not None for y in range(s,s+n))]; o.append((n,len(q),pc([x<.8 for x in q])))
    R['lost over a fifth, '+h]=o
us=bridge(lend['usa']); W=[]
for c in C:
    if not lend.get(c): continue
    l=bridge(lend[c])
    for s in range(1995,2021):
        try:
            i,j=l[s]/100,us[s]/100+.04
            if s not in lend['usa']: continue
            pay=lambda r:r/(1-(1+r)**-5); a=sum(pay(i)*price[c][s]/price[c][s+k] for k in range(1,6)); b=sum(pay(j)*fx[c][s+k]/fx[c][s]*price[c][s]/price[c][s+k] for k in range(1,6))
            if i>j: W.append(b/a-1)
        except (KeyError,ZeroDivisionError): pass
W.sort(); R['dollar loans']=(len(W),pc([x<0 for x in W]),round(st.median(W),3),round(W[int(.95*len(W))],2))
K=defaultdict(list)
for c in C:
    for s in range(1975,2016):
        if have(c,s,10,'share','usdep'):
            a=[step(c,y,'share') for y in range(s,s+10)]; u=[step(c,y,'usdep') for y in range(s,s+10)]; K[s].append(prod(a)>(prod(a)+u[0]*prod(a[1:])+u[0]*u[1]*prod(a[2:]))/3)
R['all at once: starting years won, of']=(sum(sum(v)>len(v)/2 for v in K.values()),len(K))
E18=[]
for c in C:
    for s in range(1975,2008):
        if have(c,s,18,'share','deposit','usdep'):
            v=w=0
            for k in range(18):
                a,b=step(c,s+k,'share'),step(c,s+k,'deposit'); v=(v+1)*a; m=1 if k<13 else 1-(k-12)/5; w=(w+1)*(m*a+(1-m)*b)
            E18.append((v/18,w/18,save(c,s,18,'deposit')))
R['eighteen years: below what was put in (shares, slide, deposits)']=(len(E18),*[pc([e[i]<1 for e in E18]) for i in range(3)])
if __name__=='__main__':
    for k,v in R.items(): print(k,v)
