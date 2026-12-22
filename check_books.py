"""A second, separately written run of the main results in tests_books.py. Reads the raw files itself; plain loops, no pandas arithmetic."""
import csv,json,os,statistics as st,datetime
H=os.path.dirname(os.path.abspath(__file__))
import tests as T   # used only for the list of countries
def load(n):
    d={}
    for r in csv.DictReader(open(f'{H}/data/wdi_{n}.csv')):
        v=r[n]
        if v not in('','nan'): d.setdefault(r['geo'],{})[int(float(r['time']))]=float(v)
    return d
FX,CPI,INF,DEP,LEN=[load(n) for n in('pa_nus_fcrf','fp_cpi_totl','fp_cpi_totl_zg','fr_inr_dpst','fr_inr_lend')]
gold={int(r[0]):float(r[1]) for r in list(csv.reader(open(H+'/data/gold_annual_usd.csv')))[1:]}
# American shares: total return index, month by month, then yearly average; prices likewise
idx=1.;prev=None;by={};cp={};bd={};bi=1.;py=None;ld=0.
for r in csv.DictReader(open(H+'/data/sp500_shiller_monthly.csv')):
    y=int(r['Date'][:4]); p=float(r['SP500']); ld=float(r['Dividend']) if r['Dividend'] not in('','0.0','nan') else ld
    if prev: idx*=(p+ld/12)/prev
    prev=p; by.setdefault(y,[]).append(idx); cp.setdefault(y,[]).append(float(r['Consumer Price Index'])); z=float(r['Long Interest Rate'])/100
    if py is not None:
        # a new ten-year bond at last month's yield, sold one month later: half-yearly coupons, 1/6 of a half-year gone
        bi*=sum(py/2/(1+z/2)**(k-1/6) for k in range(1,21))+(1+z/2)**-(20-1/6)
    py=z; bd.setdefault(y,[]).append(bi)
SH={y:sum(v)/len(v) for y,v in by.items()}; BO={y:sum(v)/len(v) for y,v in bd.items()}
def fill(d):
    o=dict(d); ys=sorted(d)
    for a,b in zip(ys,ys[1:]):
        for y in range(a+1,min(b,a+3)): o[y]=d[a]+(d[b]-d[a])*(y-a)/(b-a)      # at most two missing years after a known one
    return o
def prices(c):
    d=dict(CPI.get(c,{}))
    if len(d)>=5:
        small=[y for y in d if d[y]<.1]                             # five decimals in the file: rebuild from yearly inflation
        for y in sorted(small,reverse=True):
            try: d[y]=d[y+1]/(1+INF[c][y+1]/100)
            except KeyError: d.pop(y)
        return d
    o={};v=1.
    for y in sorted(INF.get(c,{})): v*=1+INF[c][y]/100; o[y]=v
    return o
FX={c:{y:v for y,v in d.items() if v>=.001} for c,d in FX.items()}
P={c:prices(c) for c in T.SAMPLE}; D={c:fill(DEP.get(c,{})) for c in T.SAMPLE}; LR={c:fill(LEN.get(c,{})) for c in T.SAMPLE}
def g(c,k,y):
    """growth of buying power of asset k from year y to y+1"""
    try:
        p=P[c][y+1]/P[c][y]; f=1 if k in 'pd' else FX[c][y+1]/FX[c][y]
        n={'s':lambda:f*SH[y+1]/SH[y]*.98*.995,'g':lambda:f*gold[y+1]/gold[y],'b':lambda:f*BO[y+1]/BO[y]*.995,'d':lambda:1+D[c][y]/100,'p':lambda:p}[k]()
        return n if k=='p' else n/p
    except(KeyError,ZeroDivisionError): return None
def run(c,k,s,n):
    v=[g(c,k,y) for y in range(s,s+n)]; return None if None in v else v
O={}
z=[];e=[];r_=[]
for c in T.SAMPLE:
    for s in range(1970,1996):
        v=run(c,'s',s,30)
        if v:
            pot=0.
            for q in v: pot=(pot+.1)*q
            z.append(pot/.9)
    for s in range(1970,1986):
        v=run(c,'s',s,40)
        if v:
            a=b=0.
            for i,q in enumerate(v): a=(a+(i<10))*q; b=(b+(i>=10))*q
            e.append(a/b)
