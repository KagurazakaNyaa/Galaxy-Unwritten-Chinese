# Galaxy Unwritten 简体中文

两个 Mod 可独立安装和发布。基线标签为 ui-v1.1.0 和 workshop-v1.1.0。

- 界面增强直接维护 GU_Chinese_UI/Localization/zh-Hans.json。
- 工坊联合汉化维护 workshop/source 和 workshop/dynamic.py。详见 workshop/README.md。运行 python -X utf8 workshop/maintain.py 后连同 workshop/release 一起提交。默认读取 F 盘 Steam 库。
- 在仓库根目录执行 python -X utf8 check.py 检查两个发布词典。重复英文键会使检查失败。term-review.tsv 列出待人工复核的术语，不自动替换。
- terms.txt 是共享检查表，每行英文和参考译法以空格分隔，多个译法用 | 分隔。workshop/glossary.txt 保留原工坊用语，遇到差异需结合模组语境判断。
- 发布时分别打包 GU_Chinese_UI 和 workshop/release/GU_Chinese，保留各自顶层目录。按实际变动分别打 ui-vX.Y.Z 或 workshop-vX.Y.Z 标签。

## 1.2.0 联合维护

- 在仓库根目录执行 `python -X utf8 release.py`，重建工坊词典、检查两套译文并分别生成带版本号的 ZIP。增加 `--install` 同时安装两个 Mod，官方验证或文件比对失败时还原本次写入前的文件。可用 `--steamapps` 指定 Steam 库的 steamapps 目录。
- 单独运行 `python -X utf8 check.py` 使用默认 F 盘游戏库，其他库使用 `--data` 指向 GalaxyUnwritten/Content/Data。检查图鉴短文、舰型详情、厂商、角色、保险提示、占位符和跨包重复键。新增或改名舰型应核对 ships.json（显示文本）和 ship-ids.json（保险用舰型 ID）。工坊保险舰名直接读取订阅内容和对应 source 译文。游戏或模组脚本里的 ID 不改。
- 数值类 Standing 统一为声望。常驻命令、站立、存活、固定薪饷和脚本字段按原意处理。Credits 在结局界面指制作名单。交易站是 Trade Station 的简称。术语清单只列待复核项，需结合上下文判断。
- 1.1.0 中的 52 个命中项按原规则回查，33 项对应文本已调整，19 项保留。保留项为 14 个原已使用声望的工坊条目、4 个非声望语境和 1 个制作名单。工坊包遇到本体已有译文仍优先避让，由界面增强修正 The Rift Brood。

舰级按英文原文区分。Corvette 为轻护舰，Light Corvette 和 Heavy Corvette 分别为轻护舰（轻型）和轻护舰（重型）。Frigate 为护卫舰，Heavy Frigate 为重型护卫舰。Destroyer 为驱逐舰，Cruiser 为巡洋舰，Battlecruiser 为战列巡洋舰，Battleship 为战列舰，Dreadnought 为无畏舰，Capital Ship 为主力舰。
