"""Check the published page, evidence links and capture integrity without a GPU."""
import ast,hashlib,json,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.images=[];self.domains=[];self.stages=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag in ['a','link','script','img']:
   value=a.get('href',a.get('src'))
   if value:self.links.append(value)
  if tag=='img':self.images.append(a)
  if tag=='tr' and 'data-domain' in a:self.domains.append(a['data-domain'])
  if tag=='button' and 'data-stage' in a:self.stages.append(a['data-stage'])
def main():
 errors=[];page=Page();page.feed((ROOT/'index.html').read_text(encoding='utf-8-sig'))
 if len(page.ids)!=len(set(page.ids)):errors.append('Duplicate element id')
 for link in page.links:
  u=urlsplit(link)
  if u.scheme or u.netloc:continue
  if u.path and not (ROOT/unquote(u.path)).is_file():errors.append('Missing local target: '+u.path)
  if not u.path and u.fragment and u.fragment not in page.ids:errors.append('Missing anchor: '+u.fragment)
 if len(page.domains)!=16 or page.domains.count('robotics')!=8 or page.domains.count('driving')!=8:errors.append('Policy coverage differs from reviewed inventory')
 if len(page.stages)!=4:errors.append('Missing workflow stage')
 for img in page.images:
  if not img.get('alt') or not img.get('width') or not img.get('height'):errors.append('Missing image accessibility/size attributes')
 for name,record in json.loads((ROOT/'assets/images/manifest.json').read_text()).items():
  if hashlib.sha256((ROOT/'assets/images'/name).read_bytes()).hexdigest()!=record['sha256']:errors.append('Changed capture: '+name)
 coverage=json.loads((ROOT/'data/coverage.json').read_text())
 assert len(coverage['repositories'])==4 and len(coverage['simulator_paths'])==12 and len(coverage['world_models'])==3 and len(coverage['feedback'])==3

 for path in ROOT.rglob('*'):
  if not path.is_file() or any(p in {'.git','.runtime','.impeccable','__pycache__'} for p in path.relative_to(ROOT).parts):continue
  if path.suffix not in {'.html','.css','.js','.md','.json','.py','.yml'}:continue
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
 if errors:raise SystemExit('\n'.join(errors))
 print('CHECK_PASS: page targets, 16 policy rows, 4 stages, reviewed coverage, capture hashes, syntax and publication privacy. No GPU execution.')
if __name__=='__main__':main()
