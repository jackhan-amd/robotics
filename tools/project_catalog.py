"""Assemble the unified, source-classified public project catalog."""
from pathlib import Path
import json,hashlib,shutil,struct,html
LABELS={
 'kind':{'model':'Models','simulator':'Simulators','rendering':'Rendering','integration':'Feedback examples','component':'Components'},
 'domain':{'robotics':'Robotics','driving':'Driving','physics':'General physics','rendering':'Scene rendering'},
 'family':{'vla':'VLA','reasoning_vla':'Reasoning VLA','flow_matching_policy':'Flow matching','generalist_policy':'Generalist policy','world_action_model':'World action model','diffusion_planner':'Diffusion planner','world_model':'World model','video_world_model':'Video world model','latent_world_model':'Latent world model'},
 'physics':{'rigid_body':'Rigid body','fluid':'Fluid','particles':'Particles','granular':'Granular','sph':'SPH','mpm':'MPM','dem':'DEM','cfd':'CFD','gaussian_rasterization':'Gaussian rendering','actuator':'Actuator dynamics','friction':'Friction'},
 'workflow':{'fine_tuning':'Fine-tuning','feedback':'Feedback','interaction':'Physics & actuation'}}
LABELS['workflow']['execution']='Execution'
ROLE={'policy':'Policy model','world_model':'World model','physics_engine':'Physics simulator','renderer':'Rendering library','feedback_example':'Feedback example','actuator_model':'Actuator model'}
LABELS['role']=ROLE

