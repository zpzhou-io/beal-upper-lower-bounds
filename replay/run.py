"""Budget-only incremental scanner. Never uses a lower-bound checker."""
from engine import *
from concurrent.futures import wait,FIRST_COMPLETED
from datetime import datetime,timezone
import argparse,platform,sys,socket
import numpy
from contextlib import contextmanager
from collections import deque
CHUNK=1<<36
def digest(f,p):
    h=hashlib.sha256()
    files=[ROOT/x for x in ('jobs.py','engine.py','sieve.cpp','ranges.py','screen.py','coeff.py','archive/targets.py','run.py',f'raw/weights-{f}-{chosen(f,p)}.json')]
    for path in files:h.update(path.read_bytes())
    return h.hexdigest()
@contextmanager
def locking(file):
    import os
    with open(str(file)+'.lock','a+b') as h:
        h.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(h.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(h,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
def store(path,obj):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf8') as f:
        json.dump(obj,f,ensure_ascii=False,separators=(',',':'));f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def closed(st):
    lo=st['next_w']+2;upper=st['upper'];out=[]
    holes=sorted({int(w) for w in st['open']}|{h['w'] for h in st['hits']})
    for w in holes:
        if w<lo or w>upper:raise ValueError('invalid pending base')
        if w>lo:out.append([lo,w-2])
        lo=w+2
    if lo<=upper:out.append([lo,upper])
    return max(holes+[st['next_w'],0]),out
def merge(d,l,h):
    if h<l:raise ValueError('bad interval')
    a=d['done'];a.append([l,h]);a.sort()
    result=[]
    for s,e in a:
        if result and result[-1][1]>=s:raise ValueError('overlap')
        if result and result[-1][1]+1==s:result[-1][1]=e
        else:result.append([s,e])
    d['done']=result
    d['next_offset']=0 if result[0][0] else result[0][1]+1
def pending(d):
    start=0;N=d['job'][5]
    for a,b in d['done']+[[N,N]]:
        if not start<=a<=b<=N:raise ValueError('bad checkpoint')
        while start<a:
            n=min(a-start,CHUNK)
            yield start,n
            start+=n
        start=b+1
def tasks(w,ds):
    for i,d in enumerate(ds):
        for off,n in pending(d):yield w,i,Job(*d['job']),off,n
def submitwork(fn,p,f,batch):
    return [do(fn,j,f,p,off,n) for w,i,j,off,n in batch]
def new(f,p,key):
    h=U(f,p)[1]
    return dict(version='Dec09-specialized-v1',f=f,p=p,key=key,upper=h,next_w=h,
        definition='All odd w in [1,U], signed z. 37 uses simultaneous negation. 45 uses both signs and positive x. Bases have absolute value >=2.',
        H=h,closed_odd_inclusive=[],open={},hits=[],inner_done=0,exact_tests=0,completed_with_jobs=0,
        wall=0,cpu=0,budgets={},runs=[],costliest_w=[],total_jobs=0)
def validate(st):
    if st['key']!=digest(st['f'],st['p']):raise ValueError('different program or heights: use a different --out')
    if (st['H'],st['closed_odd_inclusive'])!=closed(st):raise ValueError('bad coverage')
    if st['upper']!=U(st['f'],st['p'])[1] or st['next_w']%2!=1:raise ValueError('bad upper')
    for w,ds in st['open'].items():
        js=prepare(st['f'],st['p'],int(w))
        if js!=[Job(*d['job']) for d in ds]:raise ValueError('job definition changed')
        for d in ds:
            n=d['job'][5]
            if d['done'] and d['done'][-1][1]>=n:raise ValueError('outside job')
            if next(pending(d),(n,0))[0]!=d['next_offset']:raise ValueError('bad offset')
def run(f,p,path,a):
    if not prime(p) or not 11<=p<=C[SIG[f]][0] or f not in (37,45):raise ValueError('outside scanner domain')
    st=json.loads(path.read_text(encoding='utf8')) if path.exists() else new(f,p,digest(f,p))
    validate(st)
    start=time.perf_counter();cpu=time.process_time();W=st['wall'];P=st['cpu']
    cutoff=start+a.seconds if a.seconds else math.inf
    low=max(1,a.first|1)
    if a.status or st['H']<low:
        print(f,p,st['H'],st['wall'],st['closed_odd_inclusive']);return
    rec=dict(utc=datetime.now(timezone.utc).isoformat(),platform=platform.platform(),arch=platform.machine(),
             python=sys.version.split()[0],numpy=numpy.__version__,workers=a.workers,first=low,seconds=a.seconds,argv=sys.argv[1:])
    st['runs'].append(rec)
    fn=build();rows=rows_for(f,p);last=start
    def save(final=False):
        nonlocal last
        now=time.perf_counter()
        st['wall']=W+now-start;st['cpu']=P+time.process_time()-cpu
        st['H'],st['closed_odd_inclusive']=closed(st)
        rec.update(wall=st['wall']-W,cpu=st['cpu']-P,H=st['H'],final=final)
        store(path,st)
        if final or now-last>10:
            print('f',f,'p',p,'wall',round(st['wall'],2),'cpu',round(st['cpu'],2),'H',st['H'],'jobs',st['total_jobs'],'open',len(st['open']),'hits',len(st['hits']),flush=True)
        last=now
    def before(t):
        # snapshot before committing an event beyond the time horizon
        for b in (60,600,3600):
            if str(b) not in st['budgets'] and W+t-start>=b:
                H,done=closed(st)
                st['budgets'][str(b)]={'H':H,'closed_odd_inclusive':done,'inner_done':st['inner_done'],
                    'hits':st['hits'][:],'pending':json.loads(json.dumps(st['open'])),'next_w':st['next_w'],'status':'observed, commits only'}
    def generate():
        for ws in sorted(list(st['open']),key=int,reverse=True):
            if int(ws)>=low:
                snap=json.loads(json.dumps(st['open'][ws]))
                yield from tasks(int(ws),snap)
        if st['next_w']<low:return
        # Advance across skipped integer intervals only once the generator has screened them.
        seq=superlist(f,p,low,st['next_w'],rows)
        for w in seq:
            before(time.perf_counter())
            st['next_w']=w
            if time.perf_counter()>=cutoff:return
            js=prepare(f,p,w)
            before(time.perf_counter())
            st['next_w']=w-2
            if not js:
                if time.perf_counter()-last>1 or time.perf_counter()>=cutoff:yield None
                continue
            st['total_jobs']+=len(js)
            ds=[dict(job=list(j),done=[],next_offset=0) for j in js]
            st['open'][str(w)]=ds
            cost=sum(j.N for j in js)
            st['costliest_w']=sorted(st['costliest_w']+[[cost,w,len(js)]],reverse=True)[:8]
            yield from tasks(w,[dict(job=d['job'],done=[]) for d in ds])
        before(time.perf_counter())
        st['next_w']=low-2
    def commit(fut,batch):
        results=fut.result()
        before(time.perf_counter())
        for (w,i,j,off,n),(tested,hits) in zip(batch,results,strict=True):
            ds=st['open'][str(w)];d=ds[i]
            merge(d,off,off+n-1)
            st['exact_tests']+=tested;st['inner_done']+=n
            if hits:st['hits'].append(dict(w=w,index=i,solutions=hits))
            if all(d['next_offset']==d['job'][5] for d in ds):
                del st['open'][str(w)];st['completed_with_jobs']+=1
    work=generate();ops={};exhausted=False
    try:
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            while True:
                while not exhausted and time.perf_counter()<cutoff and len(ops)<a.workers*2:
                    batch=[];size=0
                    while size<500000000 and len(batch)<64:
                        item=next(work,False)
                        if item is False:exhausted=True;break
                        if item==None:break
                        batch.append(item);size+=item[-1]
                        if time.perf_counter()>=cutoff:break
                    if batch:ops[pool.submit(submitwork,fn,p,f,batch)]=batch
                    if ops and (not batch or len(ops)>=a.workers):break
                    if time.perf_counter()-last>3:save()
                if not ops:
                    if exhausted or time.perf_counter()>=cutoff:break
                    continue
                done,_=wait(ops,timeout=1,return_when=FIRST_COMPLETED)
                for x in done:commit(x,ops.pop(x))
                if time.perf_counter()-last>3:save()
        before(time.perf_counter());save(True)
    except (KeyboardInterrupt,Exception):
        save(False);raise
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sig',type=int,required=True,choices=[37,45]);ap.add_argument('--p',type=int,nargs='+',required=True)
    ap.add_argument('--workers',type=int,default=24);ap.add_argument('--seconds',type=float,default=60)
    ap.add_argument('--first',type=int,default=1);ap.add_argument('--out',type=Path,default=ROOT/'states')
    ap.add_argument('--status',action='store_true');a=ap.parse_args()
    if a.seconds<0 or not math.isfinite(a.seconds) or a.workers<1 or a.first<1:ap.error('invalid arguments')
    a.out.mkdir(exist_ok=True,parents=True)
    for p in a.p:
        path=a.out/f'{a.sig}-{p}.json'
        with locking(path):run(a.sig,p,path,a)
if __name__=='__main__':main()
