"""Check OpenML task scores and run ownership once. Public GET only. No API key or uploads."""
import csv,io,sys,json,time,subprocess,re,datetime
from pathlib import Path
base=Path(__file__).resolve().parent
api='https://www.openml.org/api/v1/json/'
def query(path):
 assert re.fullmatch(r'[a-z0-9_/,]+',path)
 a=subprocess.run(['curl','--silent','--show-error','--compressed','--connect-timeout','15','--max-time','55','--header','Cache-Control: no-cache',api+path],stdout=subprocess.PIPE,check=True)
 d=json.loads(a.stdout)
 if 'error'in d:
  if str(d['error']['code'])=='542':return []
  raise RuntimeError('OpenML response '+str(d['error'].get('code')))
 return d
def status():
 with (base/'records.tsv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f,delimiter='\t'))
 runids=','.join(r['run']for r in rows)
 runs=query('run/list/run/'+runids)['runs']['run']
 assert len(rows)==len(runs)
 for r in rows:
  z=next(x for x in runs if str(x['run_id'])==r['run'])
  assert str(z['task_id'])==r['task']and int(z['uploader'])==60169 and int(z['flow_id'])==int(r['flow'])and not z.get('error_message')
 resp=query('evaluation/list/run/'+runids)
 grades=resp['evaluations']['evaluation']if resp else[]
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 out=csv.writer(sys.stdout,delimiter='\t')
 out.writerow(['utc','task','run','metric','value','status','rank','other_ties','n_graded_runs','source'])
 for r in rows:
  metric=r['metric'];mine=next((float(z['value'])for z in grades if str(z['run_id'])==r['run']and z['function']==metric),None)
  head=[now,r['task'],r['run'],metric]
  if mine is None:
   out.writerow(head+['','public, score pending','','','',r['score_url']]);continue
  time.sleep(.7)
  q='evaluation/list/task/'+r['task']+'/function/'+metric
  listing=query(q)['evaluations']['evaluation']
  if not any(str(z['run_id'])==r['run']for z in listing):
   out.writerow(head+[mine,'scored, list pending','','','',api+q]);continue
  others=[float(z['value'])for z in listing if str(z['run_id'])!=r['run']]
  rank=1+sum((x>mine if metric=='predictive_accuracy'else x<mine)for x in others)
  out.writerow(head+[mine,'scored',rank,others.count(mine),len(listing),api+q])
if __name__=='__main__':
 if not __debug__:raise ValueError('Run without -O')
 status()
