from pathlib import Path
import ctypes as ct
from jobs import *
import shutil,subprocess,hashlib,random,time
from concurrent.futures import ThreadPoolExecutor
def build():
    path=ROOT/'sieve.cpp'
    output=ROOT/('sieve_'+hashlib.sha256(path.read_bytes()).hexdigest()[:16]+('.dll' if os.name=='nt' else '.so'))
    if not output.exists():
        cc=shutil.which('g++') or shutil.which('clang++') or shutil.which('cl')
        if not cc:raise RuntimeError('C++17 compiler required')
        args=([cc,'/nologo','/std:c++17','/O2','/LD','/EHsc',str(path),'/Fe:'+str(output)] if Path(cc).stem.lower()=='cl'
              else [cc,'-std=c++17','-O3','-shared',*(['-fPIC'] if os.name!='nt' else []),str(path),'-o',str(output)])
        subprocess.run(args,cwd=ROOT,check=True)
    fn=ct.CDLL(str(output)).sieve
    fn.argtypes=[ct.c_int64,ct.c_int,ct.c_int,ct.c_int,ct.POINTER(ct.c_int),ct.POINTER(ct.c_int64),ct.c_int]
    fn.restype=ct.c_int
    return fn
@lru_cache(None)
def moduli(t):
    return ([9,64] if t==3 else [64])+[q for q in range(5,360) if prime(q) and q%t==1][:35]
def data(j,f,p,off,mods=None):
    r,m=divmod(f,10);target,power=(r,m) if j.axis==1 else (m,r)
    a=j.start+j.step*off;d=j.step
    if j.axis==1:a<<=j.b;d<<=j.b
    qs=moduli(target) if mods is None else mods
    return target,power,[(q,pow(j.z,p,q),a%q,d%q) for q in qs]
def survivors(fn,j,f,p,off,n,mods=None,size=128):
    t,g,rules=data(j,f,p,off,mods)
    buf=(ct.c_int64*size)()
    arr=(ct.c_int*(4*len(rules)))(*(v for row in rules for v in row))
    nout=fn(n,t,g,len(rules),arr,buf,size)
    if nout==-1 and n>1:
        a=n//2
        yield from survivors(fn,j,f,p,off,a,mods,size)
        yield from survivors(fn,j,f,p,off+a,n-a,mods,size)
    elif nout<0:raise RuntimeError('invalid CRT input')
    else:
        for i in range(nout):
            if not 0<=buf[i]<n:raise ValueError()
            yield off+buf[i]
def do(fn,j,f,p,off,n):
    if n<1 or off<0 or off+n>j.N:raise ValueError('invalid slice')
    h=[];tested=0
    it=range(off,off+n) if n<=30 else survivors(fn,j,f,p,off,n)
    for i in it:
        tested+=1;h.extend(exact(j,f,p,i))
    return (tested,h)
def test():
    fn=build();rng=random.Random(59529);ncase=0
    for f in [37,45]:
        for axis in [0,1]:
            for i in range(40):
                p=rng.choice([11,13,17]);z=rng.choice([3,19,47,9,22])*(-1 if f==45 and i%2 else 1)
                a=rng.randint(-5000,0) if i%3 else -(1<<95)+17
                j=Job(z,i%10,axis,a,2**(1+i%9),6000,10**80)
                off=rng.randint(0,300);n=rng.randint(200,5400)
                mods=moduli(f//10 if axis else f%10)[:1+i%9]
                t,g,rules=data(j,f,p,off,mods)
                S={q:{pow(u,t,q) for u in range(q)} for q in mods}
                trial=[off+k for k in range(n) if all((b-(x+k*d)**g)%q in S[q] for q,b,x,d in rules)]
                actual=sorted(survivors(fn,j,f,p,off,n,mods,19))
                if trial!=actual:raise ValueError((f,j,p))
                ncase+=1
    h=0
    for f,xy in [(45,[(2,3),(2,-3),(3,-2),(3,2),(3,-4),(5,4)]),(37,[(2,3),(-2,3),(7,-2),(7,2),(9,-2)])]:
        for x,y in xy:
            z=x**(f//10)+y**(f%10)
            if gcd(x,y)!=1 or z<=1 and f==37:continue
            b=(abs(y)&-abs(y)).bit_length()-1
            for ax in [0,1]:
                u=y>>b if ax else x
                for pos in (0,200):
                    j=Job(z,b,ax,u-2*pos,2,201,10000)
                    if [x,y,z] not in do(fn,j,f,1,0,201)[1]:raise ArithmeticError('lost planted hit')
                    h+=1
    print('CRT equality tests',ncase,'positive endpoints',h)
if __name__=='__main__':test()
