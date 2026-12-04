# Sailaway III 简体中文补丁（非官方、临时方案）

给 Sailaway III（Steam 2631870，Unity 6000.3 / IL2CPP）做的中文化补丁。
游戏没有开放本地化文件，这里直接改两处：

- `global-metadata.dat` 里的代码字符串（`patch_metadata.py`）
- 场景文件 `level*` / `sharedassets*` 里的界面文字（`patch_scenes.py`，需要 UnityPy）

## 用法

1. 把游戏 `*_Data` 目录下的原始文件复制到 `backup/`（`il2cpp_data/Metadata/global-metadata.dat`、
   `level0-13`、`sharedassets*.assets`、`resources.assets`、`globalgamemanagers*`）。
2. 提取游戏字符串（仓库里不带这两个文件，因为是游戏原文）：
   ```
   py -I dump_literals.py backup/il2cpp_data/Metadata/global-metadata.dat literals.json
   python -I scan_identifiers.py
   ```
3. 关闭游戏，依次运行：
   ```
   py -I patch_metadata.py
   python -I patch_scenes.py      # 装有 UnityPy 的环境
   python -I verify_scenes.py
   ```
4. 还原：运行 `restore.bat`，或在 Steam 里“验证游戏文件完整性”。

备份目录固定为脚本旁边的 `backup/`；游戏安装路径写在脚本的 `D` 变量里，换机器要改。

## 文件

| 文件 | 内容 |
| --- | --- |
| `out/b*.tsv`、`out/s*.tsv` | 译文（代码字符串 / 场景文字），`英文<TAB>中文` |
| `zh-CN_table.json` | 合并后的总表（`merge.py` 生成） |
| `s06_text_only.json` | 只在文本组件里替换的单词标签 |
| `s07_listbox.json` | 下拉选项 |
| `s08_windows.json` | 窗口标题 |
| `s09_other.json` | 聊天频道名等其他组件 |
| `single_words.json` | 在代码里替换的单词（有风险，已逐个进游戏验证） |
| `fragments.json` | 代码里拼接的句子片段 |
| `glossary.tsv` | 帆船术语表 |
| `docs/` | 帮助文档的中文译文（未打进游戏） |

## 已知限制

- 按钮动作名、窗口内部 ID 等标识符不翻译，否则功能会坏。
- 服务器下发的内容改不了：教程、公告、缆绳名、地图地名。
- 游戏更新后 `global-metadata.dat` 会变，需要重新提取并打补丁。

## 说明

非官方爱好者项目，与游戏开发方无关。仓库不包含任何游戏原始文件，使用前需要自己拥有游戏。
