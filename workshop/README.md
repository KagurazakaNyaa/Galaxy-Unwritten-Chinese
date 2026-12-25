# Galaxy Unwritten 创意工坊联合汉化

[安装说明](../README.md) · [更新日志](../CHANGELOG.md)

适配游戏 1.0.7。将 `release/GU_Chinese` 复制到游戏目录 `GalaxyUnwritten/Mods/`。重新启动游戏，在 Mods 菜单确认已启用并排在原模组之后，语言选简体中文。没有强制依赖。移除时在 Mods 菜单停用即可。

## 每次 Steam 更新工坊后

1. 双击 scan.cmd，读取本机 F 盘工坊，更新 report.html、report.json 和 pending.json。成功时也会重新构建 release 与 ZIP，并更新 last_build.json 基线。不会启动游戏或改动订阅文件。
2. 如果有待译条目，将 pending.json 复制为 translations.json，在副本的空字符串中填写中文。保留外层工坊编号及完整原文，勿改动空格、大小写、%d、{0} 等。再次运行时工具自动合并非空新译文，归档导入文件。已有译文要改时直接编辑 source 下对应编号的 JSON。pending.json 每次都会重建。
3. 双击 update.cmd 扫描、构建、安装并运行官方校验。待译、占位符错误或汉化内部冲突会阻止构建，安装校验失败会恢复先前安装文件。validation.json 记录最近一次官方校验。若原模组不在本机，本次构建跳过该模组，旧译稿保留。需要保留全部支持项时应在六个模组均已下载时构建。
4. 每次检查 Lua 拼接行与单词候选。脚本扫描采用启发式规则，可能包含内部编号，也可能漏掉单词、多行文本及特殊格式。固定脚本文字是否能显示中文取决于游戏调用翻译的时机。未改写脚本。原文改变时旧键会停用，翻译可从 source 找回。名字随机片段、技术 ID、语音、管理器简介不在本包中。
5. 新增订阅后，在本目录运行 python -X utf8 maintain.py --add 工坊数字编号。更新 build.py 内的版本和描述后再发布。换库可传 --steamapps "D:\SteamLibrary\steamapps"。工具要求 Python 3.10+，无第三方依赖。没有设置计划任务，也不会自动上传或调用网络翻译。

## 核验建议

在游戏内检查船厂舰船详情、按 J 查看代理人任务、离站后查看新伊甸终端。GetCash 按原模组正常操作时观察提示，注意它会改变余额。游戏控制台 sf.Loc.Check 检查语言表，sf.Loc.Reload 重新载入已启用的语言表。首次安装请重启。

## 动态词条
维护命令会运行 dynamic.py，从本机脚本、译稿与船价等参考数据生成完整原文及译文。生成结果按组计入 generated.json。不要直接编辑 release。参考值来自 gu_modder query ships 和 module_families，BUILD_INFO 前三行变化或 reference.json 不存在时自动刷新。遇到未知的装备、脚本结构或档位时需复核脚本和报告。仅在订阅对应模组时加载该组规则。

已覆盖远征、奖励池、植入体、采矿 0 至配额、泰坦前 100 个序号、装备奖励及常见保单等。交易进度仅覆盖开始、半程和达标，未按每个信用点枚举。自定义船名、其他模组改价、超额采矿、实时套利、余额和声望等可能回退为英文。更新时需核对固定的脚本文案、报价公式、任务倍率与命名规则。不会自动翻译完全新增的规则或文本。

## DLS 舰船图鉴可选补丁

仅在使用 DLS Mega ModPack 且图鉴仍显示英文时，将 GU_Chinese_DLS 目录放入游戏 Mods 目录并与 DLS 一同启用。该补丁依赖 DLS，直接覆盖舰名、定位、制造商和介绍，切换语言后仍显示中文。关闭补丁可恢复原文。

更新联合汉化后，运行 `python workshop/dls.py "F:\SteamLibrary\steamapps\workshop\content\5489350\3858888819"` 重新生成。缺少译文时会停止。离屏验证使用本体舰型承载 DLS 文案，尚未验证原模组联加载入。
