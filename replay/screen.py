"""Sparse outer screen with directed integer log bounds and complete z support."""
from ranges import *
import numpy as np
import time
@lru_cache(1)
def lut():
    return np.array([logints(x)[0] for x in range(1,4097)],np.int64)
def logs(w):
    shift=max(0,int(w[-1]).bit_length()-12)
    if w[0]>>shift<1: raise ValueError('split range')
    return lut()[(w>>shift)-1]+shift*logints(2)[0]
def envelope(r,f,p):
    t=r['t'];Q=r['tail']
    t2=[v for i,v in t[2].items() if allowed2(r['e'],i,p,f)]
    if not t2:return None
    c=r['c']+term(max(t2),2)
    L=min([(-v)//(i//p) for i,v in t[Q].items() if i>0 and i%p==0] or [p*10**11])
    # in units of 1e-6, round each positive bonus up
    L=min(L,10**14)
    if L<=0:raise ValueError('zero slope')
    add=[]
    for q in list(t)[1:-1]:
        for i,v in t[q].items():
            if i and i%p==0:
                j=i//p; a=v-t[q][0]+j*L
                if a>0:add.append((q**j,-(-a*logints(q)[1]//L)))
    if abs(c)//L+sum(x for _,x in add)>10**17:raise OverflowError()
    return -(-c//L),add
def superlist(f,p,lo,hi,rows,chunk=1<<19):
    # Nonselected branches use relaxed z support from the same height system.
    if f not in (37,45) or hi<=5000:
        yield from range(hi,lo-1,-2);return
    layers={}
    for r in rows:
        if r['k'] or r['tag']=='3mjoint0' or r['tag']=='45joint0':continue
        layers[r['e'],r['s']]=envelope(r,f,p)
    if len(layers)!=9:raise ValueError('nine orderings needed')
    end=hi
    while end>=lo:
        start=max(lo,end-2*chunk+2,((end//2)|1) if end>4095 else 1)
        w=np.arange(start,end+1,2,dtype=np.int64)
        logs0=logs(w)
        pick=np.zeros(len(w),bool)
        delta=np.empty(len(w),np.int64)
        for data in layers.values():
            if data is None:continue
            constant,bonuses=data
            delta.fill(constant)
            for q,v in bonuses:
                if q>end:continue
                j=(-start*(q+1)//2)%q
                delta[j::q]+=v
            pick |= delta>=logs0
        for x in w[pick][::-1]:yield int(x)
        end=start-2
def eligible(rows,f,p,w):
    if not valuations(f,p,w):return False
    facs=factor(w)
    for r in rows:
        if r['k'] or r['tag']=='3mjoint0' or r['tag']=='45joint0':continue
        c=getval(r,p,facs)
        if c is not None and c+term(max(r['t'][2].values()),2)>=0:return True
    return False
if __name__=='__main__':
    for f,p,lo in [(37,11,100000001),(37,13,1000001),(45,11,5001),(45,13,701),(45,17,101),(37,17,10001),(37,19,3001),(37,23,501)]:
        c=time.monotonic();r=getrows(f,chosen(f,p))
        l=superlist(f,p,lo,U(f,p)[1],r)
        a=[];n=0
        for w in l:
            n+=1
            if eligible(r,f,p,w):a.append(w)
            if n==100000:break
        print(f,p,lo,n,len(a),a[:8],a[-1:],round(time.monotonic()-c,3),flush=True)
