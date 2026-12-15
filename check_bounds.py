"""Check the comparisons in Section 2 using rational logarithm intervals.

Run python check_bounds.py for a read-only check. Add --csv to print the CSV
instead. The only inputs to the mathematics are the stated theorems.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import cache
from math import isqrt
import csv
import sys
import io
from pathlib import Path

# Order: largest n, 1000 times C in the three columns of Table 1.
UPPER = {(3,4): (87,251106,219591,216369), (3,5): (264,280260,266740,268570),
         (3,7): (184,213499,194148,172213), (4,5): (73,149730,140550,136670)}
B37 = dict(zip((23,29,31,37,41,43,47,53,59,61,67),
               (1785,379,257,105,65,53,39,25,17,15,13), strict=True))
TAILS = {11:(5001,815713),13:(1001,49589),17:(227,3099),19:(227,1329),23:(227,379)}

def require(test, detail):
    if not test:
        raise ValueError(detail)

@cache
def series(v):
    require(1 <= v <= 2, v)
    t = (v-1)/(v+1)
    value = 2*sum(t**(2*i+1)/(2*i+1) for i in range(23))
    return value, value + 2*t**47/(47*(1-t*t))

@cache
def logpair(n):
    require(n >= 1, n)
    h = n.bit_length()-1
    a,b = series(Q(n, 1 << h))
    c,d = series(Q(2))
    return a+h*c,b+h*d

def upper(p, milli):
    # Decimal only suggests a candidate. Both inequalities are certified over Q.
    with localcontext() as ctx:
        ctx.prec = 60
        m = int((Decimal(milli)/(1000*p)).exp())
    m -= (m+1)%2
    require(1000*p*logpair(m)[1] < milli < 1000*p*logpair(m+2)[0], (p,m))
    return m

def lower(r,s,p):
    # The least odd integer allowed by the selected lower bound.
    if (r,s)==(3,4):
        return 10**10+1, 'L Thm 3.4 (uniform part)'
    if (r,s)==(3,5):
        require(p <= 263, p)
        return 2*10**12+1, 'L Thm 5.14'
    if (r,s)==(3,7):
        if p >= 71:
            return None, 'L Thm 6.9 and U Thm 6.1 force p <= 69'
        if p <= 19:
            return (10**10 if p in (11,13) else 10**6)+1, 'L Thm 6.9'
        return B37[p]+2,'L Prop 6.10'
    if p==11:
        return 5001, 'L Thm 7.12'
    return (1001 if p==13 else 227),'L Thm 7.10'

def comparison():
    out=io.StringIO()
    rows=csv.writer(out, lineterminator='\n')
    rows.writerow(('r','s','p','C','upper_odd','least_odd_by_bound','basis',
                   'outcome','count_by_comparison','searched_low','searched_high'))
    n=need=checked=0
    found={}
    for (r,s),(cap,*cs) in UPPER.items():
        for p in range(11,cap+1):
            if any(p%i==0 for i in range(2,isqrt(p)+1)):
                continue
            n+=1
            c=cs[0 if p==11 else 1 if p==13 else 2]
            h=upper(p,c)
            l,basis=lower(r,s,p)
            if (r,s)==(3,7) and p in B37:
                require(h==B37[p],(p,h))
            size=0
            first=last=''
            if l is None:
                result='valuation contradiction'
            elif l>h:
                result='bounds incompatible'
            else:
                require((r,s)==(4,5),(r,s,p))
                found[p]=(l,h)
                result='use search record'
                size=(h-l)//2+1
                need+=size
                first=701 if p==13 else l
                last=h
                checked+=(last-first)//2+1
            rows.writerow((r,s,p,f'{c//1000}.{c%1000:03d}',h,l,basis,result,size,first,last))
    require(found==TAILS,found)
    require((n,need,checked)==(126,431718,431868),(n,need,checked))
    require(upper(19,109000)==309,'additional bound at p=23')
    return out.getvalue()

if __name__=='__main__':
    table=comparison()
    if sys.argv[1:]==['--csv']:
        sys.stdout.write(table)
    elif len(sys.argv)==1:
        require(table==Path(__file__).with_name('prime_comparison.csv').read_text(encoding='utf8'),
                'prime_comparison.csv differs')
        print('126 prime cases. The bounds and local restrictions exclude 121. The other five use completed searches.')
        print('5 intervals. 431718 odd-part pairs by comparison; 431868 in the five recorded ranges.')
        print('This step checks the comparison arithmetic. Use run.py records to check the five completed intervals.')
    else:
        sys.exit('usage: python check_bounds.py [--csv]')
