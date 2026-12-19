# -*- coding: utf-8 -*-
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付", "三角兽配件清单.xlsx")

FONT = "Microsoft YaHei"
NAVY = "1F3864"
BLUE = "2E5496"
ORANGE = "D95B0E"
LIGHT = "F2F5FA"
WARN = "FFF4E5"
SAFE = "EAF6EE"
INFO = "EAF2FB"
GREY = "666666"

thin = Side(style="thin", color="D0D7E5")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

TITLE_FONT = Font(name=FONT, size=16, bold=True, color="FFFFFF")
HEAD_FONT = Font(name=FONT, size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name=FONT, size=9.5, color="1A1A1A")
SMALL_FONT = Font(name=FONT, size=8.5, color=GREY)
BOLD_FONT = Font(name=FONT, size=9.5, bold=True, color="1A1A1A")
NOTE_FONT = Font(name=FONT, size=9, color="333333")
WARN_FONT = Font(name=FONT, size=9, bold=True, color=ORANGE)
SAFE_FONT = Font(name=FONT, size=9, bold=True, color="1E7A45")

TITLE_FILL = PatternFill("solid", fgColor=NAVY)
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
ALT_FILL = PatternFill("solid", fgColor=LIGHT)
WARN_FILL = PatternFill("solid", fgColor=WARN)
SAFE_FILL = PatternFill("solid", fgColor=SAFE)
INFO_FILL = PatternFill("solid", fgColor=INFO)

CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
LEFT_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)

wb = Workbook()

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def title_block(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=title)
    c.font = TITLE_FONT
    c.fill = TITLE_FILL
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 34
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = NOTE_FONT
    c2.fill = PatternFill("solid", fgColor="F7F9FC")
    c2.alignment = LEFT
    ws.row_dimensions[2].height = 28
    for col in range(1, ncols + 1):
        ws.cell(row=1, column=col).fill = TITLE_FILL
        ws.cell(row=2, column=col).fill = PatternFill("solid", fgColor="F7F9FC")

def header_row(ws, headers, row=3):
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = HEAD_FONT
        c.fill = HEAD_FILL
        c.alignment = CENTER
        c.border = BORDER
    ws.row_dimensions[row].height = 34

def set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def style_data_row(ws, row, ncols, alt=False):
    for i in range(1, ncols + 1):
        c = ws.cell(row=row, column=i)
        c.font = BODY_FONT
        c.alignment = LEFT if i not in (1, 5, 6, 7, 8, 9, 10, 11) else CENTER
        c.border = BORDER
        if alt:
            c.fill = ALT_FILL
    ws.row_dimensions[row].height = 32

def add_status_dv(ws, col, last_row):
    dv = DataValidation(type="list", formula1='"未买,已买,到货,装车,测试,完成,取消"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}4:{col}{last_row}")

def add_priority_dv(ws, col, last_row):
    dv = DataValidation(type="list", formula1='"必须,建议,可选,安全"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}4:{col}{last_row}")

def add_channel_dv(ws, col, last_row):
    dv = DataValidation(type="list", formula1='"淘宝,1688,闲鱼,本地加工,电池商,3D打印,已有,其他"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{col}4:{col}{last_row}")

def add_priority_format(ws, col, last_row):
    rng = f"{col}4:{col}{last_row}"
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="必须"'], fill=PatternFill("solid", fgColor="FDE2D8")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="建议"'], fill=PatternFill("solid", fgColor="FFF2CC")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="安全"'], fill=PatternFill("solid", fgColor="E2EFDA")))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="可选"'], fill=PatternFill("solid", fgColor="EDEDED")))

def add_status_format(ws, col, last_row):
    rng = f"{col}4:{col}{last_row}"
    for val, color in [("已买","E2EFDA"),("到货","DDEBF7"),("装车","FFF2CC"),("测试","FCE4D6"),("完成","C6E0B4"),("取消","F4CCCC")]:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="{val}"'], fill=PatternFill("solid", fgColor=color)))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}4="未买"'], fill=PatternFill("solid", fgColor="EDEDED")))

def page_setup(ws, landscape=True, freeze="A4", filter_ref=None, title_rows="1:3"):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = freeze
    if filter_ref:
        ws.auto_filter.ref = filter_ref
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = title_rows
    ws.page_margins.left = 0.25
    ws.page_margins.right = 0.25
    ws.page_margins.top = 0.4
    ws.page_margins.bottom = 0.4

def note_box(ws, row, ncols, text, kind="info"):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = NOTE_FONT
    c.alignment = LEFT
    c.fill = {"info": INFO_FILL, "warn": WARN_FILL, "safe": SAFE_FILL}.get(kind, INFO_FILL)
    ws.row_dimensions[row].height = 36

# -----------------------------------------------------------------------------
# 00_说明
# -----------------------------------------------------------------------------
ws = wb.active
ws.title = "00_说明"
ws.sheet_properties.tabColor = NAVY
title_block(ws, "三角兽 / TRI-3 复刻 · 配件清单与工程表", "版本 1.0 · 2026-12 · 适用于个人 DIY 研究；不是原厂图纸/套件清单", 8)
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 26
ws.column_dimensions["C"].width = 80
ws.column_dimensions["D"].width = 4