def source_url(repo,path=''):return 'https://github.com/jackhan-amd/'+repo+('/blob/main/'+path if path else '')
def extend_catalog(root,repos,public):
 projects=[];manifest_path=root/'assets/images/manifest.json';manifest=json.loads(manifest_path.read_text())
 def tags(repo,key):
  row=json.loads((repos[repo]/'configs/project-tags.json').read_text())['projects'][key]
  assert row['kind'] in LABELS['kind']
  for group,values in [('domain',row['domains']),('family',row['families']),('physics',row['physics'])]:assert set(values)<=LABELS[group].keys(),(repo,key,group)
  return row
 def image(repo,path,name,caption):
  source=repos[repo]/path;dest=root/'assets/images'/name
  assert source.is_file();assert source.resolve().is_relative_to(repos[repo].resolve())
  if not dest.exists() or source.read_bytes()!=dest.read_bytes():shutil.copyfile(source,dest)
  digest=hashlib.sha256(dest.read_bytes()).hexdigest();manifest[name]={'repository':repo,'path':path,'sha256':digest,'caption':caption}
  w,h=struct.unpack('>II',dest.read_bytes()[16:24]);return {'src':'assets/images/'+name,'alt':caption,'caption':caption,'width':w,'height':h}
 sim_images={
  'mujoco':('assets/readme/mujoco-actual-humanoid-0100.png','humanoid.png','Humanoid, MJWarp replay'),
  'genesis':('assets/readme/genesis-provided-franka-1000.png','franka.png','Franka GPU replay'),
  'incflo':('assets/readme/incflo-provided-actual-field.png','incflo-field.png','Recorded CFD field'),
  'fluidlab':('assets/readme/fluidlab-provided-actual-particles.png','fluidlab-particles.png','Recorded particle state'),
  'instinct':('assets/readme/instinct-provided-libero.png','instinct-libero.png','Native LIBERO camera'),
  'gsplat':('assets/readme/gsplat-provided-garden.png','gsplat-garden.png','Garden rasterization')}
 repo='physical-ai-simulators'
 for engine in json.loads((repos[repo]/'recipes/engines.json').read_text())['engines']:
  key=engine['id'];accepted=[r for r in public['simulator_paths'] if r['component'].startswith(engine['title'])];assert accepted,('No reviewed supplied example',key)
  record={'id':'simulator:'+key,'name':engine['title'],'recipe':source_url(repo,engine['documentation']),'execution':True,'finetuning':None,'rocm':'See engine recipe','description':' '.join(r['example'] for r in accepted),'workflows':['execution']+(['interaction'] if tags(repo,key)['role']=='physics_engine' else []),**tags(repo,key)}
  if key in sim_images:record['preview']=image(repo,*sim_images[key])
  projects.append(record)
 # BAM is reviewed independently of the physics-engine registry.
 bam=json.loads((repos[repo]/'configs/bam-verification.json').read_text())
 assert hashlib.sha256((repos[repo]/bam['adapter']['path']).read_bytes()).hexdigest()==bam['adapter']['sha256']
 assert bam['checks']['actuator_control_and_torque']['status']=='PASS'
 suite=bam['checks']['upstream_actuator_suite']
 assert suite['status']=='PASS' and suite['gpu_parity_cases']>0
 assert hashlib.sha256((repos[repo]/suite['patch']).read_bytes()).hexdigest()==suite['patch_sha256']
 assert bam['checks']['pendulum_gpu_dynamics']['status']=='BOUNDED_GPU_SMOKE_PASS'
 public['components']=[{'id':'bam','name':'BAM','execution':True,'rocm':bam['software']['rocm_sdk'],'target_gpu':bam['device_family'],'recipe':source_url(repo,'recipes/bam/README.md'),'verification':source_url(repo,'configs/bam-verification.json')}]
 projects.append({**public['components'][0],'id':'component:bam','kind':'component','role':'actuator_model','domains':['robotics'],'families':[],'physics':['actuator','friction'],'workflows':['execution','interaction'],'finetuning':None,'description':'GPU actuator parity and supplied pendulum; declared compatibility patches for the Microduck stack.'})
 repo='physical-ai-worldmodels'
 wmimages={'vista':('vista-frame-12.png','vista.png','Generated driving frame'),'cosmos':('cosmos-frame-12.png','cosmos-frame-12.png','One-step multiview smoke output'),'mile':('mile-bev-00.png','mile-bev-00.png','Decoded BEV prediction')}
 for wm in public['world_models']:
  key=wm['id'];filename,dest,caption=wmimages[key]
  projects.append({'id':'world-model:'+key,'name':{'vista':'Vista','mile':'MILE','cosmos':'Cosmos Predict2.5 Auto Multiview'}[key],'recipe':wm['recipe'],'execution':wm['execution'],'finetuning':False,'rocm':wm['rocm'],'description':caption,'workflows':['execution'],'preview':image(repo,'assets/screenshots/'+filename,dest,caption),**tags(repo,key)})
 repo='physical-ai-policies'
 for model in public['policies']:
  key=model['id'];record={**model,'id':'policy:'+key,'description':model['name'],'workflows':['execution']+(['fine_tuning'] if model['finetuning'] else []),**tags(repo,key)}
  if key in ['alpamayo-2-edge','alpamayo-1.5','alpamayo-2-super']:
   record['preview']=image(repo,'recipes/driving/'+key+'/evidence/recorded-input.png',key+'-input.png','Recorded native camera input')
  elif key in ['openvla','pi05']:
   record['preview']=image('physical-ai-evaluation','assets/'+('openvla' if key=='openvla' else 'pi05')+'-libero-end.png',key+'-feedback.png','Connected LIBERO feedback example')
  projects.append(record)
 repo='physical-ai-evaluation'
 for key,entry in public['feedback'].items():
  caption='Native learned-state feedback' if key=='mile-rssm' else 'GPU policy; CPU physics and rendering'
  filename={'mile-rssm':'mile-bev-05.png','openvla-libero':'openvla-libero-end.png','pi05-libero':'pi05-libero-end.png'}[key]
  projects.append({'id':'feedback:'+key,'name':{'mile-rssm':'MILE actor + RSSM','openvla-libero':'OpenVLA + LIBERO','pi05-libero':'pi0.5 + LIBERO'}[key],'recipe':entry['recipe'],'execution':entry['execution'],'finetuning':None,'rocm':'See integration recipe','description':caption,'workflows':['execution','feedback'],'preview':image(repo,'assets/'+filename,'feedback-'+key+'.png',caption),**tags(repo,key)})
 assert len(projects)==len({p['id'] for p in projects})
 for project in projects:
  project['role_label']=ROLE[project['role']];project.setdefault('target_gpu','MI300X (gfx942)')
  project['search']=' '.join([project['name'],project['role_label'],project['description']]+[LABELS[group][value] for group,values in [('domain',project['domains']),('family',project['families']),('physics',project['physics'])] for value in values])
 public['projects']=projects;public['taxonomy']=LABELS
 manifest_path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n');return public

