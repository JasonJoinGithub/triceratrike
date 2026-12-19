# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Cm, Inches, Pt, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_LINE_SPACING

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付")
ASSETS = os.path.join(OUT, "参考素材")

DOCX = os.path.join(OUT, "三角兽复刻手册.docx")

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x54, 0x96)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
GREY = RGBColor(0x66, 0x66, 0x66)
ORANGE = RGBColor(0xD9, 0x5B, 0x0E)

doc = Document()
doc.core_properties.title = "三角兽（TRI-3）侧倾三轮电动滑板车复刻手册"
doc.core_properties.subject = "从公开视频/图片出发的DIY复刻研究"
doc.core_properties.author = "DeepSeek Harness"
doc.core_properties.comments = "非原厂图纸；所有尺寸为概念估算；请先阅读安全说明。"

# Page setup
for section in doc.sections:
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(1.9)
    section.right_margin = Cm(1.9)

# Fonts and styles
def set_font(run, name="Microsoft YaHei", size=None, bold=None, color=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color

styles = doc.styles
for sname in ["Normal", "Body Text"]:
    st = styles[sname]
    st.font.name = "Microsoft YaHei"
    st.font.size = Pt(10.5)
    st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), "Microsoft YaHei")
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.18

for sname, size, color in [("Heading 1", 16, NAVY), ("Heading 2", 13, BLUE), ("Heading 3", 11.5, DARK)]:
    st = styles[sname]
    st.font.name = "Microsoft YaHei"
    st.font.size = Pt(size)
    st.font.color.rgb = color
    st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), "Microsoft YaHei")
    st.font.bold = True
    st.paragraph_format.space_before = Pt(14 if sname == "Heading 1" else 10)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True

# helper: page number field in footer
def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar = OxmlElement('w:fldChar')
    fldChar.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)

# header / footer
section = doc.sections[0]
header = section.header.paragraphs[0]
header.text = ""
run = header.add_run("TRI-3 REPLICA MANUAL  /  个人DIY研究")
set_font(run, size=8, color=GREY)
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer = section.footer.paragraphs[0]
footer.text = ""
run = footer.add_run("三角兽复刻手册 · 非原厂图纸 · 请先阅读安全说明        ")
set_font(run, size=8, color=GREY)
add_page_number(footer)
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

def add_para(text="", bold=False, size=None, color=None, italic=False, align=None, space_after=None):
    p = doc.add_paragraph()
    if text:
        r = p.add_run(text)
        set_font(r, size=size, bold=bold, color=color, italic=italic)
    if align is not None:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p

def add_bullets(items, style="List Bullet"):
    for item in items:
        p = doc.add_paragraph(style=style)
        r = p.add_run(item)
        set_font(r, size=10.5)

def add_numbered(items):
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.55)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"{i}. ")
        set_font(r, size=10.5, bold=True)
        r2 = p.add_run(item)
        set_font(r2, size=10.5)

def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement('w:cantSplit')
    trPr.append(cantSplit)

def shade_cell(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), hex_color)
    shd.set(qn('w:val'), 'clear')
    tcPr.append(shd)

def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for margin, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = tcMar.find(qn('w:' + margin))
        if node is None:
            node = OxmlElement('w:' + margin)
            tcMar.append(node)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')

def add_table(headers, rows, widths=None, font_size=8.6, header_color="1F3864"):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        set_font(r, size=font_size, bold=True, color=RGBColor(0xFF,0xFF,0xFF))
        shade_cell(hdr[i], header_color)
        set_cell_margins(hdr[i])
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(val))
            set_font(r, size=font_size, color=DARK)
            if ridx % 2 == 1:
                shade_cell(cells[i], "F2F5FA")
            set_cell_margins(cells[i])
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    for row in table.rows:
        set_row_cant_split(row)
    # repeat header row
    tr = table.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table

