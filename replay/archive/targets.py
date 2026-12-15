"""Upper bounds and integer arithmetic for the finite searches.

The three columns of C after the exponent bound are 1000 times the
constants in Table 1. The recorded intervals are listed in check_records.py.
"""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from math import isqrt
from functools import cache

C={'3-4':(87,251106,219591,216369),'3-5':(264,280260,266740,268570),
   '3-7':(184,213499,194148,172213),'4-5':(73,149730,140550,136670)}

def prime(n):
    return n>=2 and all(n%i for i in range(2,isqrt(n)+1))
def series(u,v):
    # Bound log(u/v) by the atanh series; 1<=u/v<=2.
    t=F(u-v,u+v)
    S=sum(2*t**(2*i+1)/(2*i+1) for i in range(23))
    return S,S+2*t**47/(47*(1-t*t))
@cache
def logpair(n):
    b=n.bit_length()-1
    lo,hi=series(n,1<<b)
    a,c=series(2,1)
    return lo+b*a,hi+b*c
def top(p,milli):
    with localcontext() as ctx:
        ctx.prec=60
        h=int((Decimal(milli)/(1000*p)).exp())
    h-=(h+1)%2
    if not 1000*p*logpair(h)[1] < milli < 1000*p*logpair(h+2)[0]:
        raise ValueError((p,milli,h))
    return h

def root(n,k):
    a,b=0,n+1
    while a+1<b:
        m=(a+b)//2
        if m**k<=n:a=m
        else:b=m
    return a
