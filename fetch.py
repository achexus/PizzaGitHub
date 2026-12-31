from catalog import prepare, summarize, detect_toppings
from pathlib import Path
import requests,json,os,datetime
from settings import settings
config=settings()
user=config['owner']
def get(path):
 r=requests.get('https://api.github.com/'+path,timeout=20,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']} if os.getenv('GH_TOKEN') else {})
 r.raise_for_status()
 return r.json()
def pages(path):
 for i in range(1,101):
  a=get('users/'+user+'/'+path+f'?per_page=100&page={i}')
  yield from a
  if len(a)<100:return
repos=[r for r in pages('repos') if not r['private'] and r['owner']['login'].lower()==user]
now=datetime.datetime.now(datetime.timezone.utc)
events=[e for e in pages('events/public') if (now-datetime.datetime.fromisoformat(e['created_at'].replace('Z','+00:00'))).total_seconds()<2592000]
p=[dict(name=r['name'],url=r['html_url'],desc=r['description'],stars=r['stargazers_count'],date=r['updated_at'],created=r['created_at'],pushed=r['pushed_at'] or r['created_at'],commits=0,topics=r['topics'],lang=get('repos/'+r['full_name']+'/languages')) for r in repos if not r['fork'] and not r['archived'] and r['name'].lower()!=user]
stats=dict(commits=0,stars=sum(r['stargazers_count'] for r in repos),forks=sum(r['forks_count'] for r in repos))
for item in repos:
 if not item['size'] and not item['pushed_at']:continue
 url='https://api.github.com/repos/'+user+'/'+item['name']
 r=requests.get(url+'/commits?per_page=1',headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']} if os.getenv('GH_TOKEN') else {},timeout=20)
 if r.status_code==409 and 'empty' in r.text.lower():continue
 r.raise_for_status()
 import urllib.parse as u
 item['commits']=int(u.parse_qs(u.urlparse(r.links['last']['url']).query)['page'][0]) if 'last' in r.links else len(r.json())
 stats['commits']+=item['commits']
 for project in p:
  if project['name']==item['name']:project['commits']=item['commits']
 print(item['name'],item['commits'])
p=[project for project in p if project['commits']]
prepare(p,now)
def raw_text(name, path):
 try:
  with requests.get(f"https://raw.githubusercontent.com/{user}/{name}/HEAD/{path}",stream=True,timeout=8) as response:
   if response.ok:
    return next(response.iter_content(65536),b'').decode('utf8','ignore')
 except requests.RequestException:
  pass
 return ''

def enrich(project):
 readme=raw_text(project['name'],'README.md')
 langs=set(project['lang'])
 paths=[]
 if not langs or 'Python' in langs:
  paths.extend(['requirements.txt','pyproject.toml'])
 if not langs or langs & {'JavaScript','TypeScript','Vue','HTML','Svelte'}:
  paths.append('package.json')
 for lang,file in [('Java','pom.xml'),('Kotlin','build.gradle.kts'),('Dart','pubspec.yaml'),
                   ('Ruby','Gemfile'),('PHP','composer.json'),('C#',project['name']+'.csproj')]:
  if lang in langs:
   paths.append(file)
 manifests=[raw_text(project['name'],file) for file in paths]
 project['toppings']=detect_toppings(project,readme,manifests) if config['pizza']['framework_toppings'] else {}
 project['summary']=summarize(project,readme)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(enrich,p))
focus=p[0]
d=dict(config=config,stats=stats,projects=p,count=len(repos),time=now.isoformat(),focus=focus,events=len(events),push=sum(e['type']=='PushEvent' for e in events),active=sorted(set(e['repo']['name'] for e in events)))
print(d['focus']['name'],len(events))
temp=Path('data.json.tmp')
temp.write_text(json.dumps(d,ensure_ascii=True),encoding='utf8')
temp.replace('data.json')