def add_callout(title, body, kind="warn"):
    colors = {
        "warn": ("FFF4E5", "D95B0E", "FFF9F0"),
        "info": ("EAF2FB", "2E5496", "F7FAFD"),
        "safe": ("EAF6EE", "1E7A45", "F5FBF7"),
    }
    border, title_color, fill = colors[kind]
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    set_row_cant_split(table.rows[0])
    cell = table.rows[0].cells[0]
    shade_cell(cell, fill)
    set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(title)
    set_font(r, size=10.5, bold=True, color=RGBColor.from_string(title_color))
    p2 = cell.add_paragraph()
    r2 = p2.add_run(body)
    set_font(r2, size=9.8, color=DARK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def add_quote(text, source=""):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    set_row_cant_split(table.rows[0])
    cell = table.rows[0].cells[0]
    shade_cell(cell, "F4F4F4")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run("“" + text + "”")
    set_font(r, size=10, italic=True, color=RGBColor(0x33,0x33,0x33))
    if source:
        r2 = p.add_run("  —— " + source)
        set_font(r2, size=8.5, italic=True, color=GREY)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def add_image(path, width_cm=15.5, caption=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        set_font(r, size=8.5, color=GREY, italic=True)
        cap.paragraph_format.space_after = Pt(6)

def add_image_grid(items, cols=2, width_cm=7.2, captions=True):
    # items: list of (path, caption)
    rows = (len(items) + cols - 1) // cols
    table = doc.add_table(rows=rows, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for idx, (path, cap) in enumerate(items):
        r = idx // cols
        c = idx % cols
        cell = table.rows[r].cells[c]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
        if cap:
            p2 = cell.add_paragraph()
            p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r2 = p2.add_run(cap)
            set_font(r2, size=8, color=GREY, italic=True)
    for row in table.rows:
        set_row_cant_split(row)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def page_break():
    doc.add_page_break()

def h1(text, page=True):
    if page:
        doc.add_page_break()
    doc.add_heading(text, level=1)

# =============================================================================
# COVER
# =============================================================================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("DIY RESEARCH  /  BUILD MANUAL")
set_font(r, size=9, color=GREY, bold=True)
p.paragraph_format.space_before = Pt(20)
p.paragraph_format.space_after = Pt(20)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("三角兽 / TRI-3")
set_font(r, size=34, color=NAVY, bold=True)
p.paragraph_format.space_after = Pt(2)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("侧倾三轮电动滑板车 · 复刻手册")
set_font(r, size=18, color=ORANGE, bold=True)
p.paragraph_format.space_after = Pt(14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("从 4 个小红书链接，到一台能下地的样车")
set_font(r, size=12, color=GREY)
p.paragraph_format.space_after = Pt(20)

add_image(os.path.join(OUT, "三角兽_渲染_3比4前.png"), width_cm=15.0,
          caption="本手册提供的概念模型渲染（TRI-3）。它不是原厂图纸，也不是可承受 55 km/h 的结构验证。")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("2026-12  ·  版本 1.0  ·  中文")
set_font(r, size=9.5, color=GREY)
p.paragraph_format.space_before = Pt(6)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("安全边界：仅限封闭私有场地  ·  非原厂图纸  ·  所有尺寸为估算  ·  详见 12.5 免责声明")
set_font(r, size=9, color=RGBColor(0xB0,0x30,0x30), bold=True)

page_break()

# =============================================================================
# READ ME FIRST
# =============================================================================
doc.add_heading("阅读前必读：能做，但别从 3500W 开始", level=1)
add_para("你给的 4 个链接，信息量很大，但性质要分清：前 3 个是品牌方的营销内容和工程样车视频，第 4 个是品牌主页。它们是“参考”，不是“图纸”。", bold=True)
add_bullets([
    "能确认的：3 轮、1 个前轮 + 2 个后轮、前轮大后轮小、低座姿、后轮双 A 臂独立悬挂、主梁式车架、宽鞍座、油刹、全彩仪表、NFC、可拆车头。",
    "品牌说过的：3500W、55 km/h、1260Wh、60 km、26° 侧倾、双电机齿轮箱、后轮始终垂直贴地。",
    "没有公开的：CAD、轴距/轮距/座高、头管角度、悬挂硬点、弹簧磅数、电池/电机/控制器型号、线束定义、重量、售价、量产时间。",
    "品牌自己说：视频里是工程样车，量产版会改外观；还说过“这是大玩具，不是交通工具”“上不了牌也上不了路”。",
])
add_callout("最重要的结论",
            "把这台车当作“需要自行工程化的参考目标”，而不是“照着图纸装配的套件”。你要做的不是 100% 复制，而是复刻它的架构、比例和坐姿，再按你能买到的零件做推演。第一台车建议先做到 25–30 km/h、20° 限位；等车架、刹车、悬挂都经过检查和试骑，再谈 55 km/h 和 26°。",
            "info")

add_para("为什么我不建议你一上来就做 3500W / 55 km/h", bold=True)
add_numbered([
    "制动和车架不是“买来就能装”的：55 km/h 的动能是 25 km/h 的约 4.8 倍；一个自行车级前叉、单薄的头管、没做疲劳测试的焊缝，都可能在你最需要它的时候失效。",
    "电池风险：1260Wh 的 14S5P 锂电包，短路/挤压/进水/劣质 BMS 都可能引发火情。不要自己点焊，除非你受过训练；优先买有容量测试和 BMS 的成品包。",
    "后悬挂难在“调”：双 A 臂不是画出来就行，硬点、连杆长度、弹簧磅数、阻尼、限位、轮胎间隙，任何一项错了都会让车“能跑但不敢压弯”。",
    "法律风险：这类车没有 3C/上牌目录，按现行法规不能作为道路交通工具。品牌自己也说“上不了牌也上不了路”。",
])
add_callout("给你的路线图",
            "先做 1:8 模型（1 个周末）→ 再做 25–30 km/h 的验证车（4–6 个周末，二手件）→ 再做 35–45 km/h 的接近原版（2–4 个月）→ 最后才考虑 55 km/h 的性能版（专业加工/检测）。本手册把三条路都写清楚了，你可以按预算和时间选。",
            "safe")

# manual contents
doc.add_heading("本手册结构", level=2)
add_table(["章节", "你会得到什么"],
          [
              ["1. 链接拆解", "视频/图片里到底有哪些细节；哪些是工程样车，哪些是量产渲染。"],
              ["2. 事实 / 推导 / 假设", "哪些参数可靠，哪些是我为了建模做的假设，哪些必须实测。"],
              ["3. 三条路线", "入门验证车、接近原版、性能复刻；成本、难度、时间。"],
              ["4. 参数与计算", "电池、电机、速度、续航、悬挂、几何；为什么 55 km/h 和 60 km 不能同时成立。"],
              ["5. 配件与采购", "完整 BOM 在 Excel；这里讲关键件、二手件、搜索词、预算。"],
              ["6. 模型与图纸", "我们给了什么；Blender 从零操作；去哪找参考模型；怎么找人做 1:1。"],
              ["7. 制作步骤", "从 1:8 模型到路试的 0–8 阶段，逐周可执行。"],
              ["8. 测试与维护", "预骑检查、扭矩、电池、刹车、悬挂、故障停机清单。"],
              ["9. 常见坑", "最容易花冤枉钱、出安全事故的地方。"],
              ["10. 采购与外包", "淘宝/闲鱼/1688/本地加工店怎么找、怎么问、怎么验。"],
              ["11. 来源", "你给的链接、品牌资料、参考模型/专利。"],
              ["12. 附录", "术语、单位换算、文件清单、3D 打印设置。"],
          ],
          widths=[4.0, 12.5], font_size=9.0)

page_break()

# =============================================================================
# 1. LINK BREAKDOWN
# =============================================================================
doc.add_heading("1. 你的 4 个链接里到底有什么", level=1)
add_para("下面把“你给的链接”和“我从视频/图片里看到的”分开写，避免把营销话术当成工程事实。")

doc.add_heading("1.1 四个链接的角色", level=2)
add_table(["链接", "它是什么", "能提供什么", "不能提供什么"],
          [
              ["主页", "RidePropel电动滑板 小红书主页", "更多视频、评论、品牌背景；可以看到“工程样车”的讨论", "CAD、尺寸、零件号"],
              ["帖子 1（图片）", "《三轮能压弯漂移？这车把我看傻了》", "26°、3500W、55 km/h、1260Wh、60 km、后独立悬挂、折叠/可拆车头、产品渲染", "实测数据、结构图、量产件清单"],
              ["帖子 2（视频）", "《这么好玩的东西我也要有》", "工程样车外观、坐姿、前轮/后轮、路试、55 码字幕、评论里的“手搓/工程样车”", "电池/电机/控制器型号、线束"],
              ["帖子 3（视频）", "《三角兽的细节部分》", "座垫、禧玛诺油刹、可锁死/阻尼可调前叉、全彩屏+NFC、多功能按键、转把", "具体型号、后悬挂参数、价格"],
          ],
          widths=[2.4, 5.0, 6.3, 3.3], font_size=8.4)

# images grid
add_para("原厂参考图（来自你给的帖子 1 与帖子 3；仅用于研究对比）：", bold=True)
add_image_grid([
    (os.path.join(ASSETS, "p1_2.jpg"), "图 1  原厂 3/4 渲染：前 20×4.0 胖胎、低座、双后轮、双 A 臂后悬挂。"),
    (os.path.join(ASSETS, "p1_3.jpg"), "图 2  原厂侧视：主梁式电池仓、长轴距、后置鞍座、防翻尾轮。"),
    (os.path.join(ASSETS, "p1_4.jpg"), "图 3  原厂后视：两支独立减震、双 A 臂、后轮近垂直。"),
    (os.path.join(ASSETS, "p1_5.jpg"), "图 4  原厂“可折叠车身 / 可拆卸车头”细节（量产设计）。"),
], cols=2, width_cm=7.0)

add_callout("注意",
            "这 4 张里，图 1–4 是品牌的产品渲染/细节，图 4 的折叠头管是量产设计示意，不是工程样车照片。工程样车在帖子 2/3 里更像“铝盒 + 木/板 + 外露结构”。你要复刻的是哪一种？本手册建议：外观按图 1/2 的比例，结构按工程样车的可拆/可修思路。不要直接照抄图 4 的折叠头管去跑高速。",
            "warn")

doc.add_heading("1.2 视频里能确认的结构", level=2)
add_para("我把两段视频按时间轴看了一遍。下面不是逐字稿，而是“哪个镜头对应哪个结构”。")
add_table(["时间点", "画面/字幕", "结构信息", "置信度"],
          [
              ["帖子 2 约 0:00–0:10", "前轮大、后轮小；骑手低坐；字幕“哇你这车太帅了”", "低座姿、前胖胎、两后小轮；更像坐式三轮而不是站式滑板", "高"],
              ["帖子 2 约 0:10–0:20", "“这车能跑多快”“60 公里”", "续航/速度话术；后续字幕说“差不多能跑 55 码”", "高（话术）/中（实测）"],
              ["帖子 2 约 0:20–0:35", "“我看你刚刚从那飞过去”“给大家展示一下”", "悬架/骑行展示；后轮处能看到弹簧/连杆", "高"],
              ["帖子 2 约 0:35–0:45", "压弯、漂移、后轮特写", "后轮独立悬挂、车身侧倾、后轮保持近垂直", "高"],
              ["帖子 3 约 0:00–0:08", "“视频里这台三角兽，不是你们将来能买到的那台；量产版重新做外观”", "工程样车 vs 量产版外观不同；不要追求 1:1 的“展车”", "高"],
              ["帖子 3 约 0:08–0:15", "宽大厚实皮质座椅；禧玛诺油刹", "座垫、油刹；车把控制件是成熟供应链", "高"],
              ["帖子 3 约 0:15–0:22", "前叉可锁死/多段阻尼；全彩屏 + NFC 刷卡", "前叉、仪表、NFC", "高"],
              ["帖子 3 约 0:22–0:29", "多功能按键、转把、“还有彩蛋”", "电越/电动车通用控制件", "高"],
          ],
          widths=[3.2, 6.2, 5.3, 2.3], font_size=8.3)

add_para("工程样车的一张关键画面（帖子 2 截图）：", bold=True)
add_image(os.path.join(ASSETS, "p2_t12.jpg"), width_cm=7.0,
          caption="图 5  工程样车：前叉、低座、后双小轮、外露弹簧。字幕“差不多能跑 55 码”。")

add_quote("是的啊 这是工程样车 不手搓 还能一体大压铸吗", "RidePropel 作者回复评论（帖子 2）")
add_quote("这是大玩具 不是交通工具", "RidePropel 作者回复“上不了牌”评论")
add_para("这两句话很关键：第一，视频里的车是手工工程样车；第二，品牌自己把它定位为“玩具”，不是交通工具。这既解释了为什么它看起来“能手搓”，也解释了为什么你复刻时不应该把它当道路车辆来要求。", italic=True)

doc.add_heading("1.3 工程样车 vs 量产渲染：你该抄哪个", level=2)
add_table(["维度", "工程样车（帖子 2/3 视频）", "量产设计（帖子 1 渲染）", "本手册建议"],
          [
              ["车架", "铝盒/板 + 外露结构，更像手工焊接/螺栓", "主梁式一体壳，外观更干净", "做“可修”的螺栓/焊接混合结构；外观做盖板"],
              ["座垫", "简单坐垫/木板", "宽体皮质鞍座，带后靠", "买现成 ATV/鞍座；先保证坐姿，再谈外观"],
              ["车头", "外露铝盒、前叉、车把", "折叠/可拆头管，机构复杂", "先用 4×M8 螺栓可拆；不要自制折叠锁"],
              ["后悬挂", "外露弹簧/连杆", "双 A 臂 + 白色弹簧，集成在车架", "用双 A 臂，但硬点要按你的轮距/行程重算"],
              ["电池", "前部铝盒", "主梁内部", "电池放主梁/前盒，必须防火、可拆卸、可检查"],
              ["外观", "粗糙、可改", "完整、可量产", "先做“能骑的工程样车”，再做“量产风”外壳"],
          ],
          widths=[2.6, 5.2, 4.7, 5.0], font_size=8.5)

add_callout("一句话",
            "你要复刻的是“三角兽”的体验：低坐、前胖胎、后双小轮、能压弯、能拆。不要一开始就追求“和渲染图一模一样”的折叠头管和一体壳；那会把一个周未项目变成半年工程。",
            "info")

# =============================================================================
# 2. FACTS / INFERENCES / ASSUMPTIONS
# =============================================================================
doc.add_heading("2. 事实、推导、假设：把话说清楚", level=1)
add_para("做复刻最怕“把营销参数当工程参数”。下面三层分开：品牌明确说的、我从数据推的、我为了建模不得不假设的。")

doc.add_heading("2.1 品牌明确给过的参数", level=2)
add_table(["项目", "数值", "来源", "备注"],
          [
              ["轮数", "3 轮（1 前 + 2 后）", "帖子 1", "三角形布局"],
              ["侧倾角", "26°", "帖子 1", "品牌宣称；未给测试条件"],
              ["后轮", "独立悬挂，始终垂直贴地", "帖子 1", "双 A 臂 + 弹簧的渲染"],
              ["功率", "3500 W", "帖子 1", "未说峰值/连续、总额/单电机"],
              ["极速", "55 km/h", "帖子 1", "未说骑手体重、路面、电量"],
              ["电池", "1260 Wh", "帖子 1", "未说电压/串并/电芯"],
              ["续航", "60 km", "帖子 1", "未说速度/载重；大概率不是 55 km/h 下"],
              ["前叉", "双液压前叉，软硬可调", "帖子 1", "帖子 3 说可锁死/多段阻尼"],
              ["传动", "双电机齿轮箱", "帖子 1", "未说轮毂/中置、是否同一型号"],
              ["细节", "NFC 钥匙、液晶仪表、车头快拆、后桥配件接口", "帖子 1", "量产设计有折叠车身"],
          ],
          widths=[2.6, 5.2, 3.4, 4.8], font_size=8.7)

doc.add_heading("2.2 我基于数据做的推导", level=2)
add_bullets([
    "电池：1260 Wh / 50.4 V = 25 Ah。21700 电芯 5 Ah、3.6 V，14S5P = 14×3.6×5×5 = 1260 Wh。所以“14S5P、21700 50S、25 Ah、80A BMS”是最顺的组合假设；实际可能用 50G/其他电芯，也可能 13S6P 方案。",
    "电机：3500 W 总额 → 2×1750 W 最合理；也可能是 2×1700 W 或其他标称。对应 50.4 V，满载电流约 69 A；所以主保险 80A、电池 BMS 80A、主线路 8AWG 是合理起点。",
    "速度：10 寸后轮（Ø254 mm）在 55 km/h 时约 1149 rpm；若减速比 5:1，电机约 5745 rpm。要选高转速绕组/齿轮减速，不能随便买一个 10 寸直驱轮毂就以为能到 55。",
    "续航：60 km / 1260 Wh = 21 Wh/km。这在 25 km/h、轻载、平路是可能的；在 55 km/h、3500 W 满载时约 63.6 Wh/km，理论只能跑约 20 km。所以 55 km/h 与 60 km 不是同一工况。",
    "侧倾：后轮距按 640 mm 估，26° 时左右轮高度差约 281 mm，即每侧约 140 mm 行程。这个量级需要长行程双 A 臂；视频里的小轮/短行程很可能到不了 26° 的“全程保持贴地”，或者需要更宽轮距/更复杂机构。",
])
add_callout("不要被“3500W / 55km/h / 60km”带节奏",
            "这三个数字可能分别来自不同工况。买车/买电机时，要看连续功率、峰值电流、电池持续放电能力、控制器限流、电机额定转速。把它们同时拉满，电池、控制器和电机都会热。本手册按“14S5P 50S + 80A BMS + 2×40A 控制器”设计，但这是工程假设，不是原厂确认。",
            "warn")

doc.add_heading("2.3 为了建模不得不做的假设", level=2)
add_table(["项目", "本手册假设", "为什么", "你必须怎么验证"],
          [
              ["前轮", "20×4.0，Ø572 mm，宽约 100 mm", "按渲染图比例和胖胎常识；p1/p2 都像 20 寸", "买胎后量外径；若用 26×4.0，前叉/头管全部要改"],
              ["后轮", "10×3.0，Ø254 mm，宽约 78 mm", "渲染图后轮约为前轮的 0.44 倍；评论区也说“后轮小”", "量实际轮毂电机外径/轮胎；10 寸和 12 寸差别很大"],
              ["轴距", "1150 mm", "按前轮直径/侧视图比例估", "用实车或纸板模型确认；轴距影响高速稳定"],
              ["后轮距", "640 mm", "按渲染图比例 + 座宽 450 mm 留间隙", "轮毂电机开档/半轴长度决定；不要硬加长 A 臂"],
              ["座高", "约 550 mm（坐垫上沿）", "低坐姿 + 电池主梁高度", "按你的腿长/脚踏位置调整；太低会磕地"],
              ["车把高", "约 1050 mm", "按前叉/头管 68° 估算", "用把立/车把调节；注意前叉行程压缩"],
              ["头管角/拖曳距", "68° / 约 65 mm", "自行车/摩托车的稳定范围", "用实车角度尺；拖曳距太小会抖，太大转向重"],
              ["重量", "45–55 kg（不含骑手）", "电池 6–7 kg + 电机/轮 12–15 kg + 车架 12–15 kg...", "装完称重；重量分布会影响刹车/悬挂"],
              ["车架材料", "6061-T6 铝，或 25×25×2.5 钢管", "工程样车像铝；钢更易焊但重", "按你的焊接能力选；铝焊需要专业"],
              ["后悬挂", "双 A 臂、约 100 mm 行程、200–250 lb/in 弹簧", "按渲染图 + 130 kg 总重估算", "必须做静态下沉量/满载测试；不要照搬"],
          ],
          widths=[2.4, 5.0, 4.8, 4.3], font_size=8.4)

doc.add_heading("2.4 我找不到、你必须自己补的", level=2)
add_para("截至 2026-12-19，我查了品牌官网、公开搜索、小红书账号和评论区，没有找到以下任何一项：")
add_bullets([
    "原厂 CAD/STEP/STL、三视图、装配图、零件爆炸图。",
    "轴距、轮距、座高、头管角、前叉长度、后悬挂硬点、弹簧磅数、行程、离地间隙。",
    "电池串并/电芯型号/BMS、电机型号/kV/齿轮比、控制器型号/限流、线束定义。",
    "前叉/刹车/仪表/转把的具体品牌型号。",
    "整车重量、最大载重、测试标准、量产时间、售价。",
])
add_para("所以，如果你要真正的“1:1”，只有三条路：① 买一台/借一台实车测绘；② 问品牌要工程资料（基本不会给）；③ 请机械工程师按实物/图片做逆向设计。靠图 + 视频，只能做到“比例/架构/外观接近”，做不到“每个孔位一样”。", bold=True)

add_callout("如果你在网上看到“三角兽原厂图纸/套件”",
            "先让对方证明：是否原厂授权、是否有完整尺寸/材料/热处理/焊接/测试报告、是否能提供实物公差。没有这些，大概率是把公开图片 AI 生成或拼出来的“图纸”。不要为“1:1 图纸”付大钱。",
            "warn")

# =============================================================================
# 3. THREE ROUTES
# =============================================================================
doc.add_heading("3. 三条路线：先跑起来，再接近原版", level=1)
add_para("我不建议你直接做“性能复刻”。下面三条路线的目标、难度和退出点都不同，选一条最适合你的。")

add_table(["路线", "目标", "动力/电池", "后悬挂", "车架", "预算", "难度", "时间"],
          [
              ["A 验证车", "能骑、能学、能拆", "2×500–1000W；48V 15–20Ah", "二手四轮滑板后桥，或简单摆臂/硬轴", "拼装/焊接，前叉可拆", "¥4,500–14,000（按需～全选）", "★★", "4–6 个周末"],
              ["B 接近原版", "外观/坐姿/悬挂接近", "2×1500W；14S5P 50S 1260Wh", "自制双 A 臂，约 100 mm 行程，限 20°", "6061-T6 主梁 + 后副车架", "¥13,000–28,000（按需～全选）", "★★★★", "2–4 个月"],
              ["C 性能复刻", "55 km/h / 26° 目标", "2×1750W；80A BMS；高倍率电芯", "长行程双 A 臂，重新设计硬点/弹簧/阻尼", "专业焊接/CNC，疲劳/制动/热测试", "¥25,000–40,000+", "★★★★★", "6–12 个月"],
          ],
          widths=[2.2, 3.2, 4.2, 4.2, 3.6, 2.6, 1.2, 1.7], font_size=8.2)

add_callout("我的建议",
            "先做 A。A 不是“玩具的简化版”，而是让你学会：前叉/头管几何、刹车、电池/控制器、后轮/电机、座椅/脚踏、试骑。做完 A，你再看 B，会知道自己真正想要什么。B 的很多件（前轮、前叉、刹车、仪表、电池）可以在 A 上先用，不是浪费。C 只有在 B 经过专业检查后才考虑。",
            "safe")

doc.add_heading("3.1 路线 A：用二手四轮电动滑板做“后桥捐赠者”", level=2)
add_para("这是最快、最适合零基础的一条路。核心思路：买一台带后轮独立悬挂、双电机、电池/控制器/遥控完整的二手四轮电动滑板，拆掉前桥，保留后桥和电子件，在前面加一个单前轮前叉和座椅。")
add_bullets([
    "优点：后悬挂、双电机、电池、控制器、遥控都是现成的，省掉最难的工程；能先骑起来。",
    "缺点：后轮距偏窄（多数板约 450 mm）、外观不像、座椅/前叉载荷要重新校核；需要切割/焊接/加固。",
    "适合：预算约 ¥5k–14k、想快速体验、愿意接受“先丑后美”的人。",
])
add_para("推荐捐赠车（二手/闲鱼）：Propel Endeavor 2/3 系列（UIS 后悬挂、双电机、木/复合板）、Ecomobl 同类、Baja 同类；关键是“后轮独立悬挂 + 双电机 + 电池/控制器完整 + 有遥控 + 有前桥安装孔”。", bold=True)
add_callout("捐赠车不是“拆前轮就行”",
            "拆掉前桥后，车架前部失去了原来的支撑；你要用一个钢制前副车架，把前叉头管和原前桥安装孔/主梁连起来，让前轮载荷走副车架，而不是只压在板面上。前副车架最好用 4–6 mm 钢板/25 mm 方管，螺栓 + 焊接；焊工要能保证头管角度。",
            "warn")

doc.add_heading("3.2 路线 B：自制主梁 + 双 A 臂", level=2)
add_para("目标：外观/坐姿接近渲染图 1/2，但保留工程样车的“可修”思路。")
add_bullets([
    "主梁：60×40×3 mm 铝方管（或 40×40×2 mm 钢管），内部放 14S5P 电池；端部焊/螺栓头管和后副车架。",
    "前叉：20 寸胖胎避震叉；如果最终要 55 km/h，换更强的前叉（至少 32 mm 内管、双碟/四活塞级别，或摩托前叉），不要用普通自行车叉。",
    "后悬挂：双 A 臂 + 两支 100 mm 行程线圈避震；先按 20° 限位做，验证后再加。",
    "座垫：ATV/鞍座，座高 520–560 mm；脚踏前置，保证腿能伸直又不会磕前轮。",
    "先做滚动底盘（无动力）→ 再上电池/控制器 → 再做外壳。",
])

doc.add_heading("3.3 路线 C：性能复刻（不推荐作为第一台）", level=2)
add_para("目标 55 km/h / 26°。这不是“B + 更大电机”那么简单：")
add_bullets([
    "车架要按 55 km/h 的制动/颠簸载荷做强度/疲劳；头管、前叉、后悬挂、轮轴、刹车都要重新校核。",
    "电池要 80A 持续放电；主线 8AWG；接插件/保险/急停/预充/绝缘都要按电动车标准。",
    "刹车要能在 55 km/h 反复制动；单前碟 + 小后碟/电子刹不够。",
    "26° 侧倾需要约 140 mm/侧行程（640 mm 轮距）；要重新设计硬点、弹簧、阻尼、限位、轮胎间隙。",
    "需要专业焊工/机械工程师/试车场地；不要在家里“试一下”。",
])
add_callout("如果你一定要做 C",
            "把它当一个小型工程项目：先做载荷/制动/热计算，再出 2D 图、3D 模型、焊接工艺、检验清单；找一个有摩托车/卡丁车经验的人做顾问；在封闭场地做低速 → 中速 → 高速的阶梯测试。不要直接“买 3500W 套件 + 焊个架子”就上路。",
            "warn")

page_break()

# =============================================================================
# 4. PARAMETERS
# =============================================================================
doc.add_heading("4. 参数与计算：尺寸、电池、速度、悬挂", level=1)
add_para("这一章是“为什么这样选”，不是“你必须照抄”。所有数字都标注了来源/假设。")

doc.add_heading("4.1 本手册概念模型的主要尺寸", level=2)
add_table(["项目", "数值", "说明"],
          [
              ["整车长", "约 1556 mm（不含防翻尾轮）；约 1691 mm（含尾轮）", "前轮胎前缘到后轮胎后缘/尾轮后缘"],
              ["整车宽", "约 720 mm", "车把宽；后轮距 640 mm + 胎宽"],
              ["整车高", "约 1130 mm", "地面到仪表/车把上沿"],
              ["轴距", "1150 mm", "前轴到后轴"],
              ["后轮距", "640 mm", "两后轮中心距"],
              ["座高", "约 550 mm（坐垫上沿）；靠背上沿约 600 mm", "按本模型"],
              ["离地间隙", "约 160 mm", "最低 A 臂/车架处；实际以你的车为准"],
              ["前轮", "20×4.0，Ø572 mm，宽约 100 mm", "胖胎；碟刹"],
              ["后轮", "10×3.0，Ø254 mm，宽约 78 mm", "轮毂电机；左右各一"],
              ["头管角", "约 68°", "可调；影响拖曳距/转向"],
              ["拖曳距", "约 65 mm", "按 286 mm 半径、45 mm 叉偏移算"],
              ["前叉行程", "约 100–120 mm", "视频说可锁死/多段阻尼"],
              ["后悬挂行程", "概念约 100 mm", "26°目标需更大，见 4.5"],
              ["整车重量", "约 45–55 kg（不含骑手）", "估算；装完称重"],
          ],
          widths=[3.3, 7.4, 5.5], font_size=8.8)

add_image(os.path.join(OUT, "三角兽_尺寸示意_侧视.png"), width_cm=16.0,
          caption="图 6  本手册概念模型的侧视尺寸图。单位 mm；基于公开图片的比例估算，不是原厂图纸。")

doc.add_heading("4.2 电池：1260 Wh 怎么来的", level=2)
add_para("先算电压/容量：1260 Wh ÷ 50.4 V = 25 Ah。21700 电芯 5 Ah、标称 3.6 V，14 串 5 并：")
add_para("14 × 3.6 V × 5 并 × 5 Ah = 1260 Wh", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_bullets([
    "14S5P = 70 节 21700；标称 50.4 V，满电 58.8 V，25 Ah。",
    "50S 电芯 5P 的持续放电能力很强（单节 25A 左右），做 80A BMS 没问题；但电池包还要看镍片/铜排/线径/散热。",
    "3500 W ÷ 50.4 V ≈ 69.4 A；按 80A 持续设计，留一点余量。主保险 80A、主正 8AWG、相线 12AWG。",
    "如果你用 13S（46.8 V 标称，54.6 V 满电），电流会到约 75 A；控制器/充电器/仪表都要按 13S 重新配，不能混用 14S 充电器。",
    "不要用“容量够大但放电不够”的电芯；不要买不明来源的二手电池；不要自己点焊，除非受过训练。",
])
add_callout("电池是这台车最危险的部分",
            "买成品包：要求 14S5P 21700 50S、80A BMS、带容量测试、带温度保护、带合格充电器；确认插头极性。充电在通风、远离可燃物的地方；用防火袋；不要整夜充；不要摔/压/进水。",
            "warn")

doc.add_heading("4.3 速度：55 km/h 需要多少转速", level=2)
add_para("10 寸后轮（Ø254 mm）周长约 0.798 m。55 km/h = 15.28 m/s。")
add_para("轮速 = 15.28 ÷ 0.798 × 60 ≈ 1149 rpm", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("如果轮毂电机内部齿轮比 5:1，电机约 5745 rpm。买电机时要问“额定转速/减速比/绕组”，不要只看“10 寸 1750W”。")
add_para("同样，3500 W 在 55 km/h 产生的驱动力约 F = P/v = 3500 ÷ 15.28 ≈ 229 N；对 130 kg 总重，扣除滚阻/风阻后仍有加速余量。但这要求电池/控制器能持续给到 69A，且电机在高速区效率不崩。")

doc.add_heading("4.4 续航：60 km 和 55 km/h 通常不能同时成立", level=2)
add_table(["工况", "估算功率", "估算能耗", "1260 Wh 理论续航"],
          [
              ["20 km/h 轻载平路", "约 250 W", "约 12.5 Wh/km", "约 100 km（理想）"],
              ["25 km/h 平路", "约 400–500 W", "约 20 Wh/km", "约 60 km"],
              ["35 km/h 平路", "约 900 W", "约 26 Wh/km", "约 48 km"],
              ["45 km/h 平路", "约 1800 W", "约 40 Wh/km", "约 31 km"],
              ["55 km/h 满功率", "约 3500 W", "约 64 Wh/km", "约 20 km"],
          ],
          widths=[5.0, 3.2, 4.0, 4.0], font_size=8.8)
add_para("这张表是“平路、无风、75 kg 骑手、理想效率”的粗算，不是实测。它解释了为什么品牌说“续航 60 km”不可能是 55 km/h 全程。你得按自己的体重、路面、轮胎、风阻、加减速习惯去实测。", italic=True)

doc.add_heading("4.5 侧倾 26°：需要多少悬挂行程", level=2)
add_para("按后轮距 640 mm 算，车身侧倾 θ 时，左右轮接地点的高度差约为：")
add_para("Δh = 640 × sin(θ)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_table(["侧倾角", "左右高度差", "每侧约需行程", "说明"],
          [
              ["10°", "111 mm", "±56 mm", "容易做到；先从这里试"],
              ["15°", "166 mm", "±83 mm", "普通长行程双 A 臂可做"],
              ["20°", "219 mm", "±110 mm", "本手册建议的首台限位"],
              ["26°", "281 mm", "±140 mm", "需要长行程/更宽轮距/更复杂机构"],
          ],
          widths=[2.8, 3.6, 4.0, 6.0], font_size=8.8)
add_para("本手册的 3D 模型只是“外观/比例模型”，没有做 26° 的运动学验证。它的后悬挂看起来像双 A 臂，但硬点、行程、弹簧都没有按 26° 校核。你要做 26°，必须重新画硬点、做运动学/干涉检查、换更长行程的避震，并加限位。", bold=True)
add_callout("首台车建议",
            "把限位带/限位块先设在 20°（每侧约 110 mm），甚至 15°。让车先能安全地“压弯”，再逐步增加。不要因为品牌写 26° 就把限位拆了。",
            "warn")

doc.add_heading("4.6 前叉几何：68° 与 65 mm 拖曳距", level=2)
add_para("拖曳距（trail）决定直线稳定/转向手感。近似公式：")
add_para("trail = (R × cos(头管角) − 叉偏移) ÷ sin(头管角)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("R = 286 mm（20×4.0 半径），头管角 68°，叉偏移 45 mm：trail ≈ (286×0.375 − 45) ÷ 0.927 ≈ 67 mm。", bold=True)
add_bullets([
    "头管角更小（更斜）→ trail 更大 → 直线稳、转向重。",
    "头管角更大（更陡）→ trail 更小 → 转向轻、容易抖。",
    "前叉偏移/轮径变化都会改 trail；换前叉/换胎后要重新量。",
    "55 km/h 不建议用“快拆折叠头管”；头管/前叉连接必须是专业焊接/螺栓 + 防松。",
])

doc.add_heading("4.7 后悬挂弹簧：一个起点，不是答案", level=2)
add_para("按 130 kg 总重、后轴 65% 载荷、两支弹簧、30 mm 下沉量估算：")
add_bullets([
    "后轴载荷 ≈ 84.5 kg；每轮 ≈ 42.3 kg。",
    "轮端弹簧刚度 ≈ 42.3 × 9.81 ÷ 0.03 ≈ 13.8 N/mm。",
    "若减震器运动比约 0.65，弹簧刚度 ≈ 13.8 ÷ 0.65² ≈ 32.7 N/mm ≈ 187 lb/in。",
    "100 kg 骑手时约 216 lb/in。起点可取 200–250 lb/in、100 mm 行程、带回弹/压缩可调。",
    "最终以静态下沉量 25–30%、满载不触底、单边过坎不弹跳为准。",
])
add_callout("悬挂不是“越软越舒服”",
            "太软：压弯时车身滚太多、容易触底、转向发飘；太硬：小颠簸抓地差、后轮跳。先调预载/下沉量，再调回弹，再调压缩；一次只改一项。",
            "info")

# =============================================================================
# 5. BOM / PROCUREMENT
# =============================================================================
doc.add_heading("5. 配件清单与采购：钱花在哪", level=1)
add_para("完整清单在随附的 Excel《三角兽配件清单.xlsx》里，包含接近原版 BOM、入门验证车 BOM、工具、二手检查、测量记录、测试记录、3D 打印、搜索词。这里只讲“决定成败的件”和“怎么买”。")

doc.add_heading("5.1 决定成败的 12 类件", level=2)
add_table(["类别", "规格要点", "为什么关键", "参考价（¥）"],
          [
              ["后轮毂电机 ×2", "10 寸、48V、1750W、齿轮减速、带碟刹座、同型号同绕组", "决定极速/扭矩/能否装碟刹；两个电机不一致会跑偏", "600–1,000/个"],
              ["电池", "14S5P 50S、50.4V、25Ah、1260Wh、80A BMS", "决定续航/放电能力/安全；不要二手不明包", "2,200–3,500"],
              ["控制器 ×2", "48V 40A 正弦波，带刹车断电/霍尔", "决定电流/平顺性/保护；必须和电机匹配", "250–450/个"],
              ["前轮/前叉", "20×4.0 胖胎 + 20 寸避震叉，135 mm 开档，碟刹", "决定前脸/转向/制动；55 km/h 要更强叉", "800–1,800/套"],
              ["前油刹", "Shimano MT200 类，180 mm 碟", "前轮主要制动力；不能省", "250–450/套"],
              ["后悬挂", "双 A 臂 + 2 支 100 mm 行程线圈避震", "决定“压弯”体验；硬点/弹簧要调", "1,500–3,000"],
              ["主梁/车架", "6061-T6 或 25×25×2.5 钢管；主梁内放电池", "承载/刚度/安全；必须专业焊接", "500–1,500（材料）"],
              ["头管/前副车架", "1-1/8 英寸头管、双剪切支架、4×M8/M10", "最容易被低估的受力点；必须加强", "500–1,500（加工）"],
              ["座椅/脚踏", "ATV/宽鞍座，座高 520–560 mm，前置脚踏", "坐姿/重心/舒适；太低会磕地", "300–800"],
              ["刹车断电/油门", "拇指油门 + 刹把断电开关", "安全底线；没有它不要下地", "100–250"],
              ["主保险/急停", "80A 保险 + 急停/空气开关", "短路/失控的最后一道保护", "100–250"],
              ["线束/接插件", "8AWG 主、12AWG 相、16–18AWG 信号；XT90/MR60", "发热/短路/接触不良的主要来源", "200–400"],
          ],
          widths=[3.0, 6.0, 5.0, 3.2], font_size=8.3)

doc.add_heading("5.2 三条路线的预算", level=2)
add_table(["路线", "包含", "不含", "参考总价（¥）"],
          [
              ["A 验证车", "二手四轮滑板（后桥/电机/电池/ESC/遥控）、前轮/叉/刹车、前副车架、座椅/脚踏、线束/保险", "完整工具、场地、运费；部分加工/3D 打印视方案", "4,500–14,000"],
              ["B 接近原版", "BOM 主要件、电池、前后刹车、定制车架/A 臂、避震、仪表/NFC、外包焊接", "完整工具、场地、运费；喷漆/阳极视方案", "13,000–28,000"],
              ["C 性能复刻", "更大电机、80A 电池、长行程悬挂、专业焊接/CNC、制动/热测试", "工程师费用、测试场地、保险", "25,000–40,000+"],
          ],
          widths=[2.8, 8.0, 4.2, 3.0], font_size=8.6)
add_para("价格是 2026 年 12 月淘宝/闲鱼/1688 的粗略区间，不含运费和返工。原品牌没有公开售价；如果量产价低于你的 DIY 总价，买成品可能更划算，也更安全。", italic=True)
add_para("Excel BOM 全选/高配（含部分安全件/加工/可选件）合计：A 约 ¥7,150–14,100、B 约 ¥12,960–27,950；上表是“按需～全选”的粗略范围，不含完整工具/运费。A 路线假设捐赠车的电池/ESC/遥控可用。", size=9, color=GREY, italic=True)

doc.add_heading("5.3 二手件：能买和不能买", level=2)
add_table(["可以买二手", "检查什么", "不建议买二手"],
          [
              ["前轮/前叉/车把/把立", "前叉内管划痕/漏油、开档、舵管长度、碟刹座、轮圈偏摆", "有裂纹/弯曲的前叉、舵管被截太短"],
              ["轮毂电机", "轴承/轴直不直、相线/霍尔、轮圈偏摆、轮胎、碟刹座、防水", "轴弯、进水、线束破皮、两个型号不一致"],
              ["刹车", "刹把行程、油管长度、夹器活塞、来令片、碟片厚度", "漏油、活塞卡死、油管裂"],
              ["座椅/车把/脚踏", "底板/焊点、尺寸、表面", "底板裂、塑料老化"],
              ["捐赠车（四轮板）", "电池电压/充电、遥控/ESC、后桥悬挂轴承、板面裂纹、前桥孔", "电池鼓包/不明、板面断裂、进水"],
              ["电池", "——强烈不建议——", "任何来源不明、无 BMS/容量测试、鼓包/进水/摔过的锂电"],
          ],
          widths=[4.2, 7.2, 5.0], font_size=8.4)
add_callout("电池只买新的、可测试的",
            "“二手 1260Wh 只要 800 元”这种交易，风险远大于省钱。锂电池一旦内短路，起火很快；你省下的钱不够买保险。买成品包要求：容量测试、BMS 参数、充电器匹配、插头极性、保修。",
            "warn")

doc.add_heading("5.4 先买什么，后买什么", level=2)
add_numbered([
    "先买测量工具（卡尺/卷尺/角度尺），做纸板/1:8 模型；不要先买电机。",
    "先买前轮/前叉/头管/车把；确定前脸几何和坐姿。",
    "再买座椅/脚踏；坐上去试，调整轴距/座高。",
    "再买后轮电机/后悬挂；确认轮距/行程/轮胎间隙。",
    "最后买电池/控制器/仪表；因为电池/控制器必须跟电机电压/电流/霍尔匹配。",
    "任何电气件到货后，先拍照/量尺寸/查线序，再装车。",
])
add_callout("不要一次买齐",
            "先买“会决定其他件尺寸”的东西（轮、叉、座、电机），再买电气件。否则很容易出现“电池装不进主梁”“电机轴径和支架不符”“前叉舵管长度不够”的返工。",
            "info")

doc.add_heading("5.5 下单前问卖家的 10 个问题", level=2)
add_bullets([
    "电机：额定电压/功率、空载转速、减速比、额定/峰值电流、轴径/轴长、开档、碟刹座、霍尔/相线颜色、防水等级。",
    "电池：串并/电芯型号/容量、BMS 持续/峰值电流、尺寸/重量、充电器、插头、是否带容量测试/保修。",
    "控制器：额定/峰值电流、是否正弦波、是否支持刹车断电/霍尔、限流可调、接线图。",
    "前叉：轮径、开档、舵管长度/直径、行程、锁死/阻尼、刹车座、最大轮胎宽度。",
    "刹车：车型、油管长度、夹器安装孔距、碟片直径、来令片类型。",
    "轮毂电机：轮胎规格、轮圈材质、是否带胎、是否支持 10 寸/12 寸。",
    "仪表：电压、是否支持 NFC/防盗、通讯协议、是否配控制器。",
    "座椅：尺寸、安装孔位、材质、是否防水。",
    "车架加工：材料牌号、壁厚、焊接方式、平面度/角度公差、是否提供检验。",
    "运费/退换：电池/电机能否退、包装/运输保险。",
])

# =============================================================================
# 6. MODEL / DRAWINGS
# =============================================================================
doc.add_heading("6. 模型与图纸：从 0 到能看懂", level=1)
add_para("你不需要先成为 CAD 高手才能做车；但你需要会看尺寸、会做模板、会跟加工店沟通。本章给你：① 本手册提供的文件；② Blender 从零操作；③ 怎么从参考图建自己的模型；④ 去哪找参考；⑤ 怎么找人做 1:1。")

doc.add_heading("6.1 本手册提供的文件", level=2)
add_table(["文件", "用途", "注意"],
          [
              ["三角兽_概念模型.blend", "Blender 5.x 可打开的可视化模型；可旋转/隐藏/改材质/渲染", "单位米；分件；不是结构验证"],
              ["三角兽_1比8_展示模型.stl", "1:8 展示模型，单位 mm；约 176 mm（不含尾轮）/ 211 mm（含尾轮）", "用于 3D 打印/摆件；不要放大当车架"],
              ["三角兽_1比8_分件/*.stl", "前轮/后轮/前叉/车把/车架/座椅/后悬挂/尾轮", "分件打印后胶合；支撑/摆放见附录"],
              ["三角兽_尺寸示意_侧视.png", "侧视尺寸图", "概念尺寸；加工前复核"],
              ["三角兽_尺寸示意_后视.png", "后视轮距/座宽/悬挂", "概念尺寸；26° 为品牌宣称"],
              ["三角兽_后悬挂示意.png", "双 A 臂原理单侧示意", "不要当硬点图"],
              ["三角兽_后悬挂_纵轴平行四边形.png", "纵轴 pivot + 平行四边形原理", "26° 候选机构；不是硬点图"],
              ["三角兽_接线示意.png", "48V/双电机接线框图", "具体线序以实物说明书为准"],
              ["三角兽配件清单.xlsx", "BOM/预算/测量/测试/搜索词", "可编辑；价格是区间"],
          ],
          widths=[5.0, 7.2, 4.3], font_size=8.5)

doc.add_heading("6.2 先看我们的 3D 模型", level=2)
add_image_grid([
    (os.path.join(OUT, "三角兽_渲染_3比4前.png"), "本模型 3/4 前视：前胖胎、主梁、座、后双轮、双 A 臂、防翻尾轮。"),
    (os.path.join(OUT, "三角兽_渲染_侧视.png"), "本模型侧视：轴距 1150、座高约 550、后置鞍座。"),
    (os.path.join(OUT, "三角兽_渲染_后3比4.png"), "本模型后 3/4：双 A 臂、白色弹簧、后轮近垂直。"),
    (os.path.join(OUT, "三角兽_尺寸示意_后视.png"), "后视尺寸：轮距 640、整宽约 720、座宽约 450。"),
], cols=2, width_cm=7.2)

add_callout("模型定位",
            "这是一个“看起来像、比例接近、能用来讲清楚结构”的概念模型。它不是原厂 CAD，也没有做强度/疲劳/运动学/热分析。你可以用它做 1:8 打印、拍图、给加工店看结构；但不能把 1:8 STL 放大到 1:1 直接骑。",
            "warn")
add_para("当前 3D 模型已按量产侧视调整：去掉前大盒、加三角头管支架/折叠铰链、长鞍座、PROPELEV 字样；后悬挂仍是双 A 臂外观。模型上的 PROPELEV 字样仅作外观对照；内部代号 TRI-3。若你是 187cm/90kg 骑手，请按程序“骑手”页：座高 580–640、车把 1100–1180、座-脚踏 740–800、轴距 1200–1300、座宽 460–500；总重约 140kg、弹簧约 201 lb/in。", size=9, color=GREY, italic=True)

doc.add_page_break()
doc.add_heading("6.3 Blender 零基础：先会这 10 个操作", level=2)
add_para("推荐用 Blender 5.x（免费，Windows/macOS）。打开《三角兽_概念模型.blend》后，先不要急着建模，先玩一遍：")
add_table(["操作", "快捷键/位置", "用途"],
          [
              ["旋转视角", "鼠标中键拖动", "看模型侧面/后面"],
              ["平移", "Shift + 鼠标中键", "移动视野"],
              ["缩放", "滚轮", "拉近/拉远"],
              ["选择", "鼠标左键", "选零件；Shift 多选"],
              ["移动", "G", "沿 X/Y/Z 移动"],
              ["旋转", "R", "旋转；R X 90 表示绕 X 转 90°"],
              ["缩放", "S", "整体/单轴缩放；S 0.125 缩到 1:8"],
              ["尺寸面板", "N", "看/改位置、旋转、尺寸（米）"],
              ["编辑模式", "Tab", "改顶点/边/面"],
              ["撤销", "Ctrl/Cmd + Z", "后悔药"],
          ],
          widths=[3.0, 5.2, 8.3], font_size=8.8)
add_para("看模型时，用右侧大纲（Outliner）里的集合（Collection）开关：FrontWheel、RearWheel_L/R、FrontFork、Handlebar、Frame、Seat、RearSusp_L/R、WheelieBar。把它们一个个关掉，再打开，你就能理解每个零件的关系。", italic=True)
add_para("想渲染：按 F12；想换相机：点相机图标，或用小键盘 0 进相机视图。想导出 STL：File > Export > STL，选中你要的物体，Scale 保持 1.0（我们的 1:8 文件已经按 mm 导出）。", italic=True)

doc.add_heading("6.4 从参考图建自己的模型：10 步", level=2)
add_numbered([
    "找 4 张参考：正侧、前 3/4、后视、后悬挂特写。把图片导入 Blender（Shift+A > Image > Reference）或放在旁边对照。",
    "定比例：用已知最大尺寸做基准——前轮 20×4.0，Ø572 mm。把图片缩放到前轮直径 = 572 mm（Blender 里 0.572 m）。",
    "画侧视线：用空物体/曲线标出前轴、后轴、头管、座、后悬挂硬点；先不管厚度。",
    "做前轮：圆环/圆柱建轮胎，圆柱建轮圈/花鼓/辐条，碟片用薄圆环。",
    "做前叉：两根圆柱做叉腿，按 68° 头管角摆放；加叉冠、头管、把立、车把。",
    "做主梁：长方体，长度约 920 mm，截面 120×115 mm，从 68° 头管向后下斜约 24°；再加前斜撑/后副车架。",
    "做座：先一个椭圆体占位，再根据坐姿调整；座高 520–560 mm；脚踏放在前方。",
    "做后悬挂：先画上/下 A 臂（4 根杆），再画转向节、轮毂电机、线圈避震；检查轮胎/车架/座椅的间隙。",
    "加细节：仪表、NFC、头灯、尾灯、挡泥板、防翻尾轮、线束；用不同颜色/材质区分。",
    "导出：先导 1:8 STL 打印验证比例；再导 1:1 的 2D 图/STEP 给加工店。",
])
add_callout("建模时最容易犯的错",
            "① 用图片比例直接做承重件；② 忘记轮胎/悬挂在压缩时的间隙；③ 把 1:8 模型放大当 1:1；④ 不做头管/前叉角度检查；⑤ 用 Blender 的“看起来对”代替尺寸。模型是沟通工具，不是检验报告。",
            "warn")

doc.add_heading("6.5 去哪找参考模型/图纸", level=2)
add_para("不要找“三角兽原厂 CAD”（公开渠道没有）。找“同类结构”的参考，学原理和画法；不要直接抄尺寸。")
add_table(["来源", "内容", "怎么用"],
          [
              ["Thingiverse: Timber Leaning Trike", "单前双后、可侧倾的脚踏三轮；有图纸/帖子", "看侧倾几何、头管角度、后轮连接思路"],
              ["Archive.org: iLean front wheel drive trike", "前轮驱动倾斜三轮的早期分享/文件", "看倾斜机构/前叉/车架布局"],
              ["GitHub: BentSim", "OpenSCAD 的躺车/三轮/四轮几何生成器", "生成侧视/俯视蓝图，改轴距/轮径"],
              ["Thingiverse: Trike 2040", "独立悬挂三轮模型", "看双 A 臂/摆臂的模型表达"],
              ["GrabCAD: Tilting cargo trike concept 2.2", "倾斜货运三轮概念 CAD", "看倾斜机构/车架，不是本车"],
              ["Printables: simplest mini4wd double wishbone", "1:32 双 A 臂悬挂模型", "看 A 臂/球头/避震的简化表达"],
              ["US3583727 / US9731785 专利", "单前双后倾斜三轮、便携电动三轮", "看原理/权利要求；不要照抄"],
          ],
          widths=[5.6, 6.0, 4.9], font_size=8.3)
add_para("搜索词：leaning trike、tilting trike、delta trike、reverse trike、electric drift trike、double wishbone suspension、front fork trike、tilting scooter。", italic=True)
add_para("再次提醒：这些是参考，不是本车的 1:1 图。三角兽的轮距/轴距/座高/硬点与它们不同；照抄会做出另一台车。", bold=True)

doc.add_heading("6.6 怎么拿到“1:1”的图", level=2)
add_para("如果你真的想要“一模一样”，唯一可靠的办法是测量实车。步骤：")
add_numbered([
    "找一台实车（买/借/展会/当地车主），在水平地面上放平。",
    "量 20 个关键尺寸：总长/宽/高、轴距、轮距、前轮/后轮直径与宽度、座高、车把高/宽、头管角、前叉长度/偏移、主梁截面、后悬挂硬点坐标、避震眼距/行程、离地间隙、重量。",
    "拍带尺子的照片：正侧、正前、正后、俯视、悬挂特写；用 100 mm 标尺做比例。",
    "用卡尺/角度尺/水平仪；不要只用手机照片。",
    "把这些尺寸填进 Excel 的“测量记录”表，再改 3D 模型。",
    "找机械工程师/加工店出 2D 图/STEP；关键受力件做强度/疲劳校核。",
])
add_para("没有实车，就只能做“比例/架构/外观接近”；这是本手册的定位。请接受这个边界，不要把“概念模型”当成“原厂图纸”。", bold=True)

doc.add_heading("6.7 给加工店/设计师的资料", level=2)
add_bullets([
    "3D：STEP 或 STL（注明单位 mm/比例）；2D：PDF 图（总图/零件图/焊接图）。",
    "材料：6061-T6/钢号/厚度；表面处理；焊接方式；关键尺寸/公差；哪些面要加工。",
    "载荷：整车重量/骑手重量/预期速度/制动/悬挂载荷；不要说“照着做”。",
    "检验：要求提供关键尺寸/焊缝/角度/平面度检查；首件拍照。",
    "不要只发一张截图/渲染图；不要发 1:8 STL 让店“放大”；不要给“差不多就行”的指令。",
])

# =============================================================================
# 7. BUILD STEPS
# =============================================================================
doc.add_heading("7. 制作步骤：从 1:8 到路试", level=1)
add_para("下面按“阶段”写，每个阶段都有目标、动作、退出标准。你可以按自己的时间跳着做，但不要跳过“退出标准”。")

add_table(["阶段", "目标", "大概时间", "退出标准"],
          [
              ["0 准备", "安全/工具/测量/纸板模型", "2–3 天", "有 workspace、PPE、测量记录、纸板/打印模型"],
              ["1 1:8 模型", "验证比例/坐姿/结构", "1 个周末", "打印件能装起来；与参考图比例接近"],
              ["2 滚动底盘", "无动力、能推、能转", "1–2 个周末", "前叉/头管/座椅/脚踏/后桥装好；推车不卡"],
              ["3 后悬挂", "双 A 臂/避震/限位", "2–4 个周末", "全行程无干涉；20° 限位；静态下沉量合理"],
              ["4 电气", "电池/控制器/仪表/灯光", "1–2 个周末", "悬空测试正常；刹车断电；保险/急停有效"],
              ["5 车身", "座/挡泥板/灯/快拆", "1 个周末", "外观完整；拆装不影响安全"],
              ["6 低速路试", "5–20 km/h 试骑", "1–2 个周末", "直线/转弯/刹车/压弯可控；无过热/异响"],
              ["7 调校", "悬挂/刹车/胎压/限速", "持续", "记录每次改动；能稳定重复"],
              ["8 终检", "扭矩/焊缝/线束/刹车/电池", "1 天", "第二人检查；签检查表"],
          ],
          widths=[2.3, 6.8, 2.4, 5.0], font_size=8.4)

doc.add_heading("7.0 阶段 0：准备", level=2)
add_bullets([
    "工作区：通风、干燥、远离可燃物；有灭火器/防火毯；地面平整。",
    "工具：卡尺、卷尺、角度尺、扭矩扳手、内六角/套筒、电钻、角磨机、丝锥、压线钳/热风枪、万用表。",
    "PPE：护目镜、手套、口罩（打磨/喷涂）、耳塞；焊工面罩（如果自己焊）。",
    "测量：先量你手头的前轮/前叉/电机/座椅；填 Excel 的“测量记录”。",
    "纸板/泡沫模型：按 1:1 侧视轮廓切一块，坐上去试；比 3D 打印更便宜。",
    "不要把电池放在工作区充电/存放；充电在独立、通风处。",
])

doc.add_heading("7.1 阶段 1：1:8 模型", level=2)
add_bullets([
    "打印《三角兽_1比8_展示模型.stl》或分件（PLA/PETG，0.2 mm 层，20% 填充，树状支撑）。",
    "分件打印时，前叉/车把/后悬挂的细杆需要支撑；打印后修边/钻孔（用 1.5–2 mm 钻头通孔）。",
    "用胶水/螺丝组装；对照参考图看比例：前轮是否太大/太小、座是否太靠后、车把是否太高。",
    "记录要改的比例：轴距 ±10 mm、座高 ±10 mm、车把高 ±10 mm；不要一次改太多。",
    "这一步不要买电池/电机；只验证“看起来/坐起来”是否对。",
])

doc.add_heading("7.2 阶段 2：滚动底盘", level=2)
add_para("路线 A（捐赠车）：", bold=True)
add_numbered([
    "买一台二手四轮独立悬挂电动滑板；先检查电池电压、遥控、后桥、轮胎。",
    "拆前桥/前轮/前悬挂，保留后桥、电机、ESC、电池、遥控。",
    "把板面按需要的长度切短（如果切碳纤维/木复合板，戴口罩/护目镜；切口做防水/封边）。",
    "用 4–6 mm 钢板/25 mm 方管做前副车架，用原前桥安装孔/主梁固定；焊/螺栓头管，头管角度按 68° 左右。",
    "装前叉/前轮/前油刹/车把；装座椅/脚踏；调整轴距/座高。",
    "推车测试：轮子不擦、前叉不碰、座椅不晃、头管不摇；再进入电气。",
])
add_para("路线 B（自制）：", bold=True)
add_numbered([
    "按 1:1 侧视图切主梁（60×40×3 铝方管或 40×40×2 钢管）；先点焊/夹具定位，不要满焊。",
    "焊/螺栓头管（1-1/8 英寸），保证 68° 左右；前叉/前轮装上试角度。",
    "焊后副车架/座椅支架/脚踏支架；先装座椅/脚踏，坐上去试。",
    "装前轮/前叉/前刹/车把；推车测试。",
    "后桥先做简单硬轴/摆臂（如果路线 B 先做无动力）；双 A 臂留到阶段 3。",
    "所有焊点打磨/检查；铝焊需要专业，钢焊也要看熔深/咬边。",
])
add_callout("头管是“命门”",
            "前叉/头管承受前轮制动和路面冲击；不要只焊在薄板上。用双剪切支架/套管/加强板；焊缝要连续、打磨无咬边；最好用 6 mm 钢板 + 20 mm 轴套。装好后做静态加载（坐上去/压车把）和低速制动测试。",
            "warn")

doc.add_heading("7.3 阶段 3：后悬挂（路线 B）", level=2)
add_numbered([
    "在 3D/纸板上画硬点：上/下 A 臂的内外点、避震上下点、转向节高度；先做单侧，检查全行程。",
    "A 臂：20×2 mm 钢管/6 mm 铝板，做成 V 形；两端用球头/鱼眼 + 双剪切支架；不要用单侧悬臂。",
    "转向节：6 mm 铝板/钢，按轮毂电机轴径/开档做双面夹紧；碟刹夹器座要留。",
    "避震：100 mm 行程、200–250 lb/in 起步；上下安装点要双剪切；加限位带/限位块，先限 20°。",
    "装胎：检查全压缩/全伸张/20° 侧倾时轮胎与车架/座椅/弹簧的间隙；至少 15–20 mm。",
    "调下沉量：骑手坐上去，后轮下沉 25–30%；左右对称；回弹不要弹跳。",
    "试推/压车：两侧同时压、单独压一侧，检查干涉/异响/球头松旷。",
])
add_para("双 A 臂的关键不是“画得像”，而是“硬点”。建议先做可调孔位（多个安装孔），用最软/最保守的设定试，再逐步改。不要一开始就焊死。", bold=True)
add_image(os.path.join(OUT, "三角兽_后悬挂示意.png"), width_cm=14.0,
          caption="图 7  双 A 臂单侧示意。上/下臂长度会影响轮端外倾；首台建议限位 20°。")

doc.add_heading("7.4 阶段 4：电气", level=2)
add_para("先看接线框图，再按实物说明书核对线序。")
add_image(os.path.join(OUT, "三角兽_接线示意.png"), width_cm=13.5,
          caption="图 8  48V/双电机接线框图。注意：这是框图，不是逐针脚接线图；具体以控制器/仪表/电池说明书为准。")
add_ordered_bullets = [
    "电池固定：主梁/前盒内加阻燃垫/泡沫；电池不能晃动/受压；充电口位置要防水。",
    "主回路：电池正极 → 80A 保险 → 急停/空气开关 → 分到两个控制器；主负 → 两个控制器。先不要接电机。",
    "控制器：先接一个控制器/一个电机；相线/霍尔颜色按说明书；电机悬空；上电看转向/异响。",
    "刹车断电：刹把断电开关串到控制器刹车线；测试“捏刹 → 电机停”。",
    "仪表/NFC：按说明书接电压/通讯线；NFC 可串在点火/电门线；不要用 NFC 替代主保险。",
    "灯光：电池 → DC-DC 48V→12V → 灯/喇叭；独立保险；不要直接 48V 进 12V 灯。",
    "线束：8AWG 主、12AWG 相、16–18AWG 信号；所有插头拉一拉、扎带固定；过孔加护套；远离锐边/热源。",
    "首次上电：用限流/保险；轮子离地；手放在急停上；看电池电压/控制器温度；异常立即断电。",
]
add_numbered(add_ordered_bullets)
add_callout("刹车断电是底线",
            "没有刹车断电的车，刹车时控制器还在输出，可能“刹不住/顶牛”。必须在静止/低速测试；不要在没测过刹车断电的情况下坐上去骑。",
            "warn")

doc.add_heading("7.5 阶段 5：车身/座椅/快拆", level=2)
add_bullets([
    "座椅：底板加筋/多点固定；坐上去不晃；座高 520–560 mm；脚踏位置让腿能伸前、膝盖不顶车把。",
    "挡泥板：前挡泥板要在前叉全行程/转向时不碰；后挡泥板要在后悬挂全行程/侧倾时不碰。",
    "快拆车头：先用 4×M8 螺栓 + 安全销/系带；不要自制折叠锁跑高速；每次拆装后检查扭矩。",
    "防翻尾轮：调高度，让它在后轮即将离地时接触地面；不要用尾轮代替刹车/悬挂。",
    "头灯/尾灯：12V，独立保险；尾灯/刹车灯要能区分。",
    "外观：先功能后外观；外壳不要挡散热/维修；电池仓要可打开检查。",
])

doc.add_heading("7.6 阶段 6：低速路试", level=2)
add_para("场地：封闭、平整、无机动车/行人；先确保你拥有/获准使用。不要在公共道路/非机动车道/人行道试车。", bold=True)
add_numbered([
    "静态：轮胎气压、刹车、急停、保险、座椅、头管、悬挂、线束；骑手重量下按压车把/座。",
    "5 km/h：直线、转弯、刹车；听异响；看电机/控制器温度。",
    "10–15 km/h：绕桩/8 字；轻压弯；检查回正/车把抖/后轮跳。",
    "20 km/h：短距离直线/刹车；检查刹车热/距离；不要急加速。",
    "每轮 5–10 分钟停车检查：螺栓、轮胎、刹车、电池/控制器温度、线束。",
    "只有完成 20 km/h 的稳定测试、并通过第二人检查，才考虑更高速度。",
])
add_para("首台车建议限速 20–25 km/h（控制器限流/限速）；把“能骑”而不是“能跑多快”作为第一阶段目标。", bold=True)

doc.add_heading("7.7 阶段 7：调校", level=2)
add_bullets([
    "悬挂：先调下沉量（25–30%），再调回弹（不要弹跳/连续晃），再调压缩（过坎不触底）。",
    "刹车：磨合来令片/碟片；检查刹把行程；不要“一捏到底”。",
    "胎压：按胎侧标注；前胖胎低一点（如 15–20 psi），后小轮高一点（如 25–30 psi）；以抓地/滚阻为准。",
    "转向：检查头管/前叉/轴承间隙；车把不抖、回正；拖曳距/胎压会影响。",
    "限速：控制器限流/速度档；先低档；记录电流/温度。",
    "每次只改一项，写进 Excel 的“测试记录”。",
])

doc.add_heading("7.8 阶段 8：终检", level=2)
add_bullets([
    "扭矩：所有 M6–M12 螺栓按表打扭矩；关键点涂螺纹胶/做防松标记。",
    "焊缝/头管：目视裂纹/咬边；敲击听空鼓；必要时做着色渗透/超声（专业）。",
    "前叉/刹车：无漏油/划痕/松动；刹车油管不磨；碟片不蹭。",
    "电池：电压/充电/插头/保险/防火；容量/温度；不要忽略 BMS。",
    "线束：无裸露/挤压/磨破；过孔护套；插头锁定。",
    "轮胎/轮毂：无偏摆/裂纹/鼓包；辐条/轴承；轴螺母/开口销。",
    "第二人检查：你不一定看得到自己忽略的问题；请一个有电动车/机械经验的人复核。",
])

# =============================================================================
# 8. TEST / MAINTENANCE
# =============================================================================
doc.add_heading("8. 测试、扭矩与维护", level=1)
add_para("这一章是可以打印/照着做的检查表。")

doc.add_heading("8.1 每次骑前 10 项", level=2)
add_bullets([
    "☐ 头盔/护具；封闭场地；无人/车。",
    "☐ 电池电压/插头/保险/急停；充电后静置 10 分钟。",
    "☐ 刹车：捏刹有力、不断线、刹车断电有效。",
    "☐ 轮胎：气压/鼓包/扎钉；轮毂/辐条/轴螺母。",
    "☐ 头管/前叉：无松动/裂纹/异响；把立/车把锁紧。",
    "☐ 后悬挂：无干涉/漏油/松旷；限位带在位。",
    "☐ 座椅/脚踏：不晃/不滑；螺丝紧固。",
    "☐ 线束：不磨/不烫/不卡；插头锁紧。",
    "☐ 油门：回位正常；不开电时推车不“卡顿”。",
    "☐ 试一下：开电前电机不转；开电后低速轻给油；异常立即断电。",
])

doc.add_heading("8.2 每次骑后 6 项", level=2)
add_bullets([
    "电池/控制器/电机温度；有无异味/异响。",
    "螺栓/螺母/开口销；重点看头管/前叉/后悬挂/轴。",
    "刹车/碟片/来令片；油管/接头。",
    "轮胎/轮圈/辐条；扎钉/裂纹。",
    "线束/插头；有无磨破/松动。",
    "清洁/擦干；雨后检查电池仓/插头进水。",
])

doc.add_heading("8.3 扭矩参考（必须核对材质/规格）", level=2)
add_para("下表是 8.8 级碳钢螺栓、干燥/涂少量油的粗略参考；不锈钢/A2-70、铝螺纹、铜/塑料件都要降低或按厂家值。不要用“手腕感觉”代替扭矩扳手。", italic=True)
add_table(["规格", "8.8 级参考（Nm）", "常见位置", "注意"],
          [
              ["M6", "9–12", "小支架/面板/刹车传感器", "铝件/塑料降扭；防松胶"],
              ["M8", "20–25", "车架/座椅/前叉/夹器", "刹车夹器按厂家值；铝螺纹降 30–40%"],
              ["M10", "40–50", "A 臂/避震/轴夹", "关键件用双剪切/锁紧螺母"],
              ["M12", "70–85", "主梁/后轴/头管", "必须按厂家/图纸；做防松标记"],
              ["M14", "110–130", "前轴/后轴（如适用）", "开口销/尼龙锁紧"],
          ],
          widths=[2.4, 4.2, 5.6, 5.0], font_size=8.8)
add_callout("扭矩不是“越紧越好”",
            "铝螺纹/薄壁管容易滑丝；刹车/前叉/轴是安全件，按厂家值。每颗关键螺栓做尼龙锁紧/螺纹胶/防松标记；每次骑前看标记是否错位。",
            "warn")

doc.add_heading("8.4 维护周期", level=2)
add_table(["周期", "项目"],
          [
              ["每次骑前", "第十章的 10 项检查；刹车/轮胎/急停/线束"],
              ["每次骑后", "温度/异响/螺栓/刹车/轮胎/线束"],
              ["每月", "轴承/球头/悬挂/链条（如有）/焊缝/轮胎磨损"],
              ["每 100 km", "扭矩复检；刹车/碟片；轮胎；悬挂下沉量"],
              ["每 500 km", "轴承/球头/线束/插头；电池容量/内阻（如有设备）"],
              ["每 6 个月", "前叉油/避震油（如可维护）；电池健康；焊缝检查"],
              ["长期存放", "电池 30–60%；断开主回路；防潮；定期补电"],
          ],
          widths=[3.5, 13.5], font_size=8.8)

doc.add_heading("8.5 电池安全", level=2)
add_bullets([
    "充电：通风、无易燃物、有人看护；不要在床边/沙发/地毯上充；用防火袋/金属盒。",
    "不要整夜充；不要过充/过放；用匹配充电器；不要混用 13S/14S。",
    "不要摔/压/穿刺/进水；鼓包/发热/异味立即停用并隔离。",
    "存放：30–60% 电量；阴凉干燥；每 2–3 个月补电。",
    "运输：遵守当地法规；不要托运不明电池。",
    "起火：不要用水；用 ABC/锂电灭火器/防火毯；撤离并报警。",
])
add_callout("不要自己点焊电池",
            "除非你受过锂电点焊/绝缘/测试训练，否则不要自己组 1260Wh 包。点焊不良/镍片毛刺/绝缘不足是常见火源。买成品包，并要求容量/内阻/BMS 测试。",
            "warn")

# =============================================================================
# 9. PITFALLS
# =============================================================================
doc.add_heading("9. 常见坑：少花冤枉钱", level=1)
add_table(["坑", "后果", "避免"],
          [
              ["先买 3500W 套件", "车架/刹车/电池跟不上，返工/危险", "先滚动底盘，再电气；先小功率"],
              ["自行车前叉跑 55 km/h", "前叉折断/抖/刹不住", "用摩托/重型胖胎叉；或先限速 25"],
              ["二手不明电池", "起火/容量虚标/保护板失效", "买新成品包；要测试/保修"],
              ["不装主保险/急停", "短路/失控直接烧车/伤人", "80A 保险 + 急停，靠近电池正极"],
              ["没有刹车断电", "刹车时电机还在顶", "必须接；下地前测试"],
              ["PLA 打印承重件", "受热/受力变形/断裂", "承重件用金属；打印只做展示/夹具"],
              ["自制折叠头管", "高速时锁止失效", "4×M8 + 安全销；要快拆找专业设计"],
              ["忽略轮胎/悬挂间隙", "压缩/侧倾时擦胎/抱死", "全行程/20° 干涉检查"],
              ["座太高/太靠后", "重心高/手臂累/前轮不稳", "先纸板/1:8 试坐姿"],
              ["13S 电池配 14S 充电器", "过充/起火", "电压/串数必须一致"],
              ["只看“瓦数”不看转速/减速比", "55 km/h 达不到/电机发热", "问空载转速/减速比/绕组"],
              ["两个电机不同型号", "跑偏/控制器异常", "同型号同绕组同批次"],
              ["不涂螺纹胶/不用锁紧", "震动松脱", "Loctite/尼龙螺母/防松标记"],
              ["在公共道路试车", "违法/事故/扣车", "封闭私有场地；先查当地法规"],
              ["相信“原厂图纸”卖家", "花冤枉钱/被误导", "要证明/授权/测试报告"],
          ],
          widths=[4.2, 6.0, 7.0], font_size=8.4)

add_callout("最后一条",
            "这台车最大的风险不是“做不出来”，而是“做出来太猛、又没验过”。先把 20 km/h 的车做安全，再谈 55。把头盔/护具/封闭场地/刹车断电/主保险当成项目的一部分，不是可选项。",
            "safe")

# =============================================================================
# 10. SOURCING / OUTSOURCING
# =============================================================================
doc.add_heading("10. 采购、二手与外包", level=1)
add_para("你在国内，优先用淘宝/1688/闲鱼；标准和规格以卖家实物为准。下面是可以直接复制的搜索词。")

doc.add_heading("10.1 搜索词", level=2)
add_table(["部位", "淘宝/1688 搜索词", "闲鱼搜索词", "英文搜索词"],
          [
              ["后轮电机", "10寸 轮毂电机 48V 1750W 齿轮减速 碟刹", "10寸 轮毂电机 48V", "10 inch geared hub motor 48V 1750W"],
              ["电池", "14S5P 21700 50S 1260Wh 48V 25Ah 80A BMS", "14S5P 50S 电池", "14S5P 21700 50S 25Ah 1260Wh battery"],
              ["控制器", "48V 40A 正弦波 双电机 控制器 刹车断电", "48V 正弦波 控制器", "48V 40A sine wave dual motor controller"],
              ["前轮/叉", "20寸 胖胎 前轮 20x4.0 碟刹 135mm", "20寸 胖胎 前叉", "20x4.0 fat bike front wheel fork"],
              ["刹车", "禧玛诺 MT200 油刹 180mm", "Shimano 油刹", "Shimano hydraulic disc brake MT200"],
              ["仪表/NFC", "电动车 全彩 液晶 仪表 NFC 48V", "电动车 NFC 仪表", "e-bike color LCD NFC display"],
              ["双 A 臂", "双A臂 独立悬挂 套件 卡丁车", "双A臂 悬挂", "double wishbone suspension kit"],
              ["避震", "100mm 行程 线圈避震 250 lb", "线圈避震 100mm", "100mm coilover shock 250 lb/in"],
              ["座椅", "ATV 座椅 宽 鞍座 皮质", "卡丁车 座椅", "ATV seat saddle"],
              ["防翻尾轮", "卡丁车 防翻轮 尾轮", "wheelie bar 尾轮", "wheelie bar caster wheels"],
              ["加工", "6061 铝焊接 车架 定制", "CNC 铝件 定制", "custom aluminum frame welding CNC"],
              ["3D 打印", "3D打印 服务 SLS/PLA", "3D打印 代打", "3D printing service"],
          ],
          widths=[2.5, 6.5, 4.0, 4.7], font_size=8.2)

doc.add_heading("10.2 二手/捐赠车检查", level=2)
add_bullets([
    "捐赠车：确认后轮独立悬挂、双电机、电池/控制器/遥控完整；量后桥轮距、板面长度、前桥孔位；问电池循环/容量；检查板面裂纹/进水。",
    "轮毂电机：手转顺畅/无卡顿；轴不弯；轮圈不偏摆；相线/霍尔线完整；碟刹座有；轮胎/轴承。",
    "前叉：内管无划痕/锈；锁死/阻尼正常；开档/舵管长度/刹车座；油封不 leak。",
    "刹车：刹把不回弹/漏油；油管够长；夹器活塞；碟片厚度/平整。",
    "电池：优先新；二手必须能检测容量/内阻/BMS，否则不要。",
])

doc.add_heading("10.3 外包加工怎么谈", level=2)
add_numbered([
    "先给加工店看 3D/2D 图；说清楚材料/厚度/焊接/关键尺寸/公差。",
    "要求首件：先做 1 件，拍照/量关键尺寸，确认后再批量/焊接。",
    "焊接：问焊工是否有铝/钢经验；要求连续焊/打磨/检查；不要“点两下就行”。",
    "CNC/激光：给 STEP/DXF；确认单位 mm；问毛刺/倒角/表面。",
    "检验：头管角度、前后轴平行度、轮距、悬挂硬点、平面度；要检验单/照片。",
    "付款：分阶段；不要一次性付全款；保留返工/重做条款。",
    "不要找“只做外观”的店做承重件；不要找“只做铝”的店焊钢。",
])
add_para("如果你不会画图：找机械设计师/工科学生做 1:1 图，预算约 ¥500–3,000（取决于复杂程度）；把参考图、测量数据、目标载荷/速度说清楚。不要让对方“照着照片画”就完事，要有尺寸/材料/公差。", italic=True)

doc.add_heading("10.4 验收电池/电机/控制器", level=2)
add_bullets([
    "电池：量电压（满电 58.8V）；看 BMS 参数；充电；容量测试（如可）；检查插头/线径/保险；外观无鼓包/破损。",
    "电机：手转；量相间电阻（约 0.1–1Ω，视型号；无开路/短路）；霍尔测试（如会）；空载电流/转向。",
    "控制器：按说明书接；限流/刹车断电/霍尔；空载测试；温度。",
    "仪表：电压/速度/里程；轮径参数设置；NFC 配对。",
    "刹车：注油/排气（油刹）；来令片磨合；夹器居中对齐；无蹭碟/漏油。",
])

# =============================================================================
# 11. REFERENCES
# =============================================================================
doc.add_heading("11. 参考来源", level=1)
add_para("以下为你给的链接/品牌公开资料/参考模型/专利。小红书链接的 xsec_token 会过期；如果打不开，可在小红书搜账号“RidePropel电动滑板”或笔记标题。检索日期：2026-12-19。")

doc.add_heading("11.1 你给的链接", level=2)
add_bullets([
    "RidePropel 主页：https://www.xiaohongshu.com/user/profile/65fbdb8c0000000003026b77",
    "《三轮能压弯漂移？这车把我看傻了》图片帖笔记 ID：6b23a2cd000000002903c455",
    "《这么好玩的东西我也要有》视频笔记 ID：6b1ffab200000000280119f2",
    "《三角兽的细节部分》视频笔记 ID：6b213e860000000029012300",
    "《关于三角兽的一些疑问》笔记 ID：6b1a8398000000002a01310a",
    "《每一颗螺丝，涂胶，打扭矩，一个都不能少》笔记 ID：6b17837f0000000025039abd",
])
add_para("我在正文里引用的原品牌画面/字幕，均来自上述帖子；图片仅作研究对比，版权归原品牌/作者。", italic=True)

doc.add_heading("11.2 品牌公开资料", level=2)
add_bullets([
    "PROPEL EV 官网：https://www.ridepropel.com/",
    "ENDEAVOR 3S 规格（4 轮独立悬挂/双电机/电池参考）：https://www.ridepropel.com/electric-skateboard/propel-endeavor-s/",
    "PIVOT 系列（双电机/电池/ESC 参考）：https://www.ridepropel.com/propel-ev/electric-skateboard/pivot-series/",
    "ENDEAVOR 用户手册（上/下控制臂/减震器/转向节结构参考）：http://www.ridepropel.com/wp-content/uploads/2024/04/ENDEAVOR1-MANUAL.pdf",
    "X4S 用户手册（独立悬挂零件名参考）：http://www.ridepropel.com/wp-content/uploads/2024/04/X4S-MANUAL.pdf",
])
add_para("这些资料能支持“后轮独立悬挂/双电机/齿轮箱”的架构判断，但没有“三角兽”的尺寸/零件号/接线。", italic=True)

doc.add_heading("11.3 参考模型/专利", level=2)
add_bullets([
    "Timber Leaning Trike（Thingiverse）：https://www.thingiverse.com/thing:4871525",
    "Timber Leaning Trike（Internet Archive）：https://archive.org/details/thingiverse-4871525",
    "iLean front wheel drive trike（Internet Archive）：https://archive.org/details/thingiverse-4201871",
    "BentSim（OpenSCAD 三轮/四轮几何）：https://github.com/PRouzeau/BentSim",
    "Trike 2040（独立悬挂模型）：https://www.thingiverse.com/thing:48418",
    "Tilting cargo trike concept 2.2（GrabCAD）：https://grabcad.com/library/tilting-cargo-trike-concept-2-2-1",
    "最简单的 mini4wd 双 A 臂（Printables）：https://www.printables.com/model/1102731-simplest-mini4wd-double-wishbone-suspension",
    "US3583727（单前双后、可侧倾三轮）：https://patentimages.storage.googleapis.com/82/9b/df/e2a6880d4dfe00/US3583727.pdf",
    "US9731785（便携电动三轮、前轮毂电机）：https://patentimages.storage.googleapis.com/52/6e/e7/90ecf729206d7b/US9731785.pdf",
])
add_para("这些参考只用于理解“侧倾/双 A 臂/头管/前叉”的原理；不要直接照抄尺寸。", italic=True)

# =============================================================================
# 12. APPENDIX
# =============================================================================
doc.add_heading("12. 附录", level=1)
doc.add_heading("12.1 文件清单", level=2)
add_table(["文件", "说明"],
          [
              ["三角兽复刻手册.docx / .pdf", "本手册（Word 可编辑 / PDF 阅读）"],
              ["三角兽配件清单.xlsx", "BOM、预算、工具、二手检查、测量/测试记录、搜索词"],
              ["三角兽_概念模型.blend", "Blender 可视化模型（米制，分件）"],
              ["三角兽_1比8_展示模型.stl", "1:8 展示模型（mm）"],
              ["三角兽_1比8_分件/*.stl", "分件打印（前轮/后轮/前叉/车把/车架/座椅/后悬挂/尾轮）"],
              ["三角兽_渲染_*.png", "3/4 前/侧/后/顶视渲染"],
              ["三角兽_尺寸示意_侧视.png / 后视.png", "概念尺寸图"],
              ["三角兽_后悬挂示意.png", "双 A 臂原理图"],
              ["三角兽_后悬挂_纵轴平行四边形.png", "纵轴 pivot + 平行四边形原理图"],
              ["三角兽_接线示意.png", "48V/双电机接线框图"],
          ],
          widths=[6.5, 10.5], font_size=8.7)

doc.add_heading("12.2 术语", level=2)
add_table(["术语", "意思"],
          [
              ["侧倾（roll）", "车身绕纵向轴左右倾斜；本车的“压弯”。"],
              ["头管角 / 拖曳距", "转向轴与地面的几何；影响直线稳定/转向手感。"],
              ["叉偏移（offset）", "前叉轴线与前轮轴的相对位置；影响拖曳距。"],
              ["双 A 臂（double wishbone）", "上下两组叉形控制臂 + 转向节；可控制轮端外倾。"],
              ["转向节 / upright", "连接上下 A 臂和轮毂/电机的部件。"],
              ["轮毂电机", "电机在轮圈/轮毂内；本车后轮各一个。"],
              ["齿轮减速", "电机内部/外部的减速机构；提高扭矩、降低转速。"],
              ["BMS", "电池管理系统；过充/过放/过流/温度保护。"],
              ["14S5P", "14 串 5 并；标称 50.4V / 25Ah（用 5Ah 电芯）。"],
              ["Wh", "瓦时；电池能量。1260Wh = 50.4V × 25Ah。"],
              ["主保险", "电池正极出口的过流保护；本手册建议 80A。"],
              ["刹车断电", "捏刹时切断电机输出；安全底线。"],
              ["下沉量（sag）", "骑手坐上后，悬挂被压缩的量；常取行程的 25–30%。"],
              ["回弹/压缩阻尼", "减震器控制弹簧回弹/压缩速度；影响稳定/舒适。"],
          ],
          widths=[4.0, 13.0], font_size=8.7)

doc.add_heading("12.3 单位换算", level=2)
add_bullets([
    "1 inch = 25.4 mm；1 lb/in ≈ 0.175 N/mm；1 psi ≈ 0.0689 bar。",
    "1 km/h ≈ 0.2778 m/s；1 Wh = 1 V × 1 Ah。",
    "1 马力 ≈ 746 W；3500 W ≈ 4.7 hp（峰值/额定要问清楚）。",
])

doc.add_heading("12.4 3D 打印设置（1:8 展示模型）", level=2)
add_table(["项目", "建议"],
          [
              ["材料", "PLA（室内展示）/ PETG（更耐温/耐摔）"],
              ["层高", "0.16–0.20 mm"],
              ["填充", "15–20%；前叉/后悬挂细杆 100% 或更高"],
              ["支撑", "树状/普通支撑；前叉、车把、座椅、后悬挂需要"],
              ["摆放", "轮胎平放/立放均可；细杆尽量沿层高方向减少悬空"],
              ["后处理", "修支撑、钻 1.5–2 mm 通孔、胶水/螺丝组装"],
              ["注意", "仅展示；不能用于承载/骑行；不要放大当车架；导入后自动居中/落床"],
          ],
          widths=[4.0, 13.0], font_size=8.8)

add_callout("最后一句",
            "这台车好玩的地方，不是“参数有多猛”，而是“低坐、前胖胎、后双小轮、能压弯”的那个姿态。先把这个姿态做对、做安全，再谈 3500W。你不需要一次做到“一模一样”；你需要一台能让你学到东西、能安全试骑、能继续改的车。",
            "safe")

doc.add_heading("12.5 免责声明", level=2)
add_para("本手册为个人研究/教育用途，不构成工程、法律、医疗或安全建议。所有尺寸、参数、价格、链接均为估算或公开资料整理，可能存在错误/过时。任何焊接、锂电、制动、载人骑行的决定由你自行承担；请咨询有资质的工程师/律师/当地管理部门。切勿在公共道路、非机动车道、人行道或未经许可的场地骑行。", size=9, color=GREY)

# Save
doc.save(DOCX)
print("SAVED", DOCX)
