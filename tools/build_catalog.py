"""Build a public evidence index from four sibling repository checkouts."""
import argparse,hashlib,html,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAMES=['robotics-simulators','robotics-policies','robotics-worldmodels','robotics-evaluation']
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def url(repo,path='',sha='main'):
 return 'https://github.com/jackhan-amd/'+repo+(('/blob/'+sha+'/'+path) if path else '')
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace-root',type=Path,default=ROOT.parent);a=p.parse_args()
 repos={name:a.workspace_root/name for name in NAMES}
 for name,path in repos.items():
  if not (path/'README.md').is_file():raise SystemExit('Missing checkout: '+name)
 shas={name:subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip() for name,path in repos.items()}
 pol=repos['robotics-policies'];models=load(pol/'configs/models.json')['models'];reviewed=load(pol/'configs/reviewed-smokes.json')['cases']
 for model in models:
  for workflow in ['inference','serving','fine_tuning']:
   result=model['validation'][workflow];case=reviewed[result['configuration']]
   assert result['status']=='SMOKE_PASS' and case['model']==model['id']
   assert (pol/case['adapter']).is_file()
 wm=load(repos['robotics-worldmodels']/'configs/reviewed-results.json')
 ev=load(repos['robotics-evaluation']/'configs/reviewed-smokes.json')['cases']
 for case in ev.values():
  assert case['result']['status']=='SMOKE_PASS'
  hashes=case['adapter_sha256'];hashes={case['adapter']:hashes} if isinstance(hashes,str) else hashes
  for path,expected in hashes.items():assert hashlib.sha256((repos['robotics-evaluation']/path).read_bytes()).hexdigest()==expected
 sim=repos['robotics-simulators'];text=(sim/'README.md').read_text(encoding='utf-8')
 rows=[]
 for line in text.splitlines():
  if line.startswith('| ') and any(unit in line for unit in ['env-steps/s','camera-frames/s','env-advance-calls/s']):
   cells=[x.strip() for x in line.strip('|').split('|')]
   rows.append(dict(zip(['backend','workload','envs','throughput','unit'],cells)))
 assert len(rows)==12
 snapshot={'reviewed_on':'2026-12-23','scope':'Accepted public configurations; repository checks only, no new GPU execution',
  'repositories':{name:{'commit':sha,'url':url(name)} for name,sha in shas.items()},
  'policies':[{'id':m['id'],'name':m['name'],'domain':m['domain'],'recipe':url('robotics-policies',m['recipe'],shas['robotics-policies']),'workflows':{k:v['status'] for k,v in m['validation'].items()},'configurations':{k:v['configuration'] for k,v in m['validation'].items()}} for m in models],
  'simulator_paths':rows,
  'world_models':{name:{'status':row['status'],'scope':row.get('scope','')} for name,row in wm['smokes'].items()},
  'world_model_profiles':{name:{'status':row['status'],'parameters':row['parameters'],'mean_latency_s':row['latency_s']['mean'],'throughput':row['throughput']} for name,row in wm['cases'].items()},
  'feedback':{name:row['result'] for name,row in ev.items()},
  'evidence':{'simulators':url('robotics-simulators','docs/benchmark-parameters.md',shas['robotics-simulators']),'policies':url('robotics-policies','configs/reviewed-smokes.json',shas['robotics-policies']),'worldmodels':url('robotics-worldmodels','configs/reviewed-results.json',shas['robotics-worldmodels']),'evaluation':url('robotics-evaluation','configs/reviewed-smokes.json',shas['robotics-evaluation'])}}
 (ROOT/'data/coverage.json').write_text(json.dumps(snapshot,indent=2)+'\n',encoding='utf-8',newline='\n')
 esc=html.escape
 policy_rows=[]
 for m in snapshot['policies']:
  policy_rows.append(f'<tr data-domain="{m["domain"]}"><th scope="row"><a href="{m["recipe"]}">{esc(m["name"])}</a></th><td>{"Robotics" if m["domain"]=="robotics" else "Driving"}</td><td>Smoke passed</td><td>Smoke passed</td><td>Smoke passed</td></tr>')
 sim_rows=['<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in ['backend','workload','envs','throughput','unit'])+'</tr>' for row in rows]
 source_rows=['<tr><th scope="row"><a href="'+url(name)+'">'+name+'</a></th><td><a href="https://github.com/jackhan-amd/'+name+'/tree/'+sha+'"><code>'+sha[:12]+'</code></a></td></tr>' for name,sha in shas.items()]
 template=(ROOT/'templates/index.html').read_text(encoding='utf-8')
 for key,value in {'POLICY_ROWS':'\n'.join(policy_rows),'SIMULATOR_ROWS':'\n'.join(sim_rows),'SOURCE_ROWS':'\n'.join(source_rows)}.items():template=template.replace('{{'+key+'}}',value)
 assert '{{' not in template
 (ROOT/'index.html').write_text(template,encoding='utf-8',newline='\n')
 print('BUILT: 12 simulator paths; 16 policies with 48 reviewed workflow links; 3 world models / 6 profiles; 3 feedback checks.')
if __name__=='__main__':main()
