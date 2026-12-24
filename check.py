import csv, json, re
from pathlib import Path

root = Path(__file__).resolve().parent
terms = [line.split(maxsplit=1) for line in (root/'terms.txt').read_text('utf-8-sig').splitlines() if line.strip()]
rules = [(re.compile(r'\b'+re.escape(en)+r'\b', re.I), en, zh) for en, zh in terms]
seen = {}
duplicates = 0
reviews = []
for folder in ['GU_Chinese_UI', 'workshop/release/GU_Chinese']:
    pairs = json.loads((root/folder/'Localization/zh-Hans.json').read_text('utf-8-sig'))['pairs']
    print(folder, len(pairs))
    for key, value in pairs:
        if key in seen:
            duplicates += 1
            print('Duplicate:', repr(key), seen[key], (folder, value))
        seen[key] = folder, value
        for pattern, en, zh in rules:
            if pattern.search(key) and not any(word in value for word in zh.split('|')):
                reviews.append([folder, en, zh, key, value])
with (root/'term-review.tsv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, delimiter='\t')
    writer.writerow(['来源','术语','参考译法','英文','当前译文'])
    writer.writerows(reviews)
print('Duplicate keys:', duplicates, 'Review candidates:', len(reviews))
raise SystemExit(bool(duplicates))
