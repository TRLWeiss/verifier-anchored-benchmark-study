"""Audit and improve the squared L2-star discrepancy by exact integer arithmetic."""

from math import prod,isqrt
from fractions import Fraction
from decimal import Decimal,localcontext
from copy import deepcopy
import csv
Q=10**9
def fmt(z):return str(z//Q)+'.'+str(z%Q).zfill(9)
def to_instance(obj):
 x=[]
 for r in obj['points']:
  row=[]
  for v in r:
   z=Fraction(v)*Q
   assert z.denominator==1 and 0<=z<=Q
   row.append(int(z))
  x.append(row)
 n,d=len(x),len(x[0]);assert all(len(z)==d for z in x)
 return x
def score(x):
 n,d=len(x),len(x[0])
 w=2**(d-1);t=3**d
 A=sum(prod(Q*Q-z*z for z in row) for row in x)
 B=sum(prod(Q-max(v,z)for v,z in zip(row,col))for row in x for col in x)
 numer=w*n*n*Q**(2*d)-t*n*A+t*w*Q**d*B
 return numer,w*t*n*n*Q**(2*d)
def display(v):
 a,b=v;lo=isqrt((a*10**24)//b)
 return Decimal(lo+int(lo*lo*b<a*10**24)).scaleb(-12)
def real(v):
 with localcontext()as ctx:
  ctx.prec=40
  return (Decimal(v[0])/Decimal(v[1])).sqrt()
def sweep(x,order):
 n,d=len(x),len(x[0])
 w=2**(d-1)*Q**d
 changed=0
 for j in order:
  idx=sorted(range(n),key=lambda i:x[i][j])
  rowids=[k for k in range(d)if k!=j]
  for p,i in enumerate(idx):
   r=x[i]
   a=n*prod(Q*Q-r[k]*r[k]for k in rowids)
   if not a:continue
   b=w*(prod(Q-r[k]for k in rowids)+2*sum(prod(Q-max(r[k],x[h][k]) for k in rowids) for h in idx[:p]))
   z=min(Q,(b+a)//(2*a))
   if (z-r[j])*(a*(z+r[j])-b)<0:
    r[j]=z;changed+=1
 return changed
def improve(start,limit=200):
 x=deepcopy(start);d=len(x[0]);moves=0
 for it in range(limit):
  ch=sweep(x,range(d))
  moves+=ch
  if not ch:break
 assert score(x)[0]<=score(start)[0]
 return x,moves

from itertools import combinations
def local(x):
 n=len(x);d=len(x[0]);w=2**(d-1)*Q**d
 # No order changes in a 1-step open box, across these published instances.
 if not all(1<z<Q-1 for r in x for z in r):return None
 if not all(min(abs(a-b)for a,b in combinations(row,2))>3 for row in zip(*x)):return None
 A=[n*prod(Q*Q-z*z for z in row) for row in x]
 B=[[w*prod(Q-max(v,z) for v,z in zip(row,col)) for col in x]for row in x]
 terms=[]
 for i in range(n):
  for k in range(d):
   z=x[i][k]
   a=A[i]//(Q*Q-z*z)
   b=(B[i][i]+2*sum(B[i][j]for j in range(n)if x[j][k]<z))//(Q-z)
   for sign in [-1,1]:
    delta=a*(2*z*sign+1)-b*sign
    assert delta>=0,(i,k,z,a,b)
    terms.append((delta,i,k,sign))
 best=0;sol=None
 for (d1,i,k,s),(d2,j,l,t)in combinations(terms,2):
  if k==l:continue
  a=x[i][k];b=x[j][l]
  if i==j:
   cross=-(2*a*s+1)*(2*b*t+1)*(A[i]//((Q*Q-a*a)*(Q*Q-b*b)))
   cross+=(s*t)*(B[i][i]+2*sum(B[i][r]for r in range(n)if x[r][k]<a and x[r][l]<b))//((Q-a)*(Q-b))
  elif x[j][k]<a and x[i][l]<b:
   cross=2*s*t*B[i][j]//((Q-a)*(Q-b))
  else:continue
  change=d1+d2+cross
  if change<best:best=change;sol=(i,k,s,j,l,t)
 if sol is None:return None
 p=deepcopy(x)
 i,k,s,j,l,t=sol;p[i][k]+=s;p[j][l]+=t
 assert score(p)[0]-score(x)[0]==best*3**d
 return p
