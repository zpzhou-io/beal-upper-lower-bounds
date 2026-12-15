"""All jobs have an integer index i in [0,N-1]; coordinate = start + step*i."""
from ranges import *
from screen import superlist
from math import gcd,isqrt,prod
from typing import NamedTuple
class Job(NamedTuple):
    z:int
    b:int
    axis:int  # 0 = x>0 (45) or signed x (37), 1 = signed odd part of y
    start:int
    step:int
    N:int
    Tmax:int
@lru_cache(200000)
def up(milli):
    return expup(F(milli,1000))
def iroot(n,r):
    if n<0 and r%2:return -iroot(-n-1,r)-1
    if n<0: raise ValueError()
    if r==4:return isqrt(isqrt(n))
    if n<=1:return n
    a=1<<((n.bit_length()+r-1)//r)
    while True:
        b=((r-1)*a+n//(a**(r-1)))//r
        if b>=a:return a
        a=b
@lru_cache(8)
def fourth_residues(Z):
    # Fixed Z, all b. First compute roots of Z modulo successive 2^j.
    # Roots of Z-2^j modulo 2^(j+1) are the complementary lifts.
    res=[1];a={};step=2
    for k in range(1,231):
        if not res:break
        nxt=[];other=[]
        for x in res:
            for y in (x,x+step):
                (other if (y**4-Z) & step else nxt).append(y)
        if not k%5:a[k//5]=other
        res=nxt;step*=2
    return a
def paths(f,p,z,b,T):
    r,m=divmod(f,10);Z=z**p
    # signed t range intersecting x^4 >= 16 when r=4
    lower=-T;upper=T
    if r==4:upper=min(upper,iroot(Z-16,5)//(1<<b))
    lower|=1;upper-=(upper+1)%2
    if lower>upper:return []
    tjob=Job(z,b,1,lower,2,(upper-lower)//2+1,T)
    V=(T<<b)**m
    start=iroot(Z-V-1,r)+1 if r==3 else iroot(max(15,Z-V-1),4)+1
    last=iroot(Z+V,r)
    if start>last:return []
    step=2;res=[(Z-1)%2]
    if b>0:
        # x^r = Z - 2^(mb) (mod 2^(mb+1)), from the exact valuation of y.
        if last-start+1 >= (1<<(m*b+1))*tjob.N:return [tjob]
        if r==4:
            step=1<<(m*b+1);res=fourth_residues(Z).get(b,[])
        else:
            a=Z-(1<<(m*b));res=[1]
            for k in range(2,m*b+2):
                res=[y for x in res for y in (x,x+step) if not (y**r-a)%(step*2)]
                if not res:return []
                step*=2
    xjobs=[]
    for rem in res:
        x=start+(rem-start)%step
        if x<=last:xjobs.append(Job(z,b,0,x,step,(last-x)//step+1,T))
    return xjobs if sum(x.N for x in xjobs)*max(1,(m-2)//2)<=tjob.N else [tjob]
@lru_cache(None)
def rows_for(f,p):
    return getrows(f,chosen(f,p))
def prepare(f,p,w):
    if f not in (37,45) or not prime(p) or not 11<=p<=C[SIG[f]][0]:raise ValueError('prime required')
    if not valuations(f,p,w):return []
    if f==45 and w==1:return [] # input Corollary 4.3
    d=rawheight(rows_for(f,p),p,w)
    if not d:return []
    r,m=divmod(f,10); v=w**p
    if f==45:
        Fz,J,K={11:(217730,455960,844280),13:(220120,433700,844280)}.get(p,(222520,427460,847250))
        rad=prod(q for q,i in factor(w))
        base=min(up(109000)*rad**4//v,iroot(up(J)//v**3,5),iroot(up(K)//v,15),iroot(up(353000)//v,5))
        V=234
    else:
        Fz=550000 if p<95 else 128120
        S,J,K={11:(403980,826220,800670),13:(372210,757770,739790)}.get(p,(337230,685960,668640))
        base=min(iroot(up(S)//v,7),iroot(up(J)//v**3,7),iroot(up(K)//v,21))
        if p in (11,13):base=min(base,up(46192 if p==11 else 40170)//w)
        V=216
    jobs=[]
    for e in (0,1,2):
        if all(any(c+term(max(t.values()),2)<0 for c,k,t in d[e,s]) for s in range(3)):continue
        if e==1 and f==45 and w%16 not in (1,15):continue
        for j in ([0] if not e else range(1,V//(p if e==2 else m)+1)):
            a=j if e==2 else 0;b=j if e==1 else 0
            z=w<<a
            if z==1:continue
            if v<<(a*p)>up(Fz):break
            val=None if e==0 else p*a if e==2 else m*b
            h=limits(d,e,val)
            if h<0:continue
            full=iroot(up(516000)//(v<<(a*p)),m) if f==45 else iroot(up(550000),m)
            T=min(base,full>>b,iroot(up(h),m))
            if not T:continue
            if f==37 or not b or w%16==1:jobs.extend(paths(f,p,z,b,T))
            if f==45 and (not b or (-w)%16==1):
                g=limits(d,e,val,True)
                if g>=0:jobs.extend(paths(f,p,-z,b,min(T,iroot(up(g),m))))
    return jobs
def exact(j,f,p,index):
    r,m=divmod(f,10);v=j.start+j.step*index
    if j.axis==1:
        y=v<<j.b; A=j.z**p-y**m
        if r==4 and A<16:return []
        x=iroot(A,r)
    else:
        x=v;y=iroot(j.z**p-x**r,m)
    if min(abs(x),abs(y),abs(j.z))<=1 or gcd(y,j.z)!=1:return []
    if x**r+y**m!=j.z**p or abs(y)>(j.Tmax<<j.b) or (y&-y)!=1<<j.b:return []
    return [[x,y,j.z],[-x,y,j.z] if r==4 else [-x,-y,-j.z]]
def domain(f,p,low,high):
    it=superlist(f,p,low,high,rows_for(f,p))
    for w in it:
        js=prepare(f,p,w)
        if js:yield w,js
