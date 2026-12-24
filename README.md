# Galaxy Unwritten 简体中文

两个 Mod 可独立安装和发布。基线标签为 ui-v1.1.0 和 workshop-v1.1.0。

- 界面增强直接维护 GU_Chinese_UI/Localization/zh-Hans.json。
- 工坊联合汉化维护 workshop/source 和 workshop/dynamic.py。详见 workshop/README.md。运行 python -X utf8 workshop/maintain.py 后连同 workshop/release 一起提交。默认读取 F 盘 Steam 库。
- 在仓库根目录执行 python -X utf8 check.py 检查两个发布词典。重复英文键会使检查失败。term-review.tsv 列出待人工复核的术语，不自动替换。
- terms.txt 是共享检查表，每行英文和参考译法以空格分隔，多个译法用 | 分隔。workshop/glossary.txt 保留原工坊用语，遇到差异需结合模组语境判断。
- 发布时分别打包 GU_Chinese_UI 和 workshop/release/GU_Chinese，保留各自顶层目录。按实际变动分别打 ui-vX.Y.Z 或 workshop-vX.Y.Z 标签。
