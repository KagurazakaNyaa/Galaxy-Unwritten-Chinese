# Galaxy Unwritten 简体中文

当前版本为界面增强 1.4.2、联合汉化 1.4.0，适配游戏 1.1.3。缺少 gu_modder.com 时，构建会沿用已有的本体船价和装备等级缓存，动态报价可能有遗漏。自动安装和官方校验仍需该工具。

[更新日志](CHANGELOG.md) · [工坊汉化维护指南](workshop/README.md)

两个 Mod 可独立安装，也可一起启用。

| Mod | 用途 | 安装目录 |
| --- | --- | --- |
| 中文界面增强 | 修订游戏本体的界面、舰船图鉴、任务、装备和提示 | [GU_Chinese_UI](GU_Chinese_UI/) |
| 创意工坊联合汉化 | 为 DLS、Starforge、Faction Arsenal、GetCash、Station Agents 和 New Eden Suite 提供简体中文 | [GU_Chinese](workshop/release/GU_Chinese/) |

## 安装

1. 将上表中需要的文件夹复制到游戏目录的 `GalaxyUnwritten/Mods/` 下，确保文件夹内直接包含 `mod.json`。
2. 重启游戏，在模组菜单启用汉化。使用联合汉化时，只需启用你要玩的原模组，并让联合汉化排在它们之后。
3. 将界面语言设为简体中文。如果界面仍是英文，切换到另一种语言再切回简体中文。

两个模组只提供简体中文词典。如安装过 GU_ZH_Names 或 GU_ZH_Names_DLS，请移出 Mods 目录并重启游戏。手动从界面增强 1.2.1 或 1.2.2 升级时，请移除旧版 GU_Chinese_UI/Data/Sandbox/factions.json，以免切换语言后仍显示中文势力名。部分图鉴筛选项可能显示英文。

游戏 1.0.9 测试版搭配 DLS 1.6、界面增强 1.3.1 和联合汉化 1.2.5 实测，游戏内百科的 6 艘 DLS 舰船及主菜单图鉴的 DLS Pioneer 均能显示中文定位、制造商和介绍。

## 构建与检查

在仓库根目录使用 Python 3.10 或更高版本，无需安装第三方包。默认 Steam 库为 `F:\SteamLibrary\steamapps`。完整构建需要在本机安装游戏并下载全部受支持的工坊模组。

| 命令 | 用途 |
| --- | --- |
| `python -X utf8 check.py` | 检查两套发布词典的重复键、占位符、术语和舰船资料。需人工判断的条目写入 `term-review.tsv` |
| `python -X utf8 release.py` | 重建联合汉化、运行检查并分别生成带版本号的 ZIP |
| `python -X utf8 release.py --install` | 同时安装两个 Mod。官方校验或文件比对失败时恢复安装前的文件 |

使用其他 Steam 库时，给 `release.py` 传入 `--steamapps` 指定 steamapps 目录，给 `check.py` 传入 `--data` 指定游戏内的 `GalaxyUnwritten/Content/Data` 目录。

## 维护译文

- 界面增强直接编辑 [简中词典](GU_Chinese_UI/Localization/zh-Hans.json)。工坊译文维护在 [source](workshop/source/) 和 [dynamic.py](workshop/dynamic.py)，构建后连同 `workshop/release` 一起提交。
- [共享术语表](terms.txt) 每行用空格分隔英文和参考译法，多个译法用 `|` 分隔。[工坊术语表](workshop/glossary.txt) 记录模组专用词。检查工具不会自动替换译文。
- 数值类 Standing 译为“声望”。常驻命令、站立、存活、固定薪饷和脚本字段按语境处理。结局界面的 Credits 指制作名单，Trade Station 简称交易站。
- Corvette 译为轻护舰，Light Corvette 和 Heavy Corvette 分别为轻护舰（轻型）和轻护舰（重型）。Frigate 为护卫舰，Heavy Frigate 为重型护卫舰。Destroyer、Cruiser、Battlecruiser、Battleship、Dreadnought 和 Capital Ship 依次为驱逐舰、巡洋舰、战列巡洋舰、战列舰、无畏舰和主力舰。
- 两个 Mod 独立发布。ZIP 内保留各自顶层目录，按实际变动分别打 `ui-vX.Y.Z` 或 `workshop-vX.Y.Z` 标签。

### 舰船图鉴

原版和工坊舰船专名保留英文，图鉴、介绍、任务提示和保险界面沿用相同拼写。功能后缀和舰种译成中文，保留型号编号，例如 Aurora 采矿型 Mk I。势力、企业、星区和舰船专名保留完整英文，设施用途、舰型、定位和介绍使用中文。例如 Helion Concord 船厂、DLS Industries、DLS Prime。详见 [专名表](proper-names.json)。

图鉴详情与 ShipWiki 短文来自两套文本。新增或改名时核对 [显示名称](ships.json) 和 [保险舰名](ship-ids.json)，保留脚本 ID。工坊保险舰名取自订阅内容和对应译稿。

1. 游戏更新后，可先在游戏目录执行 `gu_modder.com start` 加快查询。回到仓库运行 `python -X utf8 library.py`，用 `--game` 指定其他游戏根目录。
2. 工具查询已索引的舰型和 ShipWiki 中的全部 ID。用 `--add` 追加其他 ID，核对变化后加 `--write` 更新 [字段索引](library-fields.json)。用 `gu_modder.com stop` 结束自己启动的查询进程。
3. 在官方离屏 play 会话中打开舰船图鉴，选择全部舰级、所有势力，按 C 切到详细资料并选中首项。运行 `python -X utf8 library.py --capture 10` 从当前页连续截取 10 页，按已解锁数量调整。检查截图是否翻页、文字是否完整，按 Tab 查看配装。核对进度时看实际收录数，百分比会四舍五入。
