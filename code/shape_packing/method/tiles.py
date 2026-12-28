"""Construct integral L-triomino tilings, then convert to the official centroid convention."""
import math, functools, json
from pathlib import Path
MISSING=((1,1),(0,1),(0,0),(1,0))
def cells(x,y,q):
 return {(x+i,y+j) for i in range(2) for j in range(2) if (i,j)!=MISSING[q]}
def region(n):
 return {(x,y) for x in range(2*n) for y in range(2*n) if min(x,y)<n}
def exact(n):
 # Embed an n-th order L into a 2n x 2n grid, use bit masks for covered cells.
 points=sorted(region(n),key=lambda z:(z[1],z[0]))
 ids={v:k for k,v in enumerate(points)}
 cover=[[] for _ in points]
 for x,y in points:
  for q in (0,1,3,2):
   s=cells(x,y,q)
   if s<=ids.keys():
    mask=sum(1<<ids[z] for z in s)
    for z in s:cover[ids[z]].append((mask,(x,y,q)))
 @functools.lru_cache(None)
 def search(free):
  if not free:return ()
  t=free
  shortest=None
  while t:
   b=t&-t;t-=b
   fit=[(m,row) for m,row in cover[b.bit_length()-1] if m&free==m]
   if not fit:return None
   if shortest is None or len(fit)<len(shortest):shortest=fit
   if len(fit)==1:break
  for mask,row in shortest:
   path=search(free^mask)
   if path is not None:return (row,)+path
  return None
 sol=search((1<<len(points))-1)
 assert sol and len(sol)==n*n
 return list(sol)
def build(n):
 ls=exact(n)
 u=set()
 for p in ls:
  assert not u & cells(*p)
  u |= cells(*p)
 assert u==region(n)
 return ls
def to_json(n,ls):
 # Expand every center and the container by a common factor, to avoid rounding
 # through a contacting edge. The tiles have unit length in the export, unchanged.
 dilation=1+2e-11
 v=[]
 for x,y,q in ls:
  i,j=MISSING[q]
  v.extend([(6*x+7-2*i-5*n)*dilation/6,(6*y+7-2*j-5*n)*dilation/6,(0,1,2,-1)[q]*math.pi/2])
 return {'N':len(ls),'inner_token':'L','container_token':'L','S':n*dilation,'final_metric':n*dilation,'values':v}
