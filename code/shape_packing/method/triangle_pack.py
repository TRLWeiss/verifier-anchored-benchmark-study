"""Independent dissections using unit squares, hypotenuse strips and rectangular cuts."""
import functools,math,itertools,csv
from math import sqrt,pi,cos,sin
u=1/sqrt(2)
r=1-u
h=u-r*sqrt(2)
def shift(pts,x,y):return tuple((a+x,b+y,c)for a,b,c in pts)
def turn(pts,x,y,theta):
 c,s=cos(theta),sin(theta)
 return tuple((x+c*a-s*b,y+s*a+c*b,z+theta)for a,b,z in pts)
def band(n):
 # Base alternates between top and bottom, altitude u, horizontal spacing u.
 return tuple(((i+1)*u,u-r if i%2 else r,(pi/4 if i%2 else -3*pi/4))for i in range(n))
def unit():
 return ((r,r,0),(1-r,1-r,pi))
def block():
 return tuple((u+r*sqrt(2)*cos(t*pi/2+pi/2),u+r*sqrt(2)*sin(t*pi/2+pi/2), pi/4+t*pi/2)for t in range(4))
# For a right-isosceles triangle, the vector from the right corner to
# the incenter has length sqrt(2)*r on its angle bisector.
dim=sorted({round(i+j*u,11)for i in range(22)for j in range(30)if i+j*u<20.99})
import bisect
def index(v):return bisect.bisect_right(dim,v+1e-8)-1
@functools.lru_cache(None)
def rec(a,b):
 if a<b:return turn(rec(b,a),dim[a],0,pi/2)
 w,l=dim[a],dim[b];opts=()
 if w<1-1e-8 or l<u-1e-8:return ()
 if w>=1-1e-8 and l>=1-1e-8:opts=unit()
 if w>=2*u-1e-8 and l>=2*u-1e-8:opts=block()
 if w>=2*u-1e-8 and l>=u-1e-8:
  M=int((w+1e-8)/u)-1
  if M>len(opts):opts=band(M)
 limit=math.floor(2*w*l+1e-7)
 for j,t in enumerate(dim[1:],1):
  if len(opts)==limit:break
  if 2*t>w+1e-8:break
  x=rec(j,b);y=rec(index(w-t),b)
  if len(x)+len(y)>len(opts):opts=x+shift(y,t,0)
  if 2*t<=l+1e-8:
   x=rec(a,j);y=rec(a,index(l-t))
   if len(x)+len(y)>len(opts):opts=x+shift(y,0,t)
 return opts
def rect(x,y):return rec(index(x),index(y))
def layout(t,z):
 if t=='4':return turn(shift(rect(z,z),-z/2,-z/2),0,0,pi/4)
 if t=='L':return shift(rect(2*z,z)+shift(rect(z,z),0,z),-5*z/6,-5*z/6)
 if t=='DOMINO':return shift(rect(2*z,z),-z,-z/2)
 raise ValueError(t)
def doc(t,z,sol):
 f=1+1.7e-10
 return dict(N=len(sol),inner_token='TAN',container_token=t,S=(z*u if t=='4'else z)*f,final_metric=z*f,values=[v for x,y,a in sol for v in (x*f,y*f,math.remainder(a,2*pi))])
