"""Recompute all placements from counts and family names, with no seed coordinates or web access."""
import sys,json,math,functools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / 'third_party' / 'shape-packing-verifier'))
from verify_exact import verify_exact_payload
import tiles
import triangle_pack as tri
@functools.lru_cache(None)
def big(side):return tiles.build(side)
@functools.lru_cache(None)
def triangles(t):
    results={}
    scale=1 if t=='4' else 2
    for z in sorted(set(tri.dim+[x/scale for x in tri.dim])):
        if z>10:break
        sol=tri.layout(t,z)
        for n in range(26,min(100,len(sol))+1):
            if n not in results:results[n]=tri.doc(t,z,sol[:n])
        if len(sol)>=100:break
    return results
def solve(k):
    s,inner,sep,outer=k.split('_');n=int(s)
    assert sep=='in'
    if inner=='L' and outer=='L':
        a=math.ceil(math.sqrt(n));ls=big(a)
        if n!=a*a:
            ls=sorted(ls,key=lambda v:(min(v[0]+v[1],abs(v[0]-(2*a-2))+v[1],abs(v[1]-(2*a-2))+v[0]),v))[:n]
        return tiles.to_json(a,ls)
    if inner=='TAN':return triangles(outer)[n]
    raise ValueError(k)
def verify_one(key):
    fresh = solve(key)
    saved = json.loads((ROOT / 'inputs' / (key + '.json')).read_bytes())
    if saved['problem_id'] != key or any(saved[k] != v for k, v in fresh.items()):
        raise ValueError(f'{key}: regenerated geometry differs from the submitted input')
    result = verify_exact_payload(saved)
    # The upstream CLI exit code alone only requires the Decimal check.
    if not (result.valid_mp60 and result.valid_rational):
        raise ValueError(f'{key}: {result.mp60_errors} {result.rational_errors}')
    if abs(result.calc_metric - saved['final_metric']) > 1e-10:
        raise ValueError(f'{key}: metric differs')
    return result.calc_metric


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Run without -O')
    available = {p.stem for p in (ROOT / 'inputs').glob('*.json')}
    if len(available) != 217:
        raise ValueError(f'Expected 217 records, got {len(available)}')
    cases = sys.argv[1:] or sorted(available)
    if not set(cases) <= available:
        raise ValueError('Unknown packing instance')
    for key in cases:
        print(key, verify_one(key), 'regenerated, mp60 + rational OK', flush=True)
    print(f'Checked {len(cases)} instances.')
