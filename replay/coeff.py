"""Rebuild conditional height filters exclusively from the 9 December supplement."""
from pathlib import Path
import sys, json, time, math
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_CEILING
from functools import lru_cache
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'source'))
from src.local import UNIT,hi,lo,primes,R
from src.states import ARCH,CUB,cubic,three_power_states,branches
from src.bounds import SCALE,validate,bound
from src.cubic_joint import local_system,fifth_seed
from src.square_models import score
D=UNIT*SCALE*10**6
def get(s):
    return json.loads((ROOT/'source'/'data'/(s+'.json')).read_text())
def expup(r):
    with localcontext() as c:
        c.prec=80;c.rounding=ROUND_CEILING
        return int((Decimal(r.numerator)/r.denominator).exp().next_plus())
@lru_cache(50000)
def logints(q):
    # this fast enclosure is coarser than the paper's rational log_series
    with localcontext() as c:
        c.prec=45
        x=Decimal(q).ln()
        return int(x.next_minus()*1000000),int(x.next_plus()*1000000)+1
def term(v,q):
    return int(v)*logints(q)[int(v>=0)]
def table(ps,costs,branch,e,s,k,W,tag):
    # coordinate y of t is m*v_q(t); k is a coefficient on the POWER.
    U=bound(ps,costs,[(M,k*V[:,1]*int(q!=2)) for q,(M,V) in zip(ps,branch,strict=True)],W)
    C=math.ceil(sum(F(c)*v/SCALE for c,v in zip(costs,W,strict=True))*D)
    T={}
    for q,(M,V) in zip(ps,branch,strict=True):
        res=k*V[:,1]*int(q!=2)*(UNIT*SCALE)-M@np.array(W,dtype=np.int64)
        ind=V[:,e] if q==2 else V[:,2]
        t={int(i):int(res[ind==i].max()) for i in np.unique(ind)}
        T[q]=t
        if q!=2 and q!=ps[-1]:C+=term(t[0],q)
    if max(T[ps[-1]].values())>0:raise ValueError('tail')
    return dict(e=e,s=s,k=k,c=C,t=T,tail=ps[-1],tag=tag)
def generate45(p):
    fixed=p<17
    A=get('4.3_quartic_quintic')['='+str(p) if fixed else '>=17']
    ps,costs,G,index=three_power_states((4,5,p),fixed)
    full,odd=[validate(ps,costs,[(M,V[:,2]) for M,V in G],j,W) for j,W in enumerate(A['seed'],1)]
    by=dict(zip(ps,G)); ps=primes(521); E=[]
    for q in ps:
        M,V=by.get(q,G[-1]); h=full if q==2 else min(full,odd)
        keep=V[:,2]*int(lo(q)*SCALE)<h*SCALE
        M,V=M[keep],V[keep]
        L=[[score(l,q,int(y+z),2 if (y>0)==(o==0) else 1) for o in (0,1) for l in CUB] for x,y,z in V]
        E.append((np.column_stack((M,np.array(L,dtype=np.int64))),V))
    costs += [6*R(l)*ARCH for o in (0,1) for l in CUB]+[hi(2),hi(2),0,0]
    for e,s,B in branches(ps,E,index):
        for i,(k,W) in enumerate(zip([0,0,1,3],A['joint'][f'{e},{s}'],strict=True)):
            yield table(ps,costs,B,e,s,k,W,'45joint'+str(i))
def generate3(m,p):
    if m==7:
        A=get('6.5_seventh')
        deg=p if p<=22 else 23
        ps,costs,G,index=three_power_states((3,7,deg),p<=22)
        costs += [hi(2),hi(2),0,0]
        for e,s,B in branches(ps,G,index):
            if p<=22:
                W=A['fixed'][str(p)][f'{e},{s},y']
                yield table(ps,costs,B,e,s,0,W,'37odd')
                if p in (11,13):
                    W=A['fixed'][str(p)][f'{e},{s},xy']
                    # multiply weights by 7 so the y target is v_q(y^7)
                    yield table(ps,costs,B,e,s,1,[7*v for v in W],'37product')
            else:
                yield table(ps,costs,B,e,s,0,A['tails']['23'][f'{e},{s}'],'37tail')
    n=min(p,17)
    A=get('6.4_fifth')[str(m)][str(n)]
    lim=(550,550,{11:214,13:195,17:173}[n]) if m==7 else (1670,*fifth_seed(n,n<17,A['seed']))
    ps,costs,E,index=local_system(m,n,n<17,lim)
    for e,s,B in branches(ps,E,index):
        for i,(k,W) in enumerate(zip((0,1,3),A['joint'][f'{e},{s}'],strict=True)):
            yield table(ps,costs,B,e,s,k,W,'3mjoint'+str(i))
def generate34():
    # No caps from Thm 6.1. Either y^4 or z^11 may be even, or neither.
    ps=primes(179);costs=[6*R(l)*ARCH for _ in range(2) for l in CUB]+[F(8360)]
    E=[];data=get('6.3_quartic')
    for q in ps:
        states=[(0,0,0)]+[(0,v,0) for v in range(4,math.floor(4180/lo(q))+1,4)]
        states += [(0,0,v) for v in range(11,math.floor(1665/lo(q))+1,11)]
        V=np.array(states,dtype=np.int64)
        M=[[cubic(l,q,y+z,3 if (y>0)==(o==0) else 1) for o in (0,1) for l in CUB]+[UNIT*(y+z)] for x,y,z in states]
        E.append((np.array(M,dtype=np.int64),V))
    for k,key in enumerate(('z','sum')):
        yield table(ps,costs,E,1,0,k,data['11,1,'+key],'34'+key)
def getrows(f,p):
    obj=json.loads((ROOT/'raw'/f'weights-{f}-{p}.json').read_text())
    for row in obj:
        row['t']={int(q):{int(i):v for i,v in t.items()} for q,t in row['t'].items()}
    return obj
def run(f,p):
    t=time.monotonic(); u=time.process_time()
    rows=list(generate34() if f==34 else generate45(p) if f==45 else generate3(f%10,p))
    (ROOT/'raw'/f'weights-{f}-{p}.json').write_text(json.dumps(rows,separators=(',',':')))
    print(f,p,len(rows),round(time.monotonic()-t,4),round(time.process_time()-u,4),flush=True)
if __name__=='__main__':
    if not __debug__: raise SystemExit('assertions required')
    for arg in sys.argv[1:] or '45-11 45-13 45-17 37-11 37-13 37-17 37-19 37-23 34-11 35-11'.split():run(*map(int,arg.split('-')))
