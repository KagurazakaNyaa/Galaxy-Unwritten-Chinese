"""Audit actual library records without checking original game descriptions into Git."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

root = Path(__file__).resolve().parent
index = root/'library-fields.json'
def digest(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()[:24]

def audit(merged, errors):
    manifest = json.loads(index.read_text('utf8'))
    keys = {digest(key): key for key in merged}
    for ship,fields in manifest.items():
        for field,token in fields.items():
            key = keys.get(token)
            if key is None:
                errors.append(('新版原文或缺失字段', ship, field))
                continue
            value = merged[key]
            clean = re.sub(r'\b(?:XL|UID)\b','',value)
            if not value.strip() or re.search(r'[A-Za-z]{2,}|[\u2160-\u217f�]',clean):
                errors.append(('图鉴英文或缺字',ship,field,value[:52]))
    factions = json.loads((root/'GU_Chinese_UI/Data/Sandbox/factions.json').read_text('utf8'))
    expected = {'Helion':'Helion Concord','Meridian':'Meridian Union','Orion':'Orion Free Worlds',
                'Caldera':'Caldera Syndicate','Varda':'Varda Dominion'}
    if len(factions)!=len(expected) or {f['id'] for f in factions}!=set(expected):
        errors.append(('势力范围变动',))
    for row in factions:
        if set(row)!={'id','name'} or row['name']!=merged.get(expected.get(row['id'])):
            errors.append(('势力显示名或字段不符',row['id']))
    print('图鉴详情',len(manifest),'字段',sum(map(len,manifest.values())))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--game',type=Path,default=Path('F:/SteamLibrary/steamapps/common/Galaxy Unwritten'))
    parser.add_argument('--add',nargs='*',default=[])
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--capture',type=int,help='从当前详情页开始截图，使用向下键逐页切换')
    args = parser.parse_args()
    def run(*cmd):
        res=json.loads(subprocess.check_output([args.game/'gu_modder.com',*cmd],cwd=args.game))
        if not res.get('ok'):
            raise RuntimeError(res.get('error'))
        return res
    old=json.loads(index.read_text('utf8'))
    if args.capture:
        if not 1<=args.capture<=len(old):
            parser.error('请指定有效的已解锁页数')
        for i in range(args.capture):
            if i:
                run('play','input','key','Down')
            print(i+1,run('play','shot')['picture'],flush=True)
        return
    new={}
    wiki = json.loads((args.game/'GalaxyUnwritten/Content/Data/ShipWiki.json').read_text('utf-8-sig'))
    for ship in sorted(set(old)|set(args.add)|set(wiki)):
        entry=run('ship',ship)['stats_raw']
        if entry['ID']!=ship:
            raise ValueError((ship,entry['ID']))
        new[ship]={name:digest(entry[name]) for name in ('DisplayName','ClassName','Role','Manufacturer','Description')}
        if new[ship]!=old.get(ship):
            print(ship,[key for key,val in new[ship].items() if old.get(ship,{}).get(key)!=val])
    if args.write:
        index.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    elif new!=old:
        raise SystemExit('图鉴字段有变动，请核对后使用 --write 更新')
    print('核对完成',len(new))

if __name__=='__main__':
    main()
