"""Build capability coverage and the source-classified project catalog."""
import argparse,hashlib,json,re
from pathlib import Path
from project_catalog import extend_catalog,render_rows,render_filters
ROOT=Path(__file__).resolve().parents[1]
NAMES=['physical-ai-simulators','physical-ai-policies','physical-ai-worldmodels','physical-ai-evaluation']
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def url(repo,path=''):return 'https://github.com/jackhan-amd/'+repo+('/blob/main/'+path if path else '')
def rocm(case):
 sw=case.get('software',{});value=sw.get('rocm_version')
 if value:return value
 match=re.search(r'rocm([0-9.]+)',sw.get('torch',''));return match[1] if match else 'See environment lock'
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace-root',type=Path,default=ROOT.parent);a=p.parse_args()
 repos={name:next((p for p in [a.workspace_root/name,a.workspace_root/name.replace('physical-ai-','robotics-',1)] if p.is_dir()),a.workspace_root/name) for name in NAMES}
 models=load(repos['physical-ai-policies']/'configs/models.json')['models'];cases=load(repos['physical-ai-policies']/'configs/reviewed-smokes.json')['cases'];records=[]
 for model in models:
  states=model['validation']
  for track in ['inference','serving','fine_tuning']:
   case=cases[states[track]['configuration']];assert case['model']==model['id'];assert states[track]['status']=='SMOKE_PASS'
   assert hashlib.sha256((repos['physical-ai-policies']/case['adapter']).read_bytes()).hexdigest()==case['adapter_sha256']
  inf=rocm(cases[states['inference']['configuration']]);ft=rocm(cases[states['fine_tuning']['configuration']]);runtime=inf if inf==ft else inf+' execution / '+ft+' fine-tuning'
  records.append({'id':model['id'],'name':model['name'],'domain':model['domain'],'execution':True,'finetuning':True,'rocm':runtime,'recipe':url('physical-ai-policies',model['recipe'])})
 sim=[]
 for line in (repos['physical-ai-simulators']/'README.md').read_text(encoding='utf-8').splitlines():
  if line.startswith('| ') and any(unit in line for unit in ['env-steps/s','camera-frames/s','env-advance-calls/s']):
   cells=[x.strip() for x in line.strip('|').split('|')];sim.append({'component':cells[0],'example':cells[1],'execution':True})
 assert sim
 wm=load(repos['physical-ai-worldmodels']/'configs/reviewed-results.json');feedback=load(repos['physical-ai-evaluation']/'configs/reviewed-smokes.json')['cases']
 for entry in feedback.values():
  hashes=entry['adapter_sha256'];hashes={entry['adapter']:hashes} if isinstance(hashes,str) else hashes
  for path,expected in hashes.items():assert hashlib.sha256((repos['physical-ai-evaluation']/path).read_bytes()).hexdigest()==expected
 public={'target_platform':'MI300X (gfx942)','repositories':{name:{'url':url(name)} for name in NAMES},'policies':records,'simulator_paths':sim,'world_models':[{'id':k,'execution':v['status'] in ['PASS','MODEL_ONLY_PASS'],'rocm':'7.2','recipe':url('physical-ai-worldmodels','recipes/driving/'+k+'/README.md')} for k,v in wm['smokes'].items()],'feedback':{name:{'execution':r['result']['status']=='SMOKE_PASS','category':r['result']['category'],'recipe':url('physical-ai-evaluation','recipes/'+('driving/mile-rssm' if name=='mile-rssm' else 'robotics/'+name)+'/README.md')} for name,r in feedback.items()}}
 public=extend_catalog(ROOT,repos,public)
 (ROOT/'data/coverage.json').write_text(json.dumps(public,indent=2)+'\n',encoding='utf-8',newline='\n')
 template=(ROOT/'templates/index.html').read_text(encoding='utf-8')
 diagram='<div class="workflow-drawing">'+''.join((ROOT/'assets/diagrams'/name).read_text(encoding='utf-8') for name in ['physical-ai-workflow.svg','physical-ai-workflow-mobile.svg'])+'</div>'
 replacements={'WORKFLOW_DIAGRAM':diagram,'CATALOG_FILTERS':render_filters(),'CATALOG_ROWS':render_rows(public['projects']),'PROJECT_DATA':json.dumps(public['projects'],ensure_ascii=True).replace('<','\\u003c'),'WORKFLOW_LINK_DATA':json.dumps(load(ROOT/'data/workflow-links.json'),ensure_ascii=True).replace('<','\\u003c')}
 for key,value in replacements.items():template=template.replace('{{'+key+'}}',value)
 template=re.sub(r'(data-workflow-node="[^"]+" href=")https://jackhan-amd.github.io/robotics/',lambda m:m[1],template)
 template=template.replace('href="?','href="index.html?')
 assert '{{' not in template
 (ROOT/'index.html').write_text(template,encoding='utf-8',newline='\n')
 for source in (ROOT/'templates/notes').glob('*.html'):
  output=source.read_text(encoding='utf-8')
  for key,value in replacements.items():output=output.replace('{{'+key+'}}',value)
  output=re.sub(r'(data-workflow-node="[^"]+" href=")https://jackhan-amd.github.io/robotics/',lambda m:m[1]+'../',output)
  output=output.replace('href="../?','href="../index.html?')
  assert '{{' not in output
  target=ROOT/'notes'/source.name;target.parent.mkdir(exist_ok=True)
  target.write_text(output,encoding='utf-8',newline='\n')
 print('BUILT:',len(public['projects']),'source-classified entries; no performance figures or commit revisions.')
if __name__=='__main__':main()