r = 4
items = [
    ("这份表是什么", "配件清单、预算、参数、测量/测试记录、搜索词、参考来源；配合《三角兽复刻手册》使用。"),
    ("先读哪一页", "先读手册第 2 页“阅读前必读”，再读第 3 章“三条路线”。不要一上来买 3500W 套件。"),
    ("怎么用", "1）在 01/02 核对参数；2）在 03/04 选路线并填“状态/我的实际单价”；3）用 07/08 记录测量/测试；4）按 05 备工具。"),
    ("价格口径", "2026 年 12 月淘宝/闲鱼/1688 的粗略区间；不含运费、返工、工具、头盔、场地。原品牌未公开售价。"),
    ("颜色", "深蓝 = 标题/表头；浅蓝 = 信息；浅橙 = 警告；浅绿 = 安全/建议；浅灰 = 可选项。"),
    ("状态列", "未买 / 已买 / 到货 / 装车 / 测试 / 完成 / 取消；可用下拉选择。"),
    ("优先级", "必须（安全/功能）/ 建议 / 可选 / 安全（PPE/消防）。"),
    ("重要提醒", "这台车不是道路交通工具。品牌自己说“这是大玩具，不是交通工具”“上不了牌也上不了路”。只在封闭私有场地使用。"),
    ("电池", "优先买成品包（14S5P 50S / 80A BMS / 容量测试 / 匹配充电器）。不要二手不明电池；不要自己点焊，除非受过训练。"),
    ("1:1 的边界", "公开渠道没有 CAD/尺寸图/零件号/接线图。本表与手册的尺寸为估算；要 1:1，必须测量实车或请工程师逆向。"),
]
for k, v in items:
    ws.cell(row=r, column=1, value="●").font = Font(name=FONT, size=9, color=ORANGE)
    c1 = ws.cell(row=r, column=2, value=k); c1.font = BOLD_FONT; c1.alignment = LEFT_TOP
    c2 = ws.cell(row=r, column=3, value=v); c2.font = BODY_FONT; c2.alignment = LEFT_TOP
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
    ws.row_dimensions[r].height = 44 if len(v) > 60 else 30
    r += 1

# quick route summary (simple note, table moved to 12_预算汇总)
r += 1
note_box(ws, r, 8, "路线/预算速查：A 验证车约 ¥4,500–14,000；B 接近原版约 ¥13,000–28,000；C 性能复刻约 ¥25,000–40,000+（均不含完整工具/运费；部分安全件已含在 BOM）。完整对比见 12_预算汇总。", "info")
r += 1
r += 1
note_box(ws, r, 8, "参考总价不含完整工具/运费；部分安全件已含在 BOM；全选/高配 BOM 合计见 12_预算汇总（A 约 7,150–14,100；B 约 12,960–27,950）。A 假设捐赠车电池/ESC/遥控可用。", "info")
r += 2
note_box(ws, r, 8, "免责声明：本表为个人研究/教育用途，不构成工程、法律或安全建议。所有尺寸/价格/链接均为估算或公开资料整理，可能过时或错误。焊接、锂电、制动、载人骑行请咨询有资质人员；遵守当地法规。", "warn")
ws.sheet_view.showGridLines = False
page_setup(ws, landscape=True, freeze="A4", title_rows="1:3")

# -----------------------------------------------------------------------------
# 01_已知参数
# -----------------------------------------------------------------------------
ws = wb.create_sheet("01_已知参数")
ws.sheet_properties.tabColor = BLUE
title_block(ws, "01 · 品牌公开参数（能确认的）", "来源：你给的帖子 1/2/3 + 品牌主页；这些是品牌宣称，不是独立测试报告", 6)
headers = ["序号", "项目", "数值", "来源", "置信度", "备注"]
header_row(ws, headers)
rows = [
    ("轮数", "3 轮（1 前 + 2 后）", "帖子 1", "高", "三角形布局"),
    ("侧倾角", "26°", "帖子 1", "高（宣称）", "未给测试条件；首台建议限 20°"),
    ("后轮", "独立悬挂；后轮始终垂直贴地", "帖子 1", "高（宣称）", "渲染为双 A 臂 + 弹簧"),
    ("功率", "3500 W", "帖子 1", "高（宣称）", "未说峰值/连续、总额/单电机"),
    ("极速", "55 km/h", "帖子 1", "高（宣称）", "未说体重/路面/电量"),
    ("电池", "1260 Wh", "帖子 1", "高（宣称）", "未说电压/串并/电芯"),
    ("续航", "60 km", "帖子 1", "高（宣称）", "大概率不是 55 km/h 工况"),
    ("前叉", "双液压、软硬可调", "帖子 1", "高", "帖子 3：可锁死/多段阻尼"),
    ("传动", "双电机齿轮箱", "帖子 1", "高（宣称）", "未说轮毂/中置、是否同型号"),
    ("细节", "NFC 钥匙、液晶仪表、车头快拆、后桥配件接口", "帖子 1", "高", "量产设计有折叠车身"),
    ("座椅", "宽大厚实皮质座椅", "帖子 3", "高", "视频细节"),
    ("刹车", "禧玛诺油刹", "帖子 3", "高", "视频细节"),
    ("仪表", "全彩液晶、NFC 刷卡", "帖子 3", "高", "视频细节"),
    ("控制", "多功能按键、转把（大厂配件）", "帖子 3", "高", "视频细节"),
    ("定位", "“大玩具，不是交通工具”；“上不了牌也上不了路”", "品牌评论/帖子", "高", "不要作为道路车辆"),
    ("工程样车", "视频里是工程样车；量产版会重新做外观", "品牌视频/评论", "高", "外观/结构可能与渲染不同"),
    ("价格", "未公开（评论问价，作者回复“私我”）", "帖子 1/2/3 评论", "高", "本表价格为 DIY 估算"),
    ("量产时间", "未公开", "公开信息", "——", "截至 2026-12-19 未见正式发售页"),
]
r = 4
for i, (item, value, source, conf, note) in enumerate(rows, 1):
    vals = [i, item, value, source, conf, note]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val)
        c.font = BODY_FONT
        c.alignment = CENTER if j in (1, 2, 4, 5) else LEFT
        c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 30
    r += 1
