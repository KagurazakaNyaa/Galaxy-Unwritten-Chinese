import html,json,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
def read(f):return json.loads(f.read_text('utf-8-sig'))
def esc(v):return html.escape(str(v))
inbox=root/'translations.json'
if inbox.exists():
 for i,changes in read(inbox).items():
  if not i.isdigit():raise ValueError(i)
  file=root/'source'/(i+'.json')
  d=read(file)
  for key,value in changes.items():
   if not value:continue
   if d.get(key) and d[key]!=value:raise ValueError('Existing translation: '+key)
   d[key]=value
  tmp=file.with_suffix('.tmp')
  tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
  tmp.replace(file)
 inbox.rename(root/('imported-'+str(inbox.stat().st_mtime_ns)+'.json'))
p=subprocess.run([sys.executable,'-X','utf8',root/'build.py',*sys.argv[1:]])
r=read(root/'report.json')
pending=read(root/'pending.json')
doc="""<!doctype html><meta charset=utf-8><title>联合汉化维护报告</title>
<style>body{max-width:1000px;margin:5% auto;padding:0 22px;color:#16364b;background:#f2f6f8;font:16px/1.65 "Microsoft YaHei",sans-serif}h1{letter-spacing:2px}table{background:white;width:100%;border-collapse:collapse}td,th{padding:10px;text-align:left;border-bottom:1px solid #ccdce2}summary{cursor:pointer;color:#006f71;font-weight:bold}pre{white-space:pre-wrap;overflow-wrap:anywhere}details{margin:15px 0}</style><h1>Galaxy Unwritten · 联合汉化</h1>"""
doc+=f"<h2>{'构建未完成，请查看控制台' if p.returncode else '构建通过'} · {r['pairs']} 条发布候选</h2><table><tr><th>模组<th>版本<th>扫描原文<th>待译<th>文件变动"
def section(label,v):
 return '<details><summary>'+esc(label)+' · '+str(len(v))+'</summary><pre>'+esc(json.dumps(v,ensure_ascii=False,indent=2))+'</pre></details>'
for i,m in r['mods'].items():
 doc+=f"<tr><td>{esc(m['name'])}<br>{i}<td>{esc(m['version'])}<td>{m['keys']}<td>{len(pending.get(i,{}))}<td>{'有' if m['changed'] else '无'}"
doc+='</table><p>扫描原文含本体已翻译项。发布候选已去重，并补充去除首尾空白的匹配形式。动态拼接和单词候选需人工复查。</p>'
for label,v in [('动态词条生成统计',r.get('generated',{})),('待译',pending),('占位符或译文冲突',r['errors']),('保留已有译文（已有、拟译）',r['existing_translation_kept']),('未收录的模组',r['new_mods']),('新增、移除与停用',r['mods']),('Lua 拼接行',r['dynamic']),('单词候选（含内部标识）',r['review_single_words'])]:
 doc+=section(label,v)
(root/'report.html').write_text(doc,encoding='utf8')
sys.exit(p.returncode)
