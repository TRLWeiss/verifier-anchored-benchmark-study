"""Build the C++17 solver in a private temporary directory, run each seeded search and check its final certificate."""
from pathlib import Path
import json,hashlib,subprocess,tempfile,sys,concurrent.futures
from grid import Decimal,Q,improve,local,fmt,score,display
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=Path(__file__).resolve().parent
evidence=json.loads((base/'evidence.json').read_bytes())
def replay(r,exe):
    key=r['instance'];raw=None
    print(key,'starting',flush=True)
    for step in r['steps']:
        ignored,n,d,seed,start,out,it,flag=step['cli']
        assert int(it)<0 and step['cpp_sha256']==sha(base/'star_search.cpp')
        assert (start=='-')==(raw is None)
        if raw is not None:assert raw.name==Path(start).name and sha(raw)==step['start_sha256']
        path=exe.parent/Path(out).name
        subprocess.run([str(exe),n,d,seed,str(raw)if raw else '-',str(path),it,flag],check=True,stdout=subprocess.DEVNULL)
        assert sha(path)==step['solution_sha256'],(key,'Mismatch at search stage. Results may vary with CPU or compiler.')
        raw=path
    x=[[int((Decimal(a)*Q).to_integral_value())for a in s.split()]for s in raw.read_text().splitlines()]
    z,t=improve(x,200)
    while t<800:
        a=local(z)
        if a is None:break
        z,m=improve(a,100);t+=m+2
    assert t==r['grid_moves']
    result={'points':[[fmt(v)for v in row]for row in z]}
    assert result==json.loads((base/'answers'/(key+'.json')).read_bytes())
    assert display(score(z))==Decimal(r['candidate_display'])
    print(key,'PASS',r['candidate_display'],t,'refinement moves',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not use -O')
    todo=[r for r in evidence if not sys.argv[1:] or r['instance']in sys.argv[1:]]
    assert todo
    with tempfile.TemporaryDirectory()as t:
        exe=Path(t)/'search'
        subprocess.run(['clang++','-O3','-mcpu=native','-std=c++17',str(base/'star_search.cpp'),'-o',str(exe)],check=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
            jobs=[pool.submit(replay,r,exe)for r in todo]
            for job in jobs:job.result()
