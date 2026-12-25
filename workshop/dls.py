from pathlib import Path
import json
import argparse

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description="生成 DLS 舰船图鉴中文补丁")
parser.add_argument("source", type=Path, help="DLS Mega ModPack 目录")
parser.add_argument("--mods", type=Path, default=root, help="输出到指定 Mods 目录")
args = parser.parse_args()


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")


dls = read(args.source / "mod.json")
if dls["id"] != "DLS Mega ModPack":
    raise ValueError("请选择 DLS Mega ModPack 目录")
table = Path("Data/Sandbox/ship_classes.json")
ships = read(args.source / table)
translations = dict(read(root / "workshop/release/GU_Chinese/Localization/zh-Hans.json")["pairs"])
translations.setdefault("Mining Hauler", "采矿运输船")
patch = []
for ship in ships:
    row = {"id": ship["id"]}
    for field in ("name", "role", "manufacturer", "description"):
        text = ship[field]
        if not translations.get(text) or translations[text] == text:
            raise ValueError(f"{ship['id']} {field} 缺少译文 {text}")
        row[field] = translations[text]
    patch.append(row)

out = args.mods / "GU_Chinese_DLS"
manifest = dict(id="gu.community.chinese.dls", name="DLS 舰船图鉴中文补丁",
                version="1.0.0", author="GU 中文社区", format=2,
                game_version=read(root / "GU_Chinese_UI/mod.json")["game_version"],
                enabled=True, order=10000, requires=[dls["id"]],
                description="仅在使用 DLS 时启用。所有语言下均以中文显示 DLS 舰船资料。")
if out.exists() and read(out / "mod.json")["id"] != manifest["id"]:
    raise ValueError(out)
write(out / table, patch)
write(out / "mod.json", manifest)
print(out, len(patch))

