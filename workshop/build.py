# Python 3.10+, standard library only
from pathlib import Path
import argparse,json,re,hashlib,subprocess,os,zipfile,collections
root=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--steamapps',type=Path,default=Path(r'F:\SteamLibrary\steamapps'))
ap.add_argument('--install',action='store_true')
ap.add_argument('--add',help='Workshop ID')
args=ap.parse_args()
w=args.steamapps/'workshop/content/5489350'
game=args.steamapps/'common/Galaxy Unwritten'
src=root/'source'
release=root/'release/GU_Chinese'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,data):
 p.parent.mkdir(exist_ok=True,parents=True)
 tmp=p.with_name(p.name+'.tmp')
 tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
 tmp.replace(p)
def words(p):return dict(read(p)['pairs'])
base=words(game/'GalaxyUnwritten/Content/Data/Localization/zh-Hans.json')
if args.add:
 if not args.add.isdigit() or not (w/args.add/'mod.json').is_file():raise SystemExit('Invalid workshop ID')
 if not (src/(args.add+'.json')).exists():write(src/(args.add+'.json'),{})
ui=words(root.parent/"GU_Chinese_UI/Localization/zh-Hans.json")
other={}
available=[]
for folder in sorted(w.glob('*/mod.json')):
 zh=folder.parent/'Localization/zh-Hans.json'
 if zh.exists():other.update(words(zh))
 elif not (src/(folder.parent.name+'.json')).exists():available.append(folder.parent.name)
def tokens(s):
 return sorted(re.findall(r'%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[diuoxXfFeEgGcs]|\{\w+(?::[^}]+)?\}',s))
def fields(obj,key=''):
 if isinstance(obj,dict):
  # Hull sections expose a display label alongside internal names and roles.
  if 'display' in obj and 'min' in obj and 'max' in obj and isinstance(obj['display'],str):
   yield obj['display']
   return
  for k,v in obj.items():yield from fields(v,k)
 elif isinstance(obj,list):
  for v in obj:yield from fields(v,key)
 elif isinstance(obj,str) and obj and key in 'name description role short text blurb manufacturer hostile_call title brief label'.split():
  if obj not in ('military','station','freighter','captain','dispatch','pilot','none','SFI','DLS'):yield obj
snapshot=root/'last_build.json'
before=read(snapshot) if snapshot.exists() else {}
state={};out={};ids=[];errors=[];pending={};conflicts={};dynamic=[];review=[];stats={}
for file in sorted(src.glob('*.json')):
 i=file.stem
 d=w/i
 if not (d/'mod.json').exists():
  # Keep standalone GetCash messages available even without a local subscription.
  if i=='3860409863':
   ids.append('GetCash')
   for k,z in read(file).items():
    if k in base or k in other:continue
    if not z or tokens(k)!=tokens(z) or out.setdefault(k,z)!=z:errors.append([i,k,z])
   continue
  print('Missing, skipped:',i)
  continue
 meta=read(d/'mod.json')
 ids.append(meta['id'])
 dic=read(file)
 keys=set()
 digest=hashlib.sha256()
 for p in sorted(d.rglob('*')):
  if p.suffix.lower() not in ('.json','.lua'):continue
  digest.update(str(p.relative_to(d)).encode()+p.read_bytes())
  if p.parent.name=='Localization' and p.stem!='zh-Hans':keys.update(words(p))
  elif 'Data' in p.relative_to(d).parts:keys.update(fields(read(p)))
  elif p.suffix=='.lua':
   for no,line in enumerate(p.read_text('utf-8-sig').splitlines(),1):
    if line.lstrip().startswith('--'):continue
    # The catalogue stores seven fields per row. Only the second is a display name.
    if p.name=='FA_Catalogue41.lua' and '{"' in line:
     row=re.findall(r'"([^"]*)"',line)
     if len(row)==7 and row[6].startswith(row[0].lower()+' '):
      if ' ' in row[1] or row[1] in dic:keys.add(row[1])
      continue
    if '..' in line.replace('...','') and '"' in line:dynamic.append([i,p.name,no,line.strip()])
    for m in re.finditer(r'''(["'])(.*?)(?<!\\)\1''',line):
     s=m[2]
     if s in dic or (re.search(r'[A-Za-z]{2}',s) and ' ' in s and '..' not in line.replace('...','') and not re.fullmatch(r'DED \d+/10',s)):keys.add(s)
     elif re.fullmatch('[A-Z][a-zA-Z]{2,}',s) and s not in dic:review.append([i,s])
 old=set(before.get(i,{}).get('keys',[]))
 state[i]=dict(keys=sorted(keys),version=meta.get('version'),hash=digest.hexdigest())
 stats[i]=dict(name=meta['name'],version=meta.get('version'),changed=before.get(i,{}).get('hash')!=digest.hexdigest(),keys=len(keys),added=sorted(keys-old) if old else [],removed=sorted(old-keys),inactive=sorted(dic.keys()-keys))
 for s in sorted(keys):
  if s not in dic or not dic[s]:
   if s not in base and s not in other:pending.setdefault(i,{})[s]=''
   continue
  z=dic[s]
  if not isinstance(z,str) or not z.strip() or tokens(s)!=tokens(z):errors.append([i,s,z]);continue
  for k in {s,s.strip()}:
   if not k:continue
   if k in other or k in base:
    original=other.get(k,base.get(k))
    if original!=z:
     if k not in other and ui.get(k)==z:continue
     else:conflicts[k]=[original,z]
    continue
   if k in out and out[k]!=z:errors.append([i,k,out[k],z])
   out[k]=z
