"""Check both release dictionaries against local game data before installation."""
import argparse, csv, json, re
from pathlib import Path

root = Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def prose(key):
    key = re.sub(r'`[^`]*`|"station"', '', key)
    return re.sub(r"(?i)\bholds station|station-keeping|\blast (?:team |one )?standing\b|\bstanding (?:orders?|still|by|pay|field|sites?|behind a gate|over its crown)\b|\bcredits \(the ending's screen\)", '', key)

def tokens(s):
    values = re.findall(r'%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[diuoxXfFeEgGcs]|\{\w+(?::[^}]+)?\}',s)
    return sorted(re.sub(r'^%\d+\$', '%', x) for x in values)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path('F:/SteamLibrary/steamapps/common/Galaxy Unwritten/GalaxyUnwritten/Content/Data'))
    data = parser.parse_args().data
    rules = []
    for line in (root/'terms.txt').read_text('utf-8-sig').splitlines():
        if line.strip():
            en,zh = line.split(maxsplit=1)
            rules.append((en,zh,re.compile(r'\b'+re.escape(en)+r's?\b',re.I)))
    seen, errors, review = {}, [], []
    proper_names = [n for n in read(root/'proper-names.json') if ' ' in n or len(n) >= 5]
    proper_res = [(n, re.compile(r'(?<![A-Za-z])'+re.escape(n)+r'(?![A-Za-z])')) for n in proper_names]
    for folder in ('GU_Chinese_UI','workshop/release/GU_Chinese'):
        for key,value in read(root/folder/'Localization/zh-Hans.json')['pairs']:
            if key in seen or not value.strip():
                errors.append(('重复键或空译文',key))
            if tokens(key)!=tokens(value):
                errors.append(('占位符',key[:65],tokens(key),tokens(value)))
            for plural in re.findall(r'\|plural\([^)]*\)', value):
                if '，' in plural:
                    errors.append(('复数分隔符',key[:65],plural))
            if value.startswith('News：'):
                errors.append(('未译前缀',key[:65],value[:40]))
            stripped_plural = re.sub(r'\|plural\([^)]*\)', '', value)
            if re.search(r'\([^)]*[\u4e00-\u9fff][^)]*\)', stripped_plural):
                errors.append(('半角括号包裹中文',key[:65],value[:65]))
            stripped_punct = re.sub(r'`[^`]*`|"[^"]*"', '', stripped_plural)
            if re.search(r'[\u4e00-\u9fff][,;]|[,;][\u4e00-\u9fff]', stripped_punct):
                errors.append(('半角标点混用',key[:65],value[:65]))
            if key.strip()!=value.strip():
                for pn,ppat in proper_res:
                    if ppat.search(key) and pn not in value:
                        if pn.endswith(' Navy') and pn[:-5] in value:
                            continue
                        errors.append(('正文专名未保留',pn,key[:55],value[:55]))
            seen[key]=value
            text=prose(key)
            for en,zh,pat in rules:
                if pat.search(text) and not any(w in value for w in zh.split('|')):
                    if en=='Station' and 'Trade Station' in text and '交易站' in value and not pat.search(text.replace('Trade Station','')):
                        continue
                    review.append((folder,en,zh,key,value))
    merged=dict(read(data/'Localization/zh-Hans.json')['pairs'])|seen
    for key,value in merged.items():
        for word,zh in [('corvette','护卫艇'),('frigate','护卫舰')]:
            if re.search(r'\b'+word+r's?\b',key,re.I) and zh not in value:
                errors.append(('舰级',key[:50],value[:50]))
    from library import audit
    audit(merged,errors)
    wiki=read(data/'ShipWiki.json')
    ids=read(root/'ship-ids.json')
    classes=read(data/'Sandbox/ship_classes.json')
    from library import ship_words, unexpected_text
    allowed = ship_words(ids.values()) | {'XL','UID'}
    def verify(ship,key):
        if not merged.get(key) or unexpected_text(merged[key],allowed):
            errors.append(('舰船文本',ship,key[:40]))
    indexed = read(root/'library-fields.json')
    for ship,entry in wiki.items():
        if ship not in indexed:
            errors.append(('新增 Wiki 舰型，请运行 library.py 核对',ship))
        if isinstance(entry, str):
            verify(ship,entry)
        else:
            verify(ship,entry['summary'])
            fields = [entry['summary'], *entry['notes']]
            for use in entry['uses']:
                fields.extend([use['title'], use['text']])
            for key in fields:
                if not seen.get(key):
                    errors.append(('图鉴缺译',ship,key[:50]))
        if not ids.get(ship):
            errors.append(('缺少保险译名',ship))
    for row in classes:
        for field in ('name','role','manufacturer','description'):
            if row.get(field):
                verify(row['id'],row[field])
        if row.get('name') and ids.get(row['id'])!=merged.get(row['name']):
            errors.append(('保险译名不一致',row['id']))
    workshop=data.parents[4]/'workshop/content/5489350'
    mod_count=0
    ship_names=read(root/'ships.json')
    for source in (root/'workshop/source').glob('*.json'):
        path=workshop/source.stem/'Data/Sandbox/ship_classes.json'
        if not path.exists():
            continue
        rows=read(path)
        mod_words=allowed | {'DLS','SFI'} | ship_words(
            row['name'] for row in rows if row.get('name') and row['name'] not in ('DLS Mining Drone','Unknown Titan Behemoth'))
        for row in rows:
            name=row.get('name','').strip()
            expected=name
            if source.stem=='3860398622':
                # Liveries reuse the base game's localized model and append the faction.
                livery=re.fullmatch(r'(.+) \((Orion|Helion|Varda|Meridian|Caldera)\)',name)
                if livery:
                    model,faction=livery.groups()
                    expected=f'{ship_names.get(model,model)}（{faction}）'
                elif name.endswith(' Corvette'):
                    expected=name+'（护卫艇）'
            if name and name not in ('DLS Mining Drone','Unknown Titan Behemoth') and merged.get(name)!=expected:
                errors.append(('工坊舰名未保留',name))
            mod_count+=1
            for field in ('name','role','manufacturer','description'):
                if row.get(field):
                    value=merged.get(row[field],'')
                    if not value or unexpected_text(value,mod_words):
                        errors.append(('工坊舰型',row['id'],field))
            if row.get('name') in merged:
                ids[row['id']]=merged[row['name']]
    for key,value in seen.items():
        if key.startswith('New Eden Insurance · ') and '[UNINSURED]' in key:
            ship=key.split(' · ',1)[1].split(' [')[0]
            if not ids.get(ship) or ids[ship] not in value:
                errors.append(('未匹配保险舰名',ship))
    print('工坊舰型',mod_count)
    for key,value in read(root/'ships.json').items():
        if merged.get(key)!=value:
            errors.append(('译名不一致',key,merged.get(key),value))
    with (root/'term-review.tsv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter='\t')
        writer.writerow(['来源','术语','参考译法','英文','当前译文'])
        writer.writerows(review)
    print('图鉴',len(wiki),'舰型',len(classes),'需复核',len(review),'错误',len(errors))
    for item in errors[:15]:
        print(item)
    raise SystemExit(bool(errors))

if __name__=='__main__':
    main()