set_widths(ws, [5, 16, 44, 14, 12, 38])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:F{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 02_尺寸假设
# -----------------------------------------------------------------------------
ws = wb.create_sheet("02_尺寸假设")
ws.sheet_properties.tabColor = BLUE
title_block(ws, "02 · 本手册概念模型的尺寸假设", "用于 3D 模型/1:8 打印/纸板模型；不是原厂图纸。加工前必须用实物/测量复核。", 5)
headers = ["序号", "项目", "本手册假设", "为什么", "你必须怎么验证"]
header_row(ws, headers)
rows = [
    ("前轮", "20×4.0，Ø572 mm，宽约 100 mm", "渲染比例 + 胖胎常识", "买胎后量外径/宽度；若 26×4.0 前叉/头管全改"),
    ("后轮", "10×3.0，Ø254 mm，宽约 78 mm", "渲染比例；评论也说后轮小", "量电机/轮胎外径；10/12 寸差别大"),
    ("轴距", "1150 mm", "侧视比例估算", "纸板/实车确认；影响高速稳定"),
    ("后轮距", "640 mm", "渲染比例 + 座宽 450 留间隙", "电机开档/半轴决定；不要硬加长 A 臂"),
    ("座高", "约 550 mm（坐垫上沿）", "低坐姿 + 主梁高度", "按腿长/脚踏调；太低磕地"),
    ("车把高", "约 1050 mm", "前叉/头管 68° 估算", "把立/车把可调；注意前叉压缩"),
    ("头管角/拖曳距", "68° / 约 65 mm", "自行车/摩托稳定范围", "角度尺实测；太小会抖，太大转向重"),
    ("前叉行程", "100–120 mm", "视频“可锁死/多段阻尼”", "按前叉型号；注意轮胎/车架间隙"),
    ("后悬挂行程", "概念约 100 mm", "渲染 + 130 kg 总重估算", "26° 需约 140 mm/侧；本概念不够"),
    ("整车重量", "45–55 kg（不含骑手）", "电池 6–7 + 电机/轮 12–15 + 车架 12–15 ...", "装完称重；重量分布影响刹车/悬挂"),
    ("车架材料", "6061-T6 铝，或 25×25×2.5 钢管", "工程样车像铝；钢更易焊但重", "按焊接能力选；铝焊需专业"),
    ("弹簧", "200–250 lb/in，100 mm 行程", "130 kg 总重/后轴 65%/30 mm sag 估算", "必须做静态下沉量/满载测试"),
    ("刹车", "前 180 mm 油碟；后 160 mm 油碟/电子刹", "按 55 km/h 目标保守配置", "至少一个机械后刹；测试热衰"),
    ("电池", "14S5P 50S，50.4V 25Ah 1260Wh", "1260Wh 反推", "以实际包铭牌/BMS/充电器为准"),
    ("重量分布", "后轴约 65%", "低座/后置鞍座", "称重/压秤；影响前轮抓地"),
]
r = 4
for i, (item, value, why, verify) in enumerate(rows, 1):
    vals = [i, item, value, why, verify]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 36
    r += 1
set_widths(ws, [5, 16, 40, 32, 44])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:E{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# BOM data
# -----------------------------------------------------------------------------
bom_primary = [
    ("前轮总成", "前轮总成", "20×4.0 胖胎；32H；碟刹花鼓；白色/黑色轮圈；含胎/内胎", 1, 350, 600, "必须", "淘宝/闲鱼", "外径约 572mm；买带碟刹座；确认开档"),
    ("前叉", "前叉", "20 寸胖胎避震叉；135mm 开档；1-1/8 直管；行程 100–120mm；锁死/阻尼", 1, 600, 1200, "必须", "淘宝/闲鱼", "视频为可锁死/多段阻尼；55 km/h 建议更强叉"),
    ("前刹车", "前刹车", "Shimano MT200 类油刹；180mm 碟；含刹把/油管/夹器", 1, 250, 450, "必须", "淘宝/闲鱼", "禧玛诺油刹；别用机械线刹替代"),
    ("后刹车", "后刹车", "2 套；160mm 碟；含刹把/夹器", 2, 250, 450, "建议", "淘宝/闲鱼", "轮毂电机需带碟刹座；至少一个机械后刹"),
    ("车把", "把立/车把/把套", "31.8mm；60–80mm 把立；720–760mm 车把；锁环把套", 1, 200, 400, "必须", "淘宝", ""),
    ("头碗", "头碗", "1-1/8 半集成；44mm", 1, 60, 120, "必须", "淘宝", "与头管匹配"),
    ("后轮电机", "后轮毂电机", "10 寸；48V；1750W；齿轮减速；带碟刹座；2 个", 2, 600, 1000, "必须", "淘宝/闲鱼", "同型号同绕组；确认轴径/开档/线色"),
    ("后轮胎", "后轮轮胎", "10×3.0 越野胎；2 条", 2, 100, 200, "必须", "淘宝", "可与电机成套；注意轮圈"),
    ("控制器", "后控制器", "48V 40A 正弦波；2 个（或双电机控制器 1 个）", 2, 250, 450, "必须", "淘宝", "支持刹车断电/霍尔"),
    ("电池", "电池", "14S5P 21700 50S；50.4V；25Ah；1260Wh；80A BMS", 1, 2200, 3500, "必须", "电池商", "新包；容量/BMS 测试；插头"),
    ("充电器", "充电器", "58.8V 5A；航插", 1, 150, 300, "必须", "淘宝/电池商", "与 14S 匹配；充电口带保险"),
    ("仪表", "仪表", "全彩液晶；48V；带 NFC/钥匙", 1, 250, 500, "建议", "淘宝", "视频为 NFC 刷入；无 NFC 可用 NFC 继电器"),
    ("油门", "油门/刹车断电", "拇指油门 + 刹车断电线", 1, 100, 200, "必须", "淘宝", "刹车断电必须"),
    ("NFC", "NFC 模块", "12V NFC 继电器 + 卡", 1, 60, 150, "可选", "淘宝", "仪表自带 NFC 则不需要"),
    ("保险", "主保险/急停", "80A 保险 + 座；急停/空气开关", 1, 100, 250, "必须", "淘宝", "装在电池正极出口"),
    ("线束", "主线/相线/信号线", "8AWG/12AWG/16–18AWG；XT90/MR60/JST；热缩管", 1, 200, 400, "必须", "淘宝", "线径按电流；防水"),
    ("DC-DC", "DC-DC", "48V→12V 10A", 1, 80, 150, "建议", "淘宝", "灯/喇叭用"),
    ("灯光", "大灯/尾灯/喇叭", "12V LED；带刹车灯", 1, 120, 250, "建议", "淘宝", "夜间/安全"),
    ("车架", "车架主梁", "6061-T6 铝方管/板；或 25×25×2.5 钢管；按图纸", 1, 500, 1500, "必须", "淘宝/金属市场", "可外包焊接/CNC"),
    ("后副车架", "后副车架/摇臂", "6mm 铝板/20×2 钢管；A 臂 4 根；转向节 2 个", 1, 800, 1800, "必须", "加工店", "双 A 臂；建议 CNC/线切割"),
    ("避震", "后减震器", "100mm 行程；200–250 lb/in；带阻尼；2 支", 2, 300, 700, "必须", "淘宝/闲鱼", "先按 25–30% sag 调"),
    ("球头", "球头/鱼眼轴承", "M10/M12 球头、鱼眼、衬套、锁紧螺母", 1, 300, 600, "必须", "淘宝", "双 A 臂关键件；别用廉价铸件"),
    ("轴夹具", "轮毂电机轴夹具", "10 寸电机轴径/开档的夹块/支架", 2, 100, 300, "必须", "加工店", "必须双面夹紧"),
    ("座椅", "座椅", "宽体皮质鞍座/ATV 座椅；约 450×500mm", 1, 300, 800, "必须", "淘宝/闲鱼", "可选带靠背"),
    ("座板", "座板/座管", "铝板 + 钢管；4×M8 固定", 1, 200, 500, "必须", "加工店", "座椅底板要加筋"),
    ("脚踏", "脚踏", "2 个；防滑", 2, 60, 150, "必须", "淘宝", "位置影响坐姿"),
    ("尾轮", "防翻尾轮", "2 个小轮 + 支架；可调高度", 1, 100, 300, "可选", "淘宝/加工店", "先装限位，不建议一上来翘头"),
    ("挡泥板", "挡泥板", "前/后；防溅", 1, 100, 300, "建议", "淘宝", "需避让全行程"),
    ("轴承", "轴承/紧固件", "头碗/轮毂/关节轴承；M6–M12 不锈钢；Loctite", 1, 200, 400, "必须", "淘宝", "用尼龙锁紧螺母"),
    ("加工", "焊工/CNC", "车架焊接、头管、支架、轴夹具", 1, 1000, 3000, "必须", "本地加工店", "要求焊缝/尺寸检验"),
    ("表面", "喷漆/阳极", "车架黑漆/喷塑", 1, 200, 500, "建议", "本地", ""),
    ("3D打印", "3D 打印", "1:8 模型；PLA/PETG", 1, 100, 300, "可选", "嘉立创/淘宝", "仅展示，不承载"),
    ("快拆", "快拆车头", "4×M8 螺栓 + 安全销/系带", 1, 100, 300, "可选", "加工店", "不建议自制折叠头管跑高速"),
    ("电池盒", "电池盒/控制器盒", "铝盒/ABS；阻燃", 1, 150, 400, "建议", "淘宝", "电池固定 + 防火"),
    ("配件接口", "拖车/配件接口", "4×M6 螺纹座", 1, 50, 150, "可选", "加工店", "后桥预留"),
    ("外观", "主梁侧板/logo", "贴纸/铭牌", 1, 30, 100, "可选", "淘宝", "用你喜欢的名字"),
    ("PPE", "头盔/手套/护具", "DOT/3C 头盔；护膝护肘", 1, 300, 800, "安全", "淘宝", "不要省"),
    ("消防", "灭火器/电池防火袋", "锂电池灭火器/防火毯", 1, 100, 300, "建议", "淘宝", "充电/存储"),
    ("耗材", "绝缘工具/热缩/扎带", "", 1, 100, 200, "必须", "淘宝", ""),
    ("测试", "测试配重", "沙袋/哑铃；模拟骑手", 1, 50, 150, "建议", "家里/二手", "先静态加载"),
    ("补胎", "打气道/补胎", "", 1, 50, 150, "建议", "淘宝", ""),
    ("维护", "刹车油/注油工具", "Shimano 矿物油/注油器", 1, 80, 200, "建议", "淘宝/车店", "油刹维护"),
    ("备件", "保险丝备件", "80A/40A/10A", 1, 30, 80, "建议", "淘宝", ""),
    ("防水", "防水插头/热缩", "", 1, 80, 150, "建议", "淘宝", ""),
]

bom_mule = [
    ("捐赠车", "二手四轮独立悬挂电动滑板", "后桥独立悬挂；双电机；电池/ESC/遥控完整", 1, 2500, 4500, "必须", "闲鱼", "量后桥轮距/板长/前桥孔；检查电池/ESC"),
    ("前脸", "20×4.0 前轮/前叉/头碗/车把/把套", "前叉 135mm；1-1/8；碟刹", 1, 800, 1500, "必须", "淘宝/闲鱼", ""),
    ("前刹车", "前油刹", "180mm；含刹把/油管", 1, 250, 450, "必须", "淘宝/闲鱼", ""),
    ("前副车架", "前副车架/头管", "4–6mm 钢板/25mm 方管；焊/螺栓", 1, 500, 1000, "必须", "加工店", "不压在原板面上"),
    ("座椅", "座椅/脚踏", "ATV 座椅 + 2 脚踏", 1, 300, 600, "必须", "淘宝/闲鱼", ""),
    ("线束", "线束/保险/急停", "80A 保险/急停/8AWG", 1, 200, 400, "必须", "淘宝", ""),
    ("轮胎", "轮胎/内胎/补胎", "前 20×4.0；后 10×3.0", 1, 200, 400, "建议", "淘宝", "按捐赠车后轮规格"),
    ("3D打印", "3D 打印/模型", "1:8 模型", 1, 100, 300, "可选", "3D 打印", ""),
    ("PPE", "头盔/护具", "", 1, 300, 800, "安全", "淘宝", ""),
    ("灯光", "头灯/尾灯", "12V/电池电压", 1, 100, 250, "建议", "淘宝", ""),
    ("电池", "电池（若捐赠车不含/老化）", "48V 15–20Ah 或 14S5P 1260Wh", 1, 1200, 2500, "可选", "电池商", "若捐赠车电池健康可不买"),
    ("控制器", "控制器（若捐赠车不含）", "48V 30–40A ×2", 2, 250, 450, "可选", "淘宝", ""),
    ("座板", "座板/支架", "铝板/钢管", 1, 200, 500, "必须", "加工店", ""),
    ("工具", "维修工具", "见 05_工具耗材", 1, 0, 0, "必须", "已有/淘宝", "已有则不计"),
]

def write_bom(ws, title, subtitle, rows):
    ncols = 15
    ws.sheet_properties.tabColor = "2E75B6"
    title_block(ws, title, subtitle, ncols)
    headers = ["序号", "类别", "配件", "规格/搜索关键词", "数量", "单价低 (¥)", "单价高 (¥)", "小计低 (¥)", "小计高 (¥)", "状态", "优先级", "采购渠道", "备注", "我的实际单价 (¥)", "我的小计 (¥)"]
    header_row(ws, headers)
    r = 4
    for i, (cat, name, spec, qty, low, high, pri, channel, note) in enumerate(rows, 1):
        vals = [i, cat, name, spec, qty, low, high, f"=E{r}*F{r}", f"=E{r}*G{r}", "未买", pri, channel, note, None, f'=IF(N{r}="","",E{r}*N{r})']
        for j, val in enumerate(vals, 1):
            c = ws.cell(row=r, column=j, value=val)
            c.font = BODY_FONT
            c.alignment = LEFT if j in (2,3,4,10,13) else CENTER
            c.border = BORDER
            if i % 2 == 0:
                c.fill = ALT_FILL
            if j in (6,7,8,9,14,15):
                c.number_format = '#,##0'
        ws.row_dimensions[r].height = 34
        r += 1
    last = r - 1
    # total row
    ws.cell(row=r, column=1, value="合计").font = BOLD_FONT
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    for j, val in [(8, f"=SUM(H4:H{last})"), (9, f"=SUM(I4:I{last})"), (15, f"=SUM(O4:O{last})")]:
        c = ws.cell(row=r, column=j, value=val)
        c.font = BOLD_FONT
        c.number_format = '#,##0'
        c.alignment = CENTER
        c.fill = PatternFill("solid", fgColor="FFF2CC")
        c.border = BORDER
    ws.cell(row=r, column=10, value="价格区间，不含运费/返工/工具").font = SMALL_FONT
    ws.merge_cells(start_row=r, start_column=10, end_row=r, end_column=14)
    ws.row_dimensions[r].height = 28
    note_row = r + 2
    note_box(ws, note_row, ncols, "价格口径：2026-12 淘宝/闲鱼/1688 粗略区间；不含运费、返工、工具、头盔、场地。原品牌未公开售价。状态/优先级/渠道列有下拉；绿色=到货/完成，红色=必须。", "warn")
    widths = [5, 11, 20, 48, 6, 10, 10, 11, 11, 9, 9, 14, 40, 12, 11]
    set_widths(ws, widths)
    page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:O{last}", title_rows="1:3")
    # DV + formatting
    add_status_dv(ws, "J", last)
    add_priority_dv(ws, "K", last)
    add_channel_dv(ws, "L", last)
    add_status_format(ws, "J", last)
    add_priority_format(ws, "K", last)
    return r, last

ws = wb.create_sheet("03_BOM_接近原版")
total_primary, last_primary = write_bom(ws, "03 · BOM：接近原版（路线 B）", "目标：35–45 km/h / 约 20° 限位；2×1500–1750W；14S5P 1260Wh；双 A 臂；先按 II 档做，不要直接冲 55 km/h", bom_primary)

ws = wb.create_sheet("04_BOM_入门验证车")
total_mule, last_mule = write_bom(ws, "04 · BOM：入门验证车（路线 A）", "目标：25–30 km/h；用二手四轮滑板做后桥捐赠者；先学会前叉/刹车/电池/座椅/试骑", bom_mule)

# -----------------------------------------------------------------------------
# 05_工具耗材
# -----------------------------------------------------------------------------
ws = wb.create_sheet("05_工具耗材")
ws.sheet_properties.tabColor = "548235"
title_block(ws, "05 · 工具与耗材", "有些可以借/用现有；先看“是否已有”，不要重复买。价格仅供参考。", 7)
headers = ["序号", "类别", "工具/耗材", "用途", "参考价低 (¥)", "参考价高 (¥)", "已有/怎么解决"]
header_row(ws, headers)
tools = [
    ("测量", "数显卡尺 0–150mm", "量轴径/管径/刹车座", 50, 150, "已有/借/买"),
    ("测量", "卷尺 3–5m", "轴距/轮距/座高", 10, 30, "已有"),
    ("测量", "角度尺/水平仪", "头管角/车架角度", 30, 100, "买"),
    ("测量", "扭矩扳手 5–60Nm", "螺栓/轴/刹车", 150, 300, "买/借"),
    ("拆装", "内六角/套筒 4–10mm", "整车拆装", 100, 300, "已有/买"),
    ("拆装", "电钻/钻头/丝锥", "钻孔/攻丝", 300, 800, "已有/加工店"),
    ("拆装", "角磨机/打磨片", "切割/打磨", 150, 400, "已有/加工店"),
    ("电气", "万用表", "电压/通断/电阻", 80, 200, "买/借"),
    ("电气", "压线钳/剥线钳", "线束/插头", 80, 200, "买"),
    ("电气", "热风枪/热缩管", "绝缘/防水", 80, 200, "买"),
    ("电气", "电烙铁/焊锡", "信号线/灯光", 50, 150, "买/借"),
    ("安全", "护目镜/手套/防尘口罩", "打磨/切割/拆装", 80, 200, "买"),
    ("安全", "耳塞/灭火器/防火袋", "噪音/电池安全", 100, 300, "买"),
    ("耗材", "Loctite 243/防卡膏", "螺纹防松/防咬死", 30, 80, "买"),
    ("耗材", "润滑脂/刹车油", "轴承/油刹", 50, 150, "买"),
    ("耗材", "砂纸/锉刀/钻头", "修边/去毛刺", 50, 150, "买"),
    ("耗材", "扎带/绝缘胶带/热缩", "线束", 30, 100, "买"),
    ("耗材", "插头/保险丝/端子", "线束/保护", 50, 150, "买"),
    ("辅助", "纸板/泡沫板/美工刀", "1:1 侧视模板", 20, 80, "买"),
    ("辅助", "3D 打印机/代打", "1:8 模型", 0, 300, "已有/代打"),
    ("加工", "焊工/CNC/车床", "车架/头管/夹具", 1000, 3000, "本地加工店"),
    ("服务", "车店/电动车维修", "前叉/刹车/线束", 100, 500, "本地"),
    ("调试", "红外测温/测温枪", "电池/电机/控制器温度", 80, 200, "买/借"),
    ("调试", "台秤/体重秤", "整车/电池重量", 50, 150, "已有/借"),
    ("调试", "测试配重/沙袋", "静态加载", 50, 150, "已有/买"),
    ("打印", "耗材 PLA/PETG", "1:8 展示模型", 60, 150, "买"),
]
r = 4
for i, (cat, tool, use, low, high, how) in enumerate(tools, 1):
    vals = [i, cat, tool, use, low, high, how]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j in (2,3,4,7) else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
        if j in (5,6):
            c.number_format = '#,##0'
    ws.row_dimensions[r].height = 28
    r += 1
set_widths(ws, [5, 10, 34, 36, 13, 13, 18])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:G{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 06_二手检查
# -----------------------------------------------------------------------------
ws = wb.create_sheet("06_二手检查")
ws.sheet_properties.tabColor = "BF8F00"
title_block(ws, "06 · 二手/捐赠车检查表", "买之前一项项查；不合格就压价/放弃。电池优先新包，不建议二手不明。", 6)
headers = ["序号", "检查项", "怎么查", "合格标准", "不合格怎么办", "状态"]
header_row(ws, headers)
checks = [
    ("捐赠车-后桥", "看是否独立悬挂、双电机；转轮/压车", "两轮独立上下；无卡死/异响；电机线完整", "放弃/压价", "☐未查"),
    ("捐赠车-电池", "量电压、充电、看鼓包/进水", "电压正常；充电正常；无鼓包", "不要用；预留新电池预算", "☐未查"),
    ("捐赠车-ESC/遥控", "通电/遥控/刹车", "能配对；电机响应；刹车断电", "维修/放弃", "☐未查"),
    ("捐赠车-板面", "看裂纹/弯曲/进水；敲击", "无裂纹/软塌；孔位完好", "不要用于承重/切割", "☐未查"),
    ("轮毂电机", "手转、摇轴、看线", "顺畅；轴不弯；相线/霍尔完整", "维修/放弃", "☐未查"),
    ("轮胎/轮圈", "看偏摆/裂纹/鼓包；转一圈", "不偏摆；无裂纹/鼓包", "换胎/换圈", "☐未查"),
    ("前叉", "看内管/油封/锁死/开档", "无划痕/漏油；锁死正常", "换内管/放弃", "☐未查"),
    ("刹车", "捏刹/看油管/夹器/来令片", "有力、不回弹、不漏油", "换/修", "☐未查"),
    ("电池", "——强烈不建议二手——", "有容量/BMS/测试报告", "优先新包", "☐未查"),
    ("焊工/加工", "看样件/焊缝/尺寸", "连续焊/无咬边/关键尺寸合格", "换一家", "☐未查"),
    ("3D 打印件", "看层纹/翘曲/细杆", "能装配；无断裂", "只做展示", "☐未查"),
    ("铝焊", "问焊工经验/样件", "有铝焊经验/保护气/打磨", "换店", "☐未查"),
    ("线束", "看线径/插头/绝缘", "线径够；插头紧；无破皮", "重做", "☐未查"),
    ("轴/螺母", "看螺纹/锈/开口销", "螺纹完好；有锁紧", "换", "☐未查"),
]
r = 4
for i, row in enumerate(checks, 1):
    vals = [i] + list(row)
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 34
    r += 1
set_widths(ws, [5, 22, 46, 40, 24, 10])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:F{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 07_测量记录
# -----------------------------------------------------------------------------
ws = wb.create_sheet("07_测量记录")
ws.sheet_properties.tabColor = "7030A0"
title_block(ws, "07 · 测量记录（拿实车/买件后填）", "目标值来自本手册概念模型；实测值请用卡尺/卷尺/角度尺。填完再改 3D 模型。", 6)
headers = ["序号", "项目", "目标/估算", "实测值", "工具", "备注"]
header_row(ws, headers)
measures = [
    ("整车长（不含尾轮）", "1556 mm", "", "卷尺", "前胎前缘-后胎后缘"),
    ("整车宽（车把）", "720 mm", "", "卷尺", "车把两端"),
    ("整车高（仪表/车把）", "1130 mm", "", "卷尺", "地面-最高点"),
    ("轴距", "1150 mm", "", "卷尺", "前轴-后轴"),
    ("后轮距", "640 mm", "", "卷尺", "两后轮中心"),
    ("座高（坐垫上沿）", "550 mm", "", "卷尺", "地面-坐垫"),
    ("车把高", "1050 mm", "", "卷尺", "地面-把横"),
    ("车把宽", "720 mm", "", "卷尺", "把套外沿"),
    ("前轮外径", "572 mm", "", "卷尺/卡尺", "20×4.0"),
    ("前轮胎宽", "100 mm", "", "卡尺", ""),
    ("后轮外径", "254 mm", "", "卷尺/卡尺", "10×3.0"),
    ("后轮胎宽", "78 mm", "", "卡尺", ""),
    ("头管角", "68°", "", "角度尺", ""),
    ("拖曳距", "约 65 mm", "", "测量/计算", "按公式复算"),
    ("前叉长度/行程", "100–120 mm 行程", "", "说明书/尺", ""),
    ("主梁截面", "120×115 mm", "", "卡尺", ""),
    ("后悬挂硬点（上/下）", "见模型", "", "坐标/纸板", "至少记 4 个点"),
    ("避震眼距/行程", "按实件", "", "卡尺", ""),
    ("离地间隙", "约 160 mm", "", "卷尺", ""),
    ("整车重量", "45–55 kg", "", "台秤", "不含骑手"),
    ("电池重量", "约 6–7 kg", "", "台秤", ""),
    ("电池仓净尺寸", "≥330×120×90 mm", "", "卷尺", ""),
    ("前叉开档", "135 mm", "", "卡尺", ""),
    ("后轮电机轴径/开档", "按实件", "", "卡尺", ""),
]
r = 4
for i, (item, target, actual, tool, note) in enumerate(measures, 1):
    vals = [i, item, target, actual, tool, note]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 28
    r += 1
set_widths(ws, [5, 22, 24, 18, 18, 32])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:F{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 08_测试记录
# -----------------------------------------------------------------------------
ws = wb.create_sheet("08_测试记录")
ws.sheet_properties.tabColor = "7030A0"
title_block(ws, "08 · 测试记录", "每次试骑只改一项；记录速度/电压/电流/温度/刹车/操控。异常立即停车。", 9)
headers = ["序号", "日期", "场地", "速度 (km/h)", "电压 (V)", "电流 (A)", "电机/控制器温度 (℃)", "刹车/操控", "问题/备注"]
header_row(ws, headers)
r = 4
for i in range(1, 16):
    vals = [i, "", "", "", "", "", "", "", ""]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 28
    r += 1
set_widths(ws, [5, 14, 18, 13, 12, 12, 24, 28, 40])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:I{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 09_3D打印
# -----------------------------------------------------------------------------
ws = wb.create_sheet("09_3D打印")
ws.sheet_properties.tabColor = "2E75B6"
title_block(ws, "09 · 1:8 展示模型 3D 打印清单", "仅展示/学习，不承载。所有细杆建议 100% 填充；分件打印后胶合。", 7)
headers = ["序号", "零件", "数量", "材料", "层高", "填充", "支撑/备注"]
header_row(ws, headers)
prints = [
    ("前轮（含轮圈/辐条）", 1, "PLA/PETG", "0.16–0.20mm", "20%", "平放；轮子外圈可加支撑"),
    ("后轮 L/R", 2, "PLA/PETG", "0.16–0.20mm", "20%", "平放；轮毂电机可实心"),
    ("前叉", 1, "PETG", "0.16mm", "100%", "细杆易断；建议立放/加支撑"),
    ("车把/仪表", 1, "PLA/PETG", "0.16–0.20mm", "20%", "仪表可单独打印"),
    ("车架主梁", 1, "PLA/PETG", "0.20mm", "20%", "平放；长条需防翘边"),
    ("座椅", 1, "PLA/PETG", "0.20mm", "15–20%", "平放；背面可加支撑"),
    ("后悬挂 L/R", 2, "PETG", "0.16mm", "100%", "细杆/弹簧；支撑"),
    ("防翻尾轮", 1, "PLA/PETG", "0.20mm", "20%", "小轮可单独打印"),
    ("整车展示", 1, "PLA/PETG", "0.16–0.20mm", "20%", "胶合/螺丝；仅展示"),
    ("分件备件", 1, "PLA/PETG", "0.20mm", "20%", "多打印 1–2 套细杆备用"),
]
r = 4
for i, (part, qty, mat, layer, infill, note) in enumerate(prints, 1):
    vals = [i, part, qty, mat, layer, infill, note]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 30
    r += 1
set_widths(ws, [5, 26, 8, 14, 16, 10, 44])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:G{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 10_搜索词
# -----------------------------------------------------------------------------
ws = wb.create_sheet("10_搜索词")
ws.sheet_properties.tabColor = "BF8F00"
title_block(ws, "10 · 采购搜索词（可直接复制）", "淘宝/1688/闲鱼/英文站；价格/规格以卖家实物为准。", 5)
headers = ["序号", "部位", "淘宝/1688 中文", "闲鱼中文", "英文"]
header_row(ws, headers)
terms = [
    ("后轮电机", "10 寸 轮毂电机 48V 1750W 齿轮减速 碟刹", "10 寸 轮毂电机 48V", "10 inch geared hub motor 48V 1750W"),
    ("电池", "14S5P 21700 50S 1260Wh 48V 25Ah 80A BMS", "14S5P 50S 电池", "14S5P 21700 50S 25Ah 1260Wh battery"),
    ("控制器", "48V 40A 正弦波 双电机 控制器 刹车断电", "48V 正弦波 控制器", "48V 40A sine wave dual motor controller"),
    ("前轮/叉", "20 寸 胖胎 前轮 20x4.0 碟刹 135mm", "20 寸 胖胎 前叉", "20x4.0 fat bike front wheel fork"),
    ("刹车", "禧玛诺 MT200 油刹 180mm", "Shimano 油刹", "Shimano hydraulic disc brake MT200"),
    ("仪表/NFC", "电动车 全彩 液晶 仪表 NFC 48V", "电动车 NFC 仪表", "e-bike color LCD NFC display"),
    ("双 A 臂", "双 A 臂 独立悬挂 套件 卡丁车", "双 A 臂 悬挂", "double wishbone suspension kit"),
    ("避震", "100mm 行程 线圈避震 250 lb", "线圈避震 100mm", "100mm coilover shock 250 lb/in"),
    ("座椅", "ATV 座椅 宽 鞍座 皮质", "卡丁车 座椅", "ATV seat saddle"),
    ("防翻尾轮", "卡丁车 防翻轮 尾轮", "wheelie bar 尾轮", "wheelie bar caster wheels"),
    ("加工", "6061 铝焊接 车架 定制", "CNC 铝件 定制", "custom aluminum frame welding CNC"),
    ("3D 打印", "3D 打印 服务 SLS/PLA", "3D 打印 代打", "3D printing service"),
    ("电池盒", "电动车 电池盒 铝 防火", "14S 电池盒", "e-bike battery enclosure"),
    ("线束", "电动车 线束 XT90 MR60 8AWG", "电动车 线束", "e-bike wiring harness XT90"),
    ("头盔", "DOT 头盔 电动车 半盔", "头盔 护具", "DOT helmet e-bike"),
]
r = 4
for i, (part, cn, xy, en) in enumerate(terms, 1):
    vals = [i, part, cn, xy, en]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 32
    r += 1
set_widths(ws, [5, 16, 48, 26, 42])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:E{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 11_参考来源
# -----------------------------------------------------------------------------
ws = wb.create_sheet("11_参考来源")
ws.sheet_properties.tabColor = "666666"
title_block(ws, "11 · 参考来源", "xsec_token 会过期；如果打不开，在小红书搜账号“RidePropel电动滑板”或笔记标题。检索日期：2026-12-19。", 5)
headers = ["序号", "标题", "链接", "用途", "备注"]
header_row(ws, headers)
refs = [
    ("RidePropel电动滑板 主页", "https://www.xiaohongshu.com/user/profile/65fbdb8c0000000003026b77", "品牌主页/更多视频", "小红书"),
    ("《三轮能压弯漂移？这车把我看傻了》", "https://www.xiaohongshu.com/explore/6b23a2cd000000002903c455", "参数/渲染", "笔记 ID 6b23a2cd..."),
    ("《这么好玩的东西我也要有》", "https://www.xiaohongshu.com/explore/6b1ffab200000000280119f2", "工程样车视频", "笔记 ID 6b1ffab2..."),
    ("《三角兽的细节部分》", "https://www.xiaohongshu.com/explore/6b213e860000000029012300", "座椅/刹车/仪表/转把", "笔记 ID 6b213e86..."),
    ("《关于三角兽的一些疑问》", "https://www.xiaohongshu.com/explore/6b1a8398000000002a01310a", "评论/Q&A", "笔记 ID 6b1a8398..."),
    ("《每一颗螺丝，涂胶，打扭矩...》", "https://www.xiaohongshu.com/explore/6b17837f0000000025039abd", "装配质量参考", "笔记 ID 6b17837f..."),
    ("PROPEL EV 官网", "https://www.ridepropel.com/", "品牌/产品", "英文官网"),
    ("ENDEAVOR 3S 规格", "https://www.ridepropel.com/electric-skateboard/propel-endeavor-s/", "4 轮独立悬挂/双电机/电池参考", "不是三角兽"),
    ("PIVOT 系列", "https://www.ridepropel.com/propel-ev/electric-skateboard/pivot-series/", "双电机/电池/ESC 参考", "不是三角兽"),
    ("ENDEAVOR 用户手册", "http://www.ridepropel.com/wp-content/uploads/2024/04/ENDEAVOR1-MANUAL.pdf", "上/下控制臂/减震/转向节", "PDF"),
    ("X4S 用户手册", "http://www.ridepropel.com/wp-content/uploads/2024/04/X4S-MANUAL.pdf", "独立悬挂零件名", "PDF"),
    ("Timber Leaning Trike", "https://www.thingiverse.com/thing:4871525", "倾斜三轮参考", "Thingiverse"),
    ("Timber Leaning Trike (Archive)", "https://archive.org/details/thingiverse-4871525", "倾斜三轮图纸/帖子", "Internet Archive"),
    ("iLean front wheel drive trike", "https://archive.org/details/thingiverse-4201871", "倾斜机构/前叉/车架", "Internet Archive"),
    ("BentSim", "https://github.com/PRouzeau/BentSim", "OpenSCAD 三轮/四轮几何", "GitHub"),
    ("Trike 2040", "https://www.thingiverse.com/thing:48418", "独立悬挂三轮模型", "Thingiverse"),
    ("Tilting cargo trike concept 2.2", "https://grabcad.com/library/tilting-cargo-trike-concept-2-2-1", "倾斜货运三轮 CAD", "GrabCAD"),
    ("Printables: mini4wd double wishbone", "https://www.printables.com/model/1102731-simplest-mini4wd-double-wishbone-suspension", "双 A 臂简化模型", "Printables"),
    ("US3583727", "https://patentimages.storage.googleapis.com/82/9b/df/e2a6880d4dfe00/US3583727.pdf", "单前双后倾斜三轮", "专利"),
    ("US9731785", "https://patentimages.storage.googleapis.com/52/6e/e7/90ecf729206d7b/US9731785.pdf", "便携电动三轮", "专利"),
]
r = 4
for i, (title, url, use, note) in enumerate(refs, 1):
    vals = [i, title, url, use, note]
    for j, val in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = LEFT if j != 1 else CENTER; c.border = BORDER
        if i % 2 == 0:
            c.fill = ALT_FILL
    # hyperlink
    cell = ws.cell(row=r, column=3)
    cell.hyperlink = url
    cell.font = Font(name=FONT, size=9.5, color="0563C1", underline="single")
    ws.row_dimensions[r].height = 32
    r += 1
set_widths(ws, [5, 40, 70, 34, 24])
page_setup(ws, landscape=True, freeze="A4", filter_ref=f"A3:E{r-1}", title_rows="1:3")

# -----------------------------------------------------------------------------
# 12_预算汇总
# -----------------------------------------------------------------------------
ws = wb.create_sheet("12_预算汇总")
ws.sheet_properties.tabColor = "D95B0E"
title_block(ws, "12 · 预算汇总", "BOM 合计来自 03/04 的合计行；工具/其他/加工/场地另计；BOM 含部分安全件。价格为区间，不含运费。", 7)
headers = ["路线", "BOM 合计低 (¥)", "BOM 合计高 (¥)", "工具/其他低 (¥)", "工具/其他高 (¥)", "总计低 (¥)", "总计高 (¥)"]
header_row(ws, headers)
rows = [
    ("A 验证车", f"='04_BOM_入门验证车'!H{total_mule}", f"='04_BOM_入门验证车'!I{total_mule}", 1000, 2500, "=B4+D4", "=C4+E4"),
    ("B 接近原版", f"='03_BOM_接近原版'!H{total_primary}", f"='03_BOM_接近原版'!I{total_primary}", 2000, 4000, "=B5+D5", "=C5+E5"),
    ("C 性能复刻", None, None, 4000, 8000, 25000, 40000),
]
for i, row in enumerate(rows, 1):
    r = 4 + i - 1
    for j, val in enumerate(row, 1):
        c = ws.cell(row=r, column=j, value=val); c.font = BODY_FONT; c.alignment = CENTER if j != 1 else LEFT; c.border = BORDER
        if j in (2,3,4,5,6,7):
            c.number_format = '#,##0'
        if i % 2 == 0:
            c.fill = ALT_FILL
    ws.row_dimensions[r].height = 30
note_box(ws, 8, 7, "C 路线的 25,000–40,000 是项目估算，不是 BOM 求和；含更大电机/电池/长行程悬挂/专业加工/测试。实际以报价为准。", "warn")
note_box(ws, 9, 7, "工具/其他为估计；头盔/PPE 可能已含在 BOM；如果你已有工具，按 0 计。加工费/运费/返工/场地费另计。", "info")
set_widths(ws, [20, 18, 18, 18, 18, 18, 18])
page_setup(ws, landscape=True, freeze="A4", filter_ref="A3:G6", title_rows="1:3")

# save
wb.save(OUT)
print("SAVED", OUT)
print("total rows:", total_primary, total_mule)
