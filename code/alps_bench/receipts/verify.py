"""Recheck the archived public ALPS-Bench Test leaderboard without credentials or network."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path

folder = Path(__file__).resolve().parent

def read(name):
    return json.loads((folder/name).read_text(encoding="utf-8"))

def require(condition, label):
    if not condition:
        raise ValueError(label)

def verify():
    page = read('alps-public-after-publish.json')
    old = read('alps-public-before-publish.json')
    snapshot = read('alps-public-leaderboard-20763.json')
    require(page['anon'] and old['anon'], 'Public view')
    require(page['page']==old['page']=='https://www.codabench.org/competitions/18592/#/results-tab','Competition URL')
    require(len(old['rows'])==1 and old['rows'][0]['cells'][3]=='1046763','Pre-publication snapshot')
    require(old['read'] < page['read'], 'Snapshot order')
    rows = snapshot['submissions']
    require(page['summary']=='2 total' and len(rows)==len(page['rows'])==2, 'Public entry count')
    require(len({s['owner'] for s in rows})==2, 'Distinct accounts')
    scores = {}
    for sub in rows:
        require((sub['leaderboard_id'],sub['task'])==(20763,37063), 'Leaderboard or task')
        require([x['column_key'] for x in sub['scores'] if x['is_primary']]==['agg'], 'Primary metric')
        scores[sub['id']] = {x['column_key']:Decimal(x['score']) for x in sub['scores']}
    ordered=sorted(rows, key=lambda s:scores[s['id']]['agg'], reverse=True)
    for position, (sub, ui) in enumerate(zip(ordered, page['rows']), 1):
        cells=ui['cells']
        require(str(position)==cells[0] and sub['display_name']==cells[1], 'Public rank or display name')
        require(sub['id']==int(cells[3]) and sub['slug_url']==ui['profile'], 'Identity match')
        facts=sub['fact_sheet_answers']
        require(cells[7]==facts['method_name'] and cells[8]==facts['trained_on_alps'], 'Method')
        require([scores[sub['id']][k] for k in ('cs','re','agg')]==list(map(Decimal,cells[-3:])), 'Scores')
    one,two=ordered
    require(one['owner']=='guo2026' and one['display_name']=='guo' and one['id']==1169501,'Account or ID')
    require(one['organization'] is None and one['slug_url']=='/user/guo2026/', 'Individual profile')
    require(two['id']==1046763 and two['fact_sheet_answers']['method_name']=='CANDO', 'Comparison method')
    require(old['rows'][0]['cells'][1:]==page['rows'][1]['cells'][1:],'Previous score unchanged')
    delta={k:scores[one['id']][k]-scores[two['id']][k] for k in ('agg','cs','re')}
    require(delta['agg']>0,'Tie or lower rank')
    print('Codabench ALPS-Bench Test, public capture', page['read'])
    for s in ordered:
        v=scores[s['id']]
        print(f"{s['id']} {s['display_name']}   AGG {v['agg']:.3f}   CS {v['cs']:.3f}   RE {v['re']:.3f}")
    print('guo 1/2, sole leader.', ' '.join(f'{k.upper()} {d:+.3f}' for k,d in delta.items()))
    hashes = folder/'SHA256SUMS'
    if hashes.is_file():
        for line in hashes.read_text().splitlines():
            h,n = line.split('  ',1)
            require(Path(n).name==n and hashlib.sha256((folder/n).read_bytes()).hexdigest()==h, 'Checksum '+n)
        print('SHA256SUMS OK')

if __name__=='__main__':
    verify()