from dynamic import generate
extra=generate(w,game,src,read,write)
for k,v in extra.items():
 if k in base or k in other:continue
 if tokens(k)!=tokens(v) or (k in out and out[k]!=v):errors.append(['dynamic',k,v])
 else:out[k]=v
report=dict(generated=read(root/'generated.json'),pairs=len(out),mods=stats,new_mods=available,existing_translation_kept=conflicts,errors=errors,dynamic=dynamic,review_single_words=sorted(set(map(tuple,review))))
write(root/'report.json',report)
write(root/'pending.json',pending)
print('Pairs:',len(out),'Pending:',sum(map(len,pending.values())),'Conflicts:',len(conflicts),'Errors:',len(errors))
if errors or pending or not out:raise SystemExit('Check report.json and pending.json. Build stopped.')
manifest=dict(id='gu.community.chinese',name='Galaxy Unwritten 创意工坊联合汉化',version='1.4.1',author='GU 中文社区',description='为 DLS、Starforge、Faction Arsenal、GetCash、Station Agents 和 New Eden Suite 提供简体中文。仅需启用所用的原模组。',format=2,game_version='1.1.3',enabled=True,order=9999,requires=[],load_after=ids,tags=[])
loc=dict(culture='zh-Hans',name='简体中文',pairs=sorted(out.items()))
files={'mod.json':manifest,'Localization/zh-Hans.json':loc}
for name,data in files.items():write(release/name,data)
with zipfile.ZipFile(root/'GU_Chinese.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name in files:z.write(release/name,'GU_Chinese/'+name)
subprocess.run([os.sys.executable,'-X','utf8',root.parent/'check.py','--data',game/'GalaxyUnwritten/Content/Data'],check=True)
if args.install:
 def run(*params):
  r=subprocess.run([game/'gu_modder.com',*params],cwd=game,capture_output=True)
  if not r.stdout:raise RuntimeError(r.stderr)
  return json.loads(r.stdout)
 dest=Path(run('mods')['mods_dir'])/'GU_Chinese'
 if dest.exists() and (not (dest/'mod.json').exists() or read(dest/'mod.json')['id']!=manifest['id']):raise SystemExit('Unrelated folder exists')
 prior={n:(dest/n).read_bytes() if (dest/n).exists() else None for n in files}
 try:
  for n,data in files.items():write(dest/n,data)
  res=run('validate',dest.name)
  write(root/'validation.json',res)
  print(str(res)[:900])
  if not res.get('passed') or res.get('errors'):raise RuntimeError('Validation failed')
  for n in files:
   if (dest/n).read_bytes()!=(release/n).read_bytes():raise RuntimeError('Copy mismatch')
 except BaseException:
  for n,v in prior.items():
   if v is None:(dest/n).unlink(missing_ok=True)
   else:(dest/n).write_bytes(v)
  raise
write(snapshot,state)
