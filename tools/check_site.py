"""Check the published page, evidence links and capture integrity without a GPU."""
import ast,hashlib,json,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit,parse_qs
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.images=[];self.domains=[];self.stages=[];self.projects=[];self.workflow_links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag in ['a','link','script','img']:
   value=a.get('href',a.get('src'))
   if value:self.links.append(value)
  if tag=='img':self.images.append(a)
  if tag=='a' and 'data-workflow-node' in a:self.workflow_links.append(a)
  if tag=='tr' and 'data-domain' in a:self.domains.append(a['data-domain'])
  if tag=='tr' and 'data-project-id' in a:self.projects.append(a['data-project-id'])
  if tag=='button' and 'data-stage' in a:self.stages.append(a['data-stage'])
def main():
 errors=[];page=Page();page.feed((ROOT/'index.html').read_text(encoding='utf-8-sig'))
 if len(page.ids)!=len(set(page.ids)):errors.append('Duplicate element id')
 for link in page.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  if u.path and not (ROOT/unquote(u.path)).is_file():errors.append('Missing local target: '+u.path)
  if not u.path and u.fragment and u.fragment not in page.ids:errors.append('Missing anchor: '+u.fragment)

 if len(page.stages)!=4:errors.append('Missing workflow stage')
 if '<link rel="canonical" href="https://jackhan-amd.github.io/robotics/">' not in (ROOT/'index.html').read_text(encoding='utf-8'):errors.append('Missing canonical homepage URL')
 for img in page.images:
  if not img.get('alt') or not img.get('width') or not img.get('height'):errors.append('Missing image accessibility/size attributes')
 for name,record in json.loads((ROOT/'assets/images/manifest.json').read_text()).items():
  if hashlib.sha256((ROOT/'assets/images'/name).read_bytes()).hexdigest()!=record['sha256']:errors.append('Changed capture: '+name)
 coverage=json.loads((ROOT/'data/coverage.json').read_text())
 expected={p['id'] for p in coverage['projects']}
 if len(page.projects)!=len(expected) or set(page.projects)!=expected:errors.append('Unified catalog differs from source inventory')
 if len(expected)!=len(coverage['policies'])+len(coverage['world_models'])+len(coverage['feedback'])+len(coverage.get('components',[]))+9:errors.append('Missing source catalog entries')
 assert len(coverage['repositories'])==4 and len(coverage['simulator_paths'])==12 and len(coverage['world_models'])==3 and len(coverage['feedback'])==3

 for path in ROOT.rglob('*'):
  if not path.is_file() or any(p in {'.git','.runtime','.impeccable','__pycache__'} for p in path.relative_to(ROOT).parts):continue
  if path.suffix not in {'.html','.css','.js','.md','.json','.py','.yml','.svg'}:continue
  text=path.read_text(encoding='utf-8-sig')
  if re.search(r'\b(?:s[l]urm|s[b]atch|t[h]era[A-Za-z0-9_-]*)\b|/(?:mnt|home)/[A-Za-z0-9]|[A-Za-z]:[\\/]Users[\\/]|hf_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}',text,re.I):errors.append('Private deployment value in '+str(path.relative_to(ROOT)))
  if path.suffix=='.py':ast.parse(text)
  if path.suffix=='.json':json.loads(text)
 text=(ROOT/'index.html').read_text(encoding='utf-8')
 for obsolete in ['Smoke passed','Clone the selected feedback integrations','The next iteration','Coverage and source revisions']:
  if obsolete in text:errors.append('Obsolete public presentation: '+obsolete)
 serialized=json.dumps(coverage)
 for metric in ['throughput','latency','requests_per_s','mean_latency_s']:
  if metric in serialized:errors.append('Performance field in public catalog: '+metric)
 # Check published reading pages relative to each page, including cross-page anchors.
 published=[ROOT/'index.html',*sorted((ROOT/'notes').glob('*.html'))]
 parsed={}
 for path in published:
  item=Page();item.feed(path.read_text(encoding='utf-8'));parsed[path.resolve()]=item
  if len(item.ids)!=len(set(item.ids)):errors.append('Duplicate id: '+str(path.relative_to(ROOT)))
 presets=json.loads((ROOT/'data/workflow-links.json').read_text(encoding='utf-8'))
 seen_nodes=set()
 for preset in presets.values():
  for key,value in preset['filters'].items():
   if key not in coverage['taxonomy'] or value not in coverage['taxonomy'][key]:errors.append('Invalid workflow filter: '+key+'='+value)
 for path,item in parsed.items():
  for a in item.workflow_links:
   key=a['data-workflow-node'];seen_nodes.add(key)
   if key not in presets:errors.append('Unknown workflow node: '+key);continue
   u=urlsplit(a['href']);expected_query={k:[v] for k,v in {**presets[key]['filters'],'view':key}.items()}
   if 'href' in presets[key]:
    if not a['href'].endswith(presets[key]['href']):errors.append('Incorrect workflow explanation: '+key)
   elif parse_qs(u.query)!=expected_query or u.fragment!='evidence':errors.append('Incorrect workflow destination: '+key)
   if not a.get('aria-label') or a.get('tabindex')!='0':errors.append('Inaccessible workflow link: '+key)
  for link in item.links:
   u=urlsplit(link)
   if u.scheme or u.netloc:continue
   target=(path.parent/unquote(u.path)).resolve() if u.path else path
   if not target.is_relative_to(ROOT.resolve()):errors.append('Escaping page target: '+link);continue
   if not target.is_file():errors.append('Missing reading target: '+link);continue
   if u.fragment and target in parsed and u.fragment not in parsed[target].ids:errors.append('Missing reading anchor: '+link)
  for img in item.images:
   if not img.get('alt') or not img.get('width') or not img.get('height'):errors.append('Missing reading image attributes')
 if seen_nodes!=set(presets):errors.append('Unlinked workflow role')
 if len(published)!=1+len(list((ROOT/'templates/notes').glob('*.html'))):errors.append('Article source/output mismatch')
 for path in (ROOT/'assets/diagrams').glob('*.svg'):
  import xml.etree.ElementTree as ET
  ET.parse(path)
 if errors:raise SystemExit('\n'.join(errors))
 print('CHECK_PASS: page targets, unified project inventory, 4 building blocks, reviewed coverage, capture hashes, syntax and publication privacy. No GPU execution.')
if __name__=='__main__':main()
