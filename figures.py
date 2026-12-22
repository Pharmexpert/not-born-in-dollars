"""Draws the charts of the book from the same data as tests.py. One ink, 6x9 page."""
import os,json,sys,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tests as T
T.main() if not os.path.exists(T.O+'summary.json') else None
OUT=os.path.join(T.H,'figures'); os.makedirs(OUT,exist_ok=True); INK='#1a1a1a'; MID='#6f6f6f'; PALE='#c4c4c4'; 
plt.rcParams.update({'font.family':'Carlito','font.size':9,'text.color':INK,'axes.edgecolor':MID,'xtick.color':INK,'ytick.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,'xtick.major.width':.6,'ytick.major.width':.6})
W=4.5
def save(f,n): f.savefig(f'{OUT}/{n}.png',dpi=400,facecolor='white'); plt.close(f)
def ranked(s,name,ref,reftext,fmt,labels,dark,ylab,ylim,h=3.0,refx=.02,offs={},extra=None):
    """all countries in a line, lowest to highest, some of them named"""
    s=s.sort_values(); x=np.arange(len(s)); f,a=plt.subplots(figsize=(W,h),constrained_layout=True)
    a.bar(x,s.values,width=.62,color=[INK if dark(v) else PALE for v in s.values],linewidth=0)
    for v,t in zip(ref,reftext):
        a.axhline(v,color=INK,lw=.9,ls=(0,(4,2))); a.text(refx*len(s),v,t,va='bottom',ha='left',fontsize=8.5,bbox=dict(fc='white',ec='none',pad=.8,alpha=.9))
    pos=list(s.index)
    for c in labels:
        i=pos.index(c); dx,dy=offs.get(c,(0,0)); a.annotate(f'{c} {fmt(s[c])}',(i,s[c]),xytext=(dx,8+dy),textcoords='offset points',ha='center' if dx==0 else('right' if dx<0 else 'left'),va='bottom',fontsize=7.8,arrowprops=dict(arrowstyle='-',lw=.5,color=MID,shrinkA=0,shrinkB=1))
    a.set_ylim(*ylim); a.set_xlim(-1,len(s)); a.set_xticks([]); a.set_ylabel(ylab); a.set_xlabel(f'{len(s)} countries, from lowest to highest'); a.spines['bottom'].set_visible(False); a.tick_params(length=2)
    if extra: extra(a)
    save(f,name)
pc=lambda v:f'{v*100:.0f}%'
if __name__=='__main__':
    from matplotlib.ticker import FuncFormatter as FF
    P=lambda a:a.yaxis.set_major_formatter(FF(lambda v,_:f'{v*100:.0f}%'))
    s=pd.read_csv(T.O+'saver_2005_2025.csv').dropna(subset=['dollars','gold','shares']).set_index('country').dollars
    ranked(s,'fig1',[1],['100% = kept its buying power'],pc,['Haiti','Kenya','Mexico','India','South Africa','Brazil','Nigeria'],lambda v:v>=1,'Buying power kept',(0,1.5),refx=.0,offs={'Kenya':(4,2),'South Africa':(-12,14),'Brazil':(-14,16),'Nigeria':(-6,2),'Haiti':(6,58)},extra=P)
    b=pd.read_csv(T.O+'premium.csv',index_col=0); b['win']=(b.win*b.n).round()/b.n; f,a=plt.subplots(figsize=(W,2.7),constrained_layout=True); x=np.arange(len(b))
    a.bar(x,b.win,width=.62,color=[PALE if v<.6 else INK for v in b.win]); a.axhline(.5,color=INK,lw=.9,ls=(0,(4,2))); a.text(-.45,.515,'a coin toss',fontsize=8.5,bbox=dict(fc='white',ec='none',pad=.6))
    for i,v in enumerate(b.win): a.text(i,v+.012,f'{int(v*100+.5)}%',ha='center',va='bottom',fontsize=9)
    a.set_xticks(x,['less or\nequal','0 to 3','3 to 6','6 to 10','10 to 15','15 to 25','over 25']); a.set_xlabel('How much more the local deposit paid than a dollar one, in percentage points'); a.set_ylabel('Local deposit won'); a.set_ylim(0,.86); P(a); a.tick_params(length=2); save(f,'fig2')
    q=pd.read_csv(T.O+'panel_1995_2025.csv').dropna(subset=['dollars']); n=(q.dollars>=1.2).groupby(q.c).sum(); n.index=[T.NAME[c] for c in n.index]; n=n[n>=4].sort_values(); print(len(n),n.to_dict())
    f,a=plt.subplots(figsize=(W,5.1),constrained_layout=True); y=np.arange(len(n)); a.barh(y,n.values,height=.62,color=INK)
    for i,v in enumerate(n.values): a.text(v+.2,i,str(v),va='center',fontsize=8.5)
    a.set_yticks(y,n.index,fontsize=8.5); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.tick_params(length=0); a.set_ylim(-.7,len(n)-.3); a.set_xlim(0,17.5); save(f,'fig3')
    e=json.load(open(T.O+'summary_extra.json'))['mix_by_start_median']; f,a=plt.subplots(figsize=(W,3.0),constrained_layout=True)
    for k,c,l,tx in(('shares',INK,'-',('World shares',1981.6,4.45)),('gold',MID,(0,(5,1.6)),('Gold',1991.3,2.68))):
        v=pd.Series(e[k]); v.index=v.index.astype(int); a.plot(v.index,v.values,color=c,ls=l,lw=1.8,solid_capstyle='round'); a.text(tx[1],tx[2],tx[0],fontsize=9.5,fontweight='bold',color=INK)
    a.axhline(1,color=INK,lw=.7,ls=(0,(1,2))); a.text(1974.9,1.05,'100%: as much as was put in',fontsize=8.2,va='bottom'); a.set_ylim(0,5.2); a.set_xlim(1974.5,2005.5); a.set_xlabel('First of twenty years of saving'); a.set_ylabel('Buying power at the end'); P(a); a.tick_params(length=2); save(f,'fig4')
    m=pd.read_csv(T.O+'multiple_2000_25y.csv').set_index('country').multiple; US=T.multiple('US',2000,25)
    ranked(m,'fig5',[25],[''],lambda v:f'{v:.0f}',['Japan','Chile','India','Indonesia','New Zealand','Czechia','Kenya','Angola','Serbia'],lambda v:v<=25,'Years of spending needed in 2000',(0,76),h=3.2,offs={'Japan':(6,30),'Chile':(12,28),'Indonesia':(-4,4),'New Zealand':(-6,14),'Czechia':(-14,14),'Kenya':(-16,20),'Angola':(-10,2),'Serbia':(-8,0)},refx=0,extra=lambda a:a.text(43,8,'Dark: 25 was enough. Pale: it was not.',ha='left',fontsize=8.5,bbox=dict(fc='white',ec='none',pad=2)))
    k=pd.Series({T.NAME[x]:T.FXR[x].get(2012,np.nan)/T.FXR[x].get(2000,np.nan)/(T.P[x].get(2012,np.nan)/T.P[x].get(2000,np.nan)) for x in T.SAMPLE}).replace(np.inf,np.nan).dropna(); us=T.USP[2000]/T.USP[2012]
    k=k.drop('Congo (Kinshasa)')
    ranked(k,'fig6',[us],[f'In the United States {us*100:.0f}%'],pc,['Kenya','Kazakhstan','India','China','Malaysia','Mexico','Gambia'],lambda v:v<us,'What one 2000 dollar still bought',(0,1.3),h=3.0,refx=0,offs={'Kenya':(10,30),'Kazakhstan':(14,8),'Gambia':(-6,0),'Mexico':(-6,4)},extra=P)
    e=json.load(open(T.O+'summary_new.json'))['horizon']; h=[int(k) for k in e]; f,a=plt.subplots(figsize=(W,2.9),constrained_layout=True)
    for k,c,l,tx,y0 in(('lost_fifth',INK,'-','World shares',.175),('dep_lost_fifth',MID,(0,(5,1.6)),'Local deposit',.262)):
        a.plot(h,[e[str(i)][k] for i in h],color=c,ls=l,lw=1.8,marker='o',ms=3.5)
    a.text(5.4,.235,'World shares',fontsize=9.5,fontweight='bold'); a.text(17.2,.205,'Local deposit',fontsize=9.5,fontweight='bold'); a.set_ylim(0,.3); a.set_xticks(h); a.set_xlabel('Years the money was left alone'); a.set_ylabel('Lost more than a fifth'); P(a); a.tick_params(length=2); save(f,'fig7')
