"""refit frames against an interpolated guide between trusted anchors (strong prior) – for frames hidden by effects"""
from track import *; import multiprocessing as mp
def lerp(a,b,t): return F.retract(a,t*F.diff(b,a))
def job(a):
    i,g,wt=a; q,c=fitframe([g],load(i),wt=wt); return i,q,c
def guide(A,frames,shape=None):
    """A {frame:pose}; shape optional {frame: fraction between its anchors}"""
    k=sorted(A); out={}
    for i in frames:
        if i in A: out[i]=A[i]; continue
        a=max(x for x in k if x<i); b=min(x for x in k if x>i); t=(i-a)/(b-a) if not shape or i not in shape else shape[i]; out[i]=lerp(A[a],A[b],t)
    return out
