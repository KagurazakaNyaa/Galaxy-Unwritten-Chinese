from pathlib import Path
import re,json,math,collections,subprocess
def generate(w,game,src,read,write):
 root=src.parent
 result={};counts=collections.Counter()
 def add(group,k,v):
  if k in result:
   if result[k]!=v:raise ValueError(k)
   return
  counts[group]+=1;result[k]=v
 a='3860569088';b='3860913097';t='3860316957'
 def lua(i,f):return (w/i/'Scripts'/f).read_text('utf-8-sig')
 if (w/a/'mod.json').exists():
  data=lua(a,'01_data.lua')
  for label in re.findall(r'ded_label = "(.*?)"',data)[1:]:
   add('DED',f'Encrypted telemetry points to a {label} hostile site in this sector. Accept the Escalation contract?',f'加密遥测数据显示，本星区有一处 {label} 敌方据点。接受远征合同吗？')
  tiers=data.split('LP_TIERS =')[1].split('EGAgents.STEP_TEXTS')[0]
  for item in re.findall(r'"(\w+:\d+:\d+)"',tiers.split('blueprints =')[0]):
   add('LP','Bonus module awarded: '+item,'获得额外模块：'+item)
  for hull in sorted(set(re.findall(r'"(\w+)"',tiers.split('blueprints = {')[1]))):
   add('blueprints','Bonus blueprint unlocked: '+hull,'已解锁额外蓝图：'+hull)
   add('blueprints','Faction blueprint unlocked: '+hull,'已解锁势力蓝图：'+hull)
  engine=lua(a,'03_agents_engine.lua')
  multipliers=[1]+[float(x) for x in re.findall(r'cfg.mine_quota \* ([\d.]+)',engine)]
  for raw in re.findall(r'mine_quota = (\d+)',data):
   for m in multipliers:
    q=math.floor(int(raw)*m)
    for n in range(q+1):add('mining',f'Mined: {n} / {q}',f'已开采：{n} / {q}')
  quotas={int(x) for x in re.findall(r'trade_quota = (\d+)',data)}
  quotas.update(int(q*1.25) for q in list(quotas))
  for q in quotas:
   for n in {0,q//2,q}:add('sales',f'Sold: {n} / {q} Cr',f'销售额：{n} / {q} 信用点')
 if (w/t/'mod.json').exists():
  names=read(src/(t+'.json'))
  for prefix in re.findall('prefix = "(.*?)"',lua(t,'titans.lua')):
   for n in range(1,101):
    tag='- I II III IV V VI VII VIII IX X'.split()[n] if n<=10 else str(n)
    add('titans',prefix+' '+tag,names[prefix]+' '+tag)
 if (w/b/'mod.json').exists():
  ne=lua(b,'01_ne_data.lua');z=read(src/(b+'.json'))
  for cost,label in re.findall(r'cost = (\d+),\s+label = "([^"]+)"',ne)+[(re.search(r'CLONE_BACKUP_COST = (\d+)',ne)[1],'Activate Clone Backup (protects implants once)')]:
   add('implants',label+' — '+cost+' Cr',z[label]+' — '+cost+' 信用点')
   add('implants',label+' [OK]',z[label]+(' [已启用]' if label.startswith('Activate') else ' [已安装]'))
  for q in range(100000,225001,25000):
   for n in {0,q//2,q}:add('sales',f'Sold: {n} / {q} Cr',f'销售额：{n} / {q} 信用点')
  cache=root/'reference.json'
  build=(game/'BUILD_INFO.txt').read_text('utf-8-sig').splitlines()[:3]
  if not cache.exists() or read(cache)['build']!=build:
   if not (game/'gu_modder.com').exists() and cache.exists():
    print('GU Modder unavailable, using cached ship prices and module ranges:',read(cache)['build'][1])
   else:
    def table(name,fields):
     obj=json.loads(subprocess.check_output([game/'gu_modder.com','query',name,'*'],cwd=game))
     return {r['id']:[r.get(f) for f in fields] for r in obj['rows']}
    write(cache,dict(build=build,ships=table('ships',['price']),modules=table('module_families',['cat_min','cat_max'])))
  refs=read(cache)
  for r in read(w/b/'Data/Sandbox/module_families.json'):
   fam=r['id'];name=r['name']
   for pool,low,rar in [('FACTION',3,3),('DEADSPACE',5,4),('OFFICER',6,5)]:
    if '"'+fam+'"' not in ne.split('NewEden.'+pool+'_POOL = {')[1].split('}')[0]:continue
    lo,hi=refs['modules'].get(r.get('base'),[None,None])
    lo=r.get('cat_min',lo or low);hi=r.get('cat_max',hi or low+2)
    for c in range(max(lo,min(hi,low)),max(lo,min(hi,low+2))+1):
     item=f'{fam}:{c}:{rar}'
     for en,zh in [('Received','获得'),('Dropped','掉落')]:
      for nm in {name,z[name]}:add('gear',f'{en}: {nm} ({item}).',f'{zh}：{z[name]}（{item}）。')
  prices={k:v[0] for k,v in refs['ships'].items()}
  for i in ('3858888819','3860315666',t):
   p=w/i/'Data/Sandbox/ships.json'
   if p.exists():
    for r in read(p):
     if r.get('price'):prices[r['id']]=r['price']
  names=read(root.parent/'ship-ids.json')
  for source in sorted(src.glob('*.json')):
   classes=w/source.stem/'Data/Sandbox/ship_classes.json'
   if not classes.exists():continue
   translations=read(source)
   for row in read(classes):
    translated=translations.get(row.get('name'))
    if translated:names[row['id']]=translated
  for ship,val in prices.items():
   display=names.get(ship,ship)
   if not val or val<1:val=80000
   def prompt(status,zh):
    add('insurance',f'New Eden Insurance · {ship} [{status}]. Select a 12-hour policy:',f'New Eden 保险 · {display}［{zh}］。请选择 12 小时保单：')
   prompt('UNINSURED','未投保')
   for tier,pre,pay in re.findall(r'label = "(\w+)", premium_pct = ([\d.]+), payout_pct = ([\d.]+)',ne):
    label=dict(Basic='基础',Standard='标准',Platinum='白金')[tier]
    for crystal in (0,1):
     p=max(2500,int(val*(float(pre)*(.75 if crystal else 1))))
     v=int(val*(float(pay)+crystal*.10))
     add('insurance',f'{tier} — {p} Cr ({v} Cr payout)',f'{label} — {p} 信用点（赔付 {v} 信用点）')
     add('insurance',f'Coverage: {v} Cr ({tier}).',f'保额：{v} 信用点（{label}）。')
     add('insurance',f'Payout: +{v} Cr ({ship} · {tier.upper()}).',f'赔款：+{v} 信用点（{display} · {label}）。')
     prompt(f'{tier.upper()} ({v} Cr payout)',f'{label}，赔付 {v} 信用点')
     if tier=='Platinum':add('insurance',f'Insured 1 fleet ships (Platinum, -{p} Cr).',f'已为 1 艘舰船投保白金险，扣除 {p} 信用点。')
 write(root/'generated.json',dict(counts=counts,total=len(result)))
 return result
