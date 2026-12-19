# 生成脚本

这些脚本用来重建 `交付/` 里的模型、渲染、STL、手册、BOM 和图纸。**它们会覆盖输出文件**；运行前先备份你的修改。

## 路径

脚本从仓库根目录之外的任意位置运行都可以：它们通过 `__file__` 找到仓库根，再写到 `交付/`。手册引用的 5 张原厂参考图在 `交付/参考素材/`。

## 依赖

- Blender 5.x（`build_trike.py` 在 Blender 内运行）
- Python 3
- `python-docx`, `openpyxl`, `Pillow`, `numpy`（见根目录 `requirements.txt`）
- macOS 的 PingFang 字体路径写在 `make_diagrams.py` / `make_schematics.py` / `make_parallelogram_diagram.py` 里；其他系统请改成自己的中文字体。

## 命令

在仓库根目录：

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python 脚本/build_trike.py
python3 脚本/make_guide.py
python3 脚本/make_bom.py
python3 脚本/make_diagrams.py
python3 脚本/make_schematics.py
python3 脚本/make_parallelogram_diagram.py
```

`make_guide.py` 生成 DOCX，需要用 Word/LibreOffice 再导出 PDF。`build_trike.py` 需要 Blender 5.x。

## 说明

- 这些是概念模型/研究脚本，不包含强度、运动学或热分析。
- 后悬挂模型是双 A 臂外观；26° 候选机构另见 `交付/三角兽_后悬挂_纵轴平行四边形.png`。
- 模型上的 PROPELEV 字样仅作外观对照；内部代号 TRI-3。
