"""Build the public capability catalog from current component checkouts."""
import argparse,hashlib,html,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAMES=['physical-ai-simulators','physical-ai-policies','physical-ai-worldmodels','physical-ai-evaluation']
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def url(repo,path=''):return 'https://github.com/jackhan-amd/'+repo+('/blob/main/'+path if path else '')
def rocm(case):
 sw=case.get('software',{});value=sw.get('rocm_version')
 if value:return value
 match=re.search(r'rocm([0-9.]+)',sw.get('torch',''))
 return match[1] if match else 'See environment lock'
def mark(passed):return '<span class="result-mark" aria-label="'+('Verified' if passed else 'Not verified')+'">'+('O' if passed else 'X')+'</span>'
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace-root',type=Path,default=ROOT.parent);a=p.parse_args()
 repos={name:next((p for p in [a.workspace_root/name,a.workspace_root/name.replace('physical-ai-','robotics-',1)] if p.is_dir()),a.workspace_root/name) for name in NAMES}
 pol=repos['physical-ai-policies'];models=load(pol/'configs/models.json')['models'];cases=load(pol/'configs/reviewed-smokes.json')['cases']
 records=[];rows=[]
 for model in models:
  states=model['validation'];execution=all(states[k]['status']=='SMOKE_PASS' for k in ['inference','serving']);adapt=states['fine_tuning']['status']=='SMOKE_PASS'
  for k in ['inference','serving','fine_tuning']:assert cases[states[k]['configuration']]['model']==model['id']
  inf=rocm(cases[states['inference']['configuration']]);ft=rocm(cases[states['fine_tuning']['configuration']]);runtime=inf if inf==ft else inf+' execution / '+ft+' fine-tuning'
  entry={'id':model['id'],'name':model['name'],'domain':model['domain'],'execution':execution,'finetuning':adapt,'target_gpu':'MI300X (gfx942)','rocm':runtime,'recipe':url('physical-ai-policies',model['recipe'])};records.append(entry)
  evidence={
   'alpamayo-2-edge':('physical-ai-policies','recipes/driving/alpamayo-2-edge/evidence/recorded-input.png','Recorded input'),
   'alpamayo-1.5':('physical-ai-policies','recipes/driving/alpamayo-1.5/evidence/recorded-input.png','Recorded input'),
   'alpamayo-2-super':('physical-ai-policies','recipes/driving/alpamayo-2-super/evidence/recorded-input.png','Recorded input'),
   'openvla':('physical-ai-evaluation','assets/openvla-libero-end.png','Feedback image'),
   'pi05':('physical-ai-evaluation','assets/pi05-libero-end.png','Feedback image')}.get(model['id'])
  image=('<a href="'+url(evidence[0],evidence[1])+'">'+evidence[2]+'</a>') if evidence else 'Not captured'
  if evidence:entry['image']={'url':url(evidence[0],evidence[1]),'kind':evidence[2]}
  rows.append('<tr data-domain="'+model['domain']+'"><th scope="row"><a href="'+entry['recipe']+'">'+html.escape(model['name'])+'</a>'+('<br><span class="model-image">'+image+'</span>' if evidence else '')+'</th><td>'+('Robotics' if model['domain']=='robotics' else 'Driving')+'</td><td>'+mark(execution)+'</td><td>'+mark(adapt)+'</td><td>MI300X (gfx942)</td><td>'+html.escape(runtime)+'</td></tr>')
 simtext=(repos['physical-ai-simulators']/'README.md').read_text(encoding='utf-8');sim=[]
 for line in simtext.splitlines():
  if line.startswith('| ') and any(unit in line for unit in ['env-steps/s','camera-frames/s','env-advance-calls/s']):
   cells=[x.strip() for x in line.strip('|').split('|')];sim.append({'component':cells[0],'example':cells[1],'execution':True})
 assert len(sim)==12
 wm=load(repos['physical-ai-worldmodels']/'configs/reviewed-results.json');feedback=load(repos['physical-ai-evaluation']/'configs/reviewed-smokes.json')['cases']
 for entry in feedback.values():
  hashes=entry['adapter_sha256'];hashes={entry['adapter']:hashes} if isinstance(hashes,str) else hashes
  for path,expected in hashes.items():assert hashlib.sha256((repos['physical-ai-evaluation']/path).read_bytes()).hexdigest()==expected
 public={'target_platform':'MI300X (gfx942)','repositories':{name:{'url':url(name)} for name in NAMES},'policies':records,'simulator_paths':sim,'world_models':[{'id':k,'execution':v['status'] in ['PASS','MODEL_ONLY_PASS'],'rocm':'7.2','recipe':url('physical-ai-worldmodels','recipes/driving/'+k+'/README.md')} for k,v in wm['smokes'].items()],'feedback':{name:{'execution':r['result']['status']=='SMOKE_PASS','category':r['result']['category'],'recipe':url('physical-ai-evaluation','recipes/'+('driving/mile-rssm' if name=='mile-rssm' else 'robotics/'+name)+'/README.md')} for name,r in feedback.items()}}
 (ROOT/'data/coverage.json').write_text(json.dumps(public,indent=2)+'\n',encoding='utf-8',newline='\n')
 template=(ROOT/'templates/index.html').read_text(encoding='utf-8')
 simrows=['<tr><th scope="row">'+html.escape(row['component'])+'</th><td>'+html.escape(row['example'])+'</td><td>'+mark(row['execution'])+'</td></tr>' for row in sim]
 worldrows=['<tr><th scope="row"><a href="'+row['recipe']+'">'+{'vista':'Vista','cosmos':'Cosmos Predict2.5 Auto Multiview','mile':'MILE'}[row['id']]+'</a></th><td>'+mark(row['execution'])+'</td><td>MI300X (gfx942)</td><td>'+row['rocm']+'</td><td><a href="'+url('physical-ai-worldmodels','assets/screenshots/'+{'vista':'vista-frame-12.png','cosmos':'cosmos-frame-12.png','mile':'mile-bev-00.png'}[row['id']])+'">View output</a></td></tr>' for row in public['world_models']]
 for key,value in {'POLICY_ROWS':'\n'.join(rows),'SIMULATOR_ROWS':'\n'.join(simrows),'WORLD_ROWS':'\n'.join(worldrows)}.items():template=template.replace('{{'+key+'}}',value)
 assert '{{' not in template
 (ROOT/'index.html').write_text(template,encoding='utf-8',newline='\n')
 print('BUILT: current capability catalog, O/X states, target platform and ROCm versions; no performance figures or commit revisions.')
if __name__=='__main__':main()