O['tenth_30y']=[len(z),round(st.median(z),1),round(sum(q>=30 for q in z)/len(z),3)]; O['early']=[len(e),round(sum(q>1 for q in e)/len(e),3),round(st.median(e),2)]
end=[];ex={'<=15':[0,0],'>25':[0,0]};ra=[]
for c in T.SAMPLE:
    for s in range(1970,1996):
        a,b=run(c,'s',s,30),run(c,'b',s,30)
        if not(a and b): continue
        m=[.6*x+.4*y for x,y in zip(a,b)]; pot=30.;ten=None
        for i,q in enumerate(m):
            pot=max(pot-1,0)*q
            if i==9: ten=pot
        end.append(pot); k='<=15' if ten<=15 else '>25' if ten>25 else None
        if k: ex[k][0]+=1; ex[k][1]+=pot<=0
        pot=30.;c1=1.;low=1.;tot=0.;dead=False
        for q in m:
            c1*=.9 if pot<15*c1 else 1.1 if pot>40*c1 else 1
            pay=min(c1,pot); tot+=pay; low=min(low,pay)
            if pay<c1: dead=True
            pot=(pot-pay)*q
        ra.append((0. if dead else low,tot/30,pot))
O['left_30x']=[len(end),round(sum(q<=0 for q in end)/len(end),3),round(st.median(end),1),round(sum(q>=60 for q in end)/len(end),3)]; O['exam']=ex
O['rails_30_15_40']=[round(sum(q[0]<=0 for q in ra)/len(ra),3),round(sum(q[0]<.7 for q in ra)/len(ra),3),round(st.median(q[1] for q in ra),2),round(st.median(q[2] for q in ra),1)]
bo={5:[],10:[]};inf={5:[],10:[]};inf95=[]
for c in T.SAMPLE:
    for n in(5,10):
        for s in range(1980,2026-n):
            i=LR[c].get(s); p=run(c,'p',s,n)
            if not i or i<=0 or not p: continue
            i/=100; pay=i/(1-(1+i)**-n); lev=1.;cost=0.
            for q in p: lev*=q; cost+=pay/lev
            inf[n].append(cost)
            if n==5 and s>=1995: inf95.append(cost)
            v=run(c,'s',s,n)
            if not v: continue
            A=1.;B=0.;lev=1.
            for q,pp in zip(v,p): lev*=pp; A*=q; B=B*q+pay/lev
            bo[n].append(A-B)
O['borrow_shares']={n:[len(v),round(sum(q>0 for q in v)/len(v),3),round(st.median(v),3)] for n,v in bo.items()}; O['inflation_paid']={n:[len(v),round(sum(q<1 for q in v)/len(v),3),round(st.median(v),3)] for n,v in inf.items()}; O['inflation_paid_5y_from_1995']=[len(inf95),round(sum(q<1 for q in inf95)/len(inf95),3),round(st.median(inf95),3)]
db=[]
for c in T.SAMPLE:
    for s in range(1995,2021):
        a=b=1.
        for y in range(s,2025):
            p=g(c,'p',y); i=D[c].get(y)
            if p is None or i is None: break
            a*=1+i/100; b*=p
            if a>=2: db.append((y+1-s,a/b)); break
O['doubling']=[len(db),st.median(q[0] for q in db),round(st.median(q[1] for q in db),2),round(sum(q[1]<1 for q in db)/len(db),3)]
bb=[]
for c in T.SAMPLE:
    for s in range(1975,2006):
        v=run(c,'s',s,20)
        if v:
            v.sort(); f=lambda w:__import__('math').prod(w); bb.append((f(v),f(v[:-2]),f(v[2:])))
O['best_years']=[len(bb)]+[round(st.median(q[k] for q in bb),2) for k in range(3)]
if __name__=='__main__':
    for k,v in O.items(): print(k,v)
