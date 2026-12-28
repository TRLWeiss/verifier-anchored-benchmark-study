"""Offline verification of the bundled guo P59 answer files and their public comparators.
Run this file directly with Python >=3.9. No third-party packages or credentials.
"""
import hashlib,json,re,math
from fractions import Fraction
from pathlib import Path
from decimal import Decimal
root=Path(__file__).resolve().parent
def verify(points,n,d):
 assert len(points)==n and all(len(r)==d for r in points)
 assert all(isinstance(t,str)and re.fullmatch(r'(?:0(?:\.\d{1,9})?|1(?:\.0{1,9})?)',t)for r in points for t in r)
 x=[[Fraction(z)for z in line] for line in points]
 assert all(0<=z<=1 for r in x for z in r)
 # D^2 = 3^-d + E[K(X,Y)] - 2 E[prod ((1-X^2)/2)].
 cross=sum(math.prod(1-max(p,q) for p,q in zip(r,s)) for r in x for s in x)
 moment=sum(math.prod((1-v*v)/2 for v in r) for r in x)
 return Fraction(1,3**d)+cross/(n*n)-2*moment/n
def text(z):
 a,b=z.numerator,z.denominator
 v=math.isqrt(a*10**24//b)
 return Decimal(v+int(v*v*b<a*10**24)).scaleb(-12)
for r in json.loads((root/'evidence.json').read_text()):
 k=r['instance'];m=re.fullmatch(r'p59-d(\d+)-n(\d+)-v1',k);d,n=map(int,m.groups())
 f=root/'answers'/(k+'.json');obj=json.loads(f.read_text());assert list(obj)==['points']
 assert hashlib.sha256(f.read_bytes()).hexdigest()==r['answer_sha256']
 draft=json.loads((root/'drafts'/f.name).read_text())
 assert draft==dict(instanceId=k,answer=obj,publicName='guo',aiUseLevel='ai',primaryModelId='openai/gpt-6.3-astra')
 v=verify(obj['points'],n,d);prior=verify(r['incumbent_at_check']['points'],n,d)
 assert prior==Fraction(int(r['reference_squared_numerator']),int(r['common_denominator']))
 assert v==Fraction(int(r['candidate_squared_numerator']),int(r['common_denominator'])) < prior
 assert text(prior)==Decimal(r['reference_display']) and text(v)==Decimal(r['candidate_display'])
 print(k,'OK',text(prior),'->',text(v),'offline')
