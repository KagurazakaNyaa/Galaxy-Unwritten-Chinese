"""Build and package both mods. Optionally install and validate them together."""
from pathlib import Path
import argparse, json, subprocess, sys, zipfile

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--steamapps',type=Path,default=Path('F:/SteamLibrary/steamapps'))
parser.add_argument('--install',action='store_true')
args = parser.parse_args()
game = args.steamapps/'common/Galaxy Unwritten'
subprocess.run([sys.executable,'-X','utf8',root/'workshop/maintain.py','--steamapps',args.steamapps],check=True)
folders = [root/'GU_Chinese_UI',root/'workshop/release/GU_Chinese']
files = ['mod.json','Localization/zh-Hans.json']
def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def run(*cmd):
    return json.loads(subprocess.check_output([game/'gu_modder.com',*cmd],cwd=game))

for folder in folders:
    version=read(folder/'mod.json')['version']
    archive=root/f'{folder.name}-v{version}.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(folder/f,folder.name+'/'+f)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError(archive)
    print(archive,len(read(folder/files[1])['pairs']))

if args.install:
    mods=Path(run('mods')['mods_dir'])
    before={}
    for folder in folders:
        dest=mods/folder.name
        if dest.exists() and read(dest/files[0])['id']!=read(folder/files[0])['id']:
            raise ValueError(dest)
        for f in files:
            path=dest/f
            before[path]=path.read_bytes() if path.exists() else None
    try:
        for folder in folders:
            for f in files:
                path=mods/folder.name/f
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes((folder/f).read_bytes())
        for folder in folders:
            result=run('validate',folder.name)
            if not result.get('passed') or result.get('errors'):
                raise ValueError(result)
            print(folder.name,'passed',str(result.get('warnings',[]))[:300])
            for f in files:
                if (mods/folder.name/f).read_bytes()!=(folder/f).read_bytes():
                    raise IOError(f)
    except BaseException:
        for path,old in before.items():
            if old is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(old)
        raise
