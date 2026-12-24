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

## 1.2.1 舰船图鉴实机复核

图鉴详情与 ShipWiki 的短篇介绍来自两套文本。主菜单按舰级浏览，按 C 切换简要和详细资料，按 Tab 进入配装。图鉴进度需读取分子和分母，272/273 也会显示 100%。

- `python -X utf8 check.py` 还会根据 library-fields.json 核对官方查询的舰名、舰级、定位、制造商和介绍。索引记录原文摘要，含逃生舱和喜鹊警卫型等特殊记录，条数与可见页面数不同。检查会报告未解析的字段、连续英文、替代符及本版本字体不支持的罗马数字。
- 游戏更新后先使用官方 gu_modder.com start 加快查询，再运行 `python -X utf8 library.py` 查询已知 ID。可用 `--game` 指定游戏根目录，新增 ID 用 `--add` 追加。核对变化后加 `--write` 更新索引。它不会自动发现未知 ID。结束自己启动的查询进程可使用 gu_modder.com stop。
- 官方离屏 play 测试中切到简中，在舰船图鉴选择全部舰级、所有势力、详细资料并选中首项。运行 `python -X utf8 library.py --capture 10` 可从当前页连续截取 10 页，按已解锁数量调整。程序只按键截图，需人工确认页面变化与文字是否完整。
- 图鉴势力标签直接取势力数据。界面增强仅在 factions.json 覆盖五大势力的 name，不更改 ID 和数值。此项不随语言切换，使用其他语言时请停用中文增强。已有存档可能保留旧势力名。回退至旧版时需移除新增的 Data/Sandbox/factions.json。
- 1.0.6 实测按顺序查看了 266 张详情页和另外 6 座空间站，复测了势力筛选、血爪、虫群代号、极光采矿型（一代）和配装入口。超轻型战斗机分类仅显示 9/10，最后一页未实机确认。测试开局、脚本和存档不在发行包内。
