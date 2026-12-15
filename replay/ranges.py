"""Disjoint height layers. No dependency on any lower-bound checking code."""
import math,json,sys,os
from functools import lru_cache
from fractions import Fraction as F
from coeff import ROOT, getrows, expup, D, term, logints
from archive.targets import C,prime,top,root
SIG={34:'3-4',35:'3-5',37:'3-7',45:'4-5'}
def U(f,n):
    mx,a,b,c=C[SIG[f]]
    if n>mx or n<11:raise ValueError(n)
    if f==34: M=a if n<13 else b if n<17 else c
    elif f==37:M=a if n<13 else b if n<17 else c
    elif n in (11,13) or n>=17:M={11:a,13:b}.get(n,c)
    elif f==45:M=153000
    else:M=1670000
    return M,top(n,M)
def factor(w):
    n=w;L=[]
    for i in range(3,math.isqrt(n)+1,2):
        if i*i>n:break
        if n%i:continue
        a=0
        while n%i==0:a+=1;n//=i
        L.append((i,a))
    if n>1:L.append((n,1))
    return L
def valuations(f,n,w):
    if f==37: caps={3:94,5:69,7:69,11:68,13:68};tail=41
    elif f==45:caps={3:73,5:51,7:43,11:35,13:35};tail=31
    else:return True
    return all(n*i<=caps.get(q,tail) for q,i in factor(w))
def chosen(f,n):
    if f==45:return min(17,n)
    if f==37:return min(23,n)
    return n
def allowed2(e,q,p,f):
    if e==0:return q>0
    return q>0 and q%(p if e==2 else f%10)==0
def zcap(row,f,p):
    """Price log(w) with a rational lambda. The tail has zero or negative deficit.
    Optimize on the finite breakpoints for a tighter safe cap."""
    t=row['t'];tail=row['tail'];e=row['e']
    t2=[v for q,v in t[2].items() if allowed2(e,q,p,f)]
    if not t2:return 0
    base=row['c']+term(max(t2),2)
    scales=[(-x)//(i//p) for i,x in t[tail].items() if i>0 and not i%p]
    # all odd primes above the tail have no positive allowed state in this case
    limit=min(scales) if scales else 100000*10**11
    if limit<=0:return 10**100
    terms=[];slopes={limit}
    for q in t:
        if q==2 or q==tail:continue
        choices=[(i//p,x) for i,x in t[q].items() if not i%p]
        prev=term(t[q][0],q)
        if len(choices)==1:continue
        terms.append((q,choices,prev))
        for i,x in choices:
            for j,y in choices:
                if j>i and 0<(x-y)//(j-i)<limit:slopes.add((x-y)//(j-i))
    val=None
    for L in slopes:
        a=base+sum(term(max(x+L*i for i,x in opts),q)-prev for q,opts,prev in terms)
        v=F(a,L*1000000)
        if val is None or v<val:val=v
    return 0 if val<0 else expup(val)
@lru_cache(None)
def caps(f,p):
    rows=getrows(f,chosen(f,p))
    ans={}
    for r in rows:
        if r['k']:continue
        key=r['e'],r['s']
        ans[key]=min(ans.get(key,10**100),zcap(r,f,p))
    return [max((v for (e,s),v in ans.items() if e==j),default=0) for j in range(3)]
def getval(r,p,facs):
    c=r['c'];t=r['t'];Q=r['tail']
    for q,i in facs:
        tab=t[min(q,Q)]
        v=tab.get(i*p)
        if v is None:return None
        c+=term(v,q)
        if q<Q:c-=term(tab[0],q)
    return c
def rawheight(rows,p,w):
    facs=factor(w)
    d={}
    for r in rows:
        e,s=r['e'],r['s'];c=getval(r,p,facs)
        if c==None:return {}
        b=d.setdefault((e,s),[])
        b.append((c,r['k'],r['t'][2]))
    return d
def limits(d,e,v,negative=False):
    R=-1
    for s in range(3):
        if negative and s==1:continue
        if (e,s) not in d:continue
        h=10**8
        for c,k,t in d[e,s]:
            h2=max(t.values()) if v==None else t.get(v)
            if h2 is None or (x:=c+term(h2,2))<0:h=-1;break
            if k:h=min(h,-(-1000*x//(k*D)))
        R=max(R,h)
    return R
if __name__=='__main__':
    for f,p in [(45,11),(45,13),(45,17),(45,19),(45,23),(37,11),(37,13),(37,17),(37,19),(37,23),(37,29),(37,31),(37,37),(37,43),(37,59),(37,97),(35,11)]:
        print(f,p,U(f,p)[1],caps(f,p),flush=True)