def render_rows(projects):
 e=html.escape;rows=[]
 for project in projects:
  def badge(group,value):
   tone=group
   if group=='family':tone='world' if project['role']=='world_model' else 'policy'
   if group=='physics':tone='fluid' if value in ['fluid','sph','cfd'] else 'physics'
   return '<button type="button" class="project-tag" data-tone="'+tone+'" data-facet="'+group+'" data-value="'+value+'">'+e(LABELS[group][value])+'</button>'
  domains=''.join(badge('domain',d) for d in project['domains'])
  methods=''.join(badge(group,tag) for group,values in [('family',project['families'] if project['kind']=='model' else []),('physics',project['physics'])] for tag in values)
  workflows=''.join(badge('workflow',w) for w in project['workflows'])
  role_tone={'policy':'policy','world_model':'world','physics_engine':'physics','renderer':'render','feedback_example':'feedback','actuator_model':'physics'}[project['role']]
  category='<strong class="project-role catalog-badge" data-tone="'+role_tone+'">'+e(project['role_label'])+'</strong><div class="project-tags tag-domains">'+domains+'</div><div class="project-tags">'+methods+'</div><div class="project-tags tag-workflows">'+workflows+'</div>'
  execution='<span class="result-mark" aria-label="Verified">O</span>' if project['execution'] else '<span class="result-mark" aria-label="Not verified">X</span>'
  ft='<span class="not-applicable" aria-label="Not applicable">n/a</span>' if project['finetuning'] is None else '<span class="result-mark" aria-label="'+('Verified' if project['finetuning'] else 'Not verified')+'">'+('O' if project['finetuning'] else 'X')+'</span>'
  target='<span class="target-name">'+e(project['target_gpu'])+'</span>'
  runtime=target+'<span class="project-runtime">ROCm '+e(project['rocm'])+'</span>' if not project['rocm'].startswith('See ') else target+'<a class="project-runtime" href="'+project['recipe']+'">'+e(project['rocm'])+'</a>'
  preview=''
  if project.get('preview'):
   img=project['preview'];preview=f'<figure class="project-preview"><img src="{e(img["src"])}" alt="{e(img["alt"],quote=True)}" width="{img["width"]}" height="{img["height"]}" loading="lazy" decoding="async"><figcaption>{e(img["caption"])}</figcaption></figure>'
  desc='<span class="project-note">'+e(project['description'])+'</span>' if project['kind'] in ['integration','component'] else ''
  rows.append('<tr data-project-id="'+e(project['id'],quote=True)+'"><th scope="row"><a href="'+e(project['recipe'],quote=True)+'">'+e(project['name'])+'</a>'+desc+'</th><td>'+category+'</td><td>'+execution+'</td><td>'+ft+'</td><td>'+runtime+'</td><td>'+preview+'</td></tr>')
 return '\n'.join(rows)

def render_filters():
 kinds='<button type="button" data-catalog-kind="all" aria-pressed="true">All projects</button>'+''.join('<button type="button" data-catalog-kind="'+key+'" aria-pressed="false">'+label+'</button>' for key,label in LABELS['kind'].items())
 fields='<label class="catalog-search">Search projects<input type="search" id="catalog-query" placeholder="Name, VLA, fluid, Humanoid..." autocomplete="off"></label>'
 for key,title in [('role','Role'),('domain','Domain'),('family','Model family'),('physics','Physics / method'),('workflow','Workflow')]:
  fields+='<label>'+title+'<select id="catalog-'+key+'"><option value="all">All '+({'role':'roles','domain':'domains','family':'model families','physics':'physics tags','workflow':'workflows'}[key])+'</option>'+''.join('<option value="'+value+'">'+html.escape(label)+'</option>' for value,label in LABELS[key].items())+'</select></label>'
 return '<p id="catalog-context" class="catalog-context" hidden></p><div id="catalog-selection" class="catalog-selection" aria-label="Selected filters" hidden></div><div class="catalog-controls" hidden><div class="filters catalog-kinds" aria-label="Filter project type">'+kinds+'</div><div class="catalog-fields">'+fields+'</div><div class="catalog-filter-footer"><p class="catalog-count" aria-live="polite"></p><button type="button" class="catalog-reset">Reset filters</button></div></div>'
