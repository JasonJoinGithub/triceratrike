from PIL import Image, ImageDraw, ImageFont
import math, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付")
os.makedirs(OUT, exist_ok=True)

FONT = "/System/Library/Fonts/PingFang.ttc"
S = 2  # supersampling

def font(size):
    return ImageFont.truetype(FONT, size * S)

WHITE = (255,255,255)
INK = (18,18,18)
GREY = (90,90,90)
LIGHT = (225,225,225)
ORANGE = (235,92,18)
RED = (200,35,35)
BLUE = (25,95,180)
GREEN = (20,120,70)

def sc(v):
    return int(round(v * S))

def line(d, p1, p2, fill=INK, width=4):
    d.line([sc(p1[0]), sc(p1[1]), sc(p2[0]), sc(p2[1])], fill=fill, width=max(1, int(width*S)))

def arrow(d, p1, p2, fill=INK, width=3, head=14):
    line(d, p1, p2, fill, width)
    ang = math.atan2(p2[1]-p1[1], p2[0]-p1[0])
    for a in (ang + math.pi*0.82, ang - math.pi*0.82):
        d.line([sc(p2[0]), sc(p2[1]), sc(p2[0]+head*math.cos(a)), sc(p2[1]+head*math.sin(a))],
               fill=fill, width=max(1,int(width*S)))

def text(d, xy, s, size=28, fill=INK, anchor="la", bold=False):
    # bold simulation: draw a few offsets
    f = font(size)
    if bold:
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
            d.text((sc(xy[0]+dx), sc(xy[1]+dy)), s, font=f, fill=fill, anchor=anchor)
    else:
        d.text((sc(xy[0]), sc(xy[1])), s, font=f, fill=fill, anchor=anchor)

def dim_h(d, x1, x2, y, label, color=ORANGE, size=26, above=True):
    arrow(d, (x1, y), (x2, y), color, 2)
    arrow(d, (x2, y), (x1, y), color, 2)
    # extension ticks
    for x in (x1, x2):
        line(d, (x, y-18), (x, y+18), color, 2)
    ty = y-50 if above else y+32
    text(d, ((x1+x2)/2, ty), label, size=size, fill=color, anchor="ma", bold=True)

def dim_v(d, x, y1, y2, label, color=ORANGE, size=26, side="right"):
    arrow(d, (x, y1), (x, y2), color, 2)
    arrow(d, (x, y2), (x, y1), color, 2)
    for y in (y1, y2):
        line(d, (x-18, y), (x+18, y), color, 2)
    tx = x+24 if side == "right" else x-24
    text(d, (tx, (y1+y2)/2), label, size=size, fill=color,
         anchor="lm" if side == "right" else "rm", bold=True)

def wheel(d, cx, cy, r, rim_r, knobby=True, spokes=24, hub_r=30, rim_color=INK, tire_color=60):
    # tire
    bbox = [sc(cx-r), sc(cy-r), sc(cx+r), sc(cy+r)]
    d.ellipse(bbox, fill=None, outline=(tire_color,tire_color,tire_color), width=max(2,int(r*0.12*S)))
    # tread ticks
    if knobby:
        n = 36
        for i in range(n):
            a = 2*math.pi*i/n
            p1 = (cx + (r-18)*math.cos(a), cy + (r-18)*math.sin(a))
            p2 = (cx + r*math.cos(a), cy + r*math.sin(a))
            d.line([sc(p1[0]),sc(p1[1]),sc(p2[0]),sc(p2[1])], fill=(tire_color,tire_color,tire_color), width=max(1,int(2.5*S)))
    # rim
    d.ellipse([sc(cx-rim_r), sc(cy-rim_r), sc(cx+rim_r), sc(cy+rim_r)],
              outline=rim_color, width=max(2,int(5*S)))
    # spokes
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        line(d, (cx+hub_r*math.cos(a), cy+hub_r*math.sin(a)),
             (cx+rim_r*0.98*math.cos(a), cy+rim_r*0.98*math.sin(a)), rim_color, 1.4)
    # hub
    d.ellipse([sc(cx-hub_r), sc(cy-hub_r), sc(cx+hub_r), sc(cy+hub_r)], fill=(40,40,40))
    d.ellipse([sc(cx-hub_r*0.45), sc(cy-hub_r*0.45), sc(cx+hub_r*0.45), sc(cy+hub_r*0.45)], fill=(190,190,190))

def spring(d, p1, p2, coils=7, width=36, color=(120,120,120), wire=4):
    x1,y1 = p1; x2,y2 = p2
    dx,dy = x2-x1, y2-y1
    length = math.hypot(dx,dy)
    ux,uy = dx/length, dy/length
    nx,ny = -uy, ux
    pts = [(x1,y1)]
    n = coils*2
    for i in range(1,n):
        t = i/n
        s = (i % 2) * 2 - 1
        pts.append((x1+dx*t + nx*width*s*0.5, y1+dy*t + ny*width*s*0.5))
    pts.append((x2,y2))
    for a,b in zip(pts, pts[1:]):
        line(d, a, b, color, wire)
    # end eyes
    for p in (p1,p2):
        d.ellipse([sc(p[0]-12), sc(p[1]-12), sc(p[0]+12), sc(p[1]+12)], outline=INK, width=int(2*S))

# =============================================================================
# SIDE VIEW
# =============================================================================
W, H = 2400, 1700
img = Image.new("RGB", (W*S, H*S), WHITE)
d = ImageDraw.Draw(img)

# coordinate mapping: canvas mm = 500 + 1000*x_mm, y = 1300 - z_mm
GROUND = 1300
def P(x_mm, z_mm):
    return (500 + x_mm, GROUND - z_mm)

# ground
line(d, (80, GROUND), (W-80, GROUND), (120,120,120), 2)
# subtle grid every 100mm
for gx in range(100, W-100, 100):
    line(d, (gx, GROUND+2), (gx, GROUND+10), (180,180,180), 1)
for gz in range(100, 1200, 100):
    gy = GROUND-gz
    line(d, (80, gy), (90, gy), (180,180,180), 1)

# wheels
wheel(d, P(0,286)[0], P(0,286)[1], 286, 203, knobby=True, spokes=24, hub_r=32, rim_color=(230,230,230))
wheel(d, P(1150,127)[0], P(1150,127)[1], 127, 85, knobby=True, spokes=8, hub_r=62, rim_color=(35,35,35))

# fork legs
for off in (-50, 50):
    line(d, P(0,286), P(190,800), (35,35,35), 9)
# fork crown
line(d, (P(185,800)[0]-30, P(185,800)[1]+28), (P(185,800)[0]+30, P(185,800)[1]-28), (35,35,35), 12)
# head tube
line(d, P(185,805), P(105,945), (35,35,35), 14)
# stem / handlebar
line(d, P(100,955), P(70,1035), (35,35,35), 9)
hb = P(70,1050)
d.ellipse([sc(hb[0]-28), sc(hb[1]-28), sc(hb[0]+28), sc(hb[1]+28)], outline=(20,20,20), width=int(5*S))
# display
line(d, P(70,1050), P(85,1110), (35,35,35), 7)
line(d, (P(85,1110)[0]-90, P(85,1110)[1]+8), (P(85,1110)[0]+60, P(85,1110)[1]-8), (50,50,50), 16)
# headlight
hl = P(390,720)
d.ellipse([sc(hl[0]-26), sc(hl[1]-26), sc(hl[0]+26), sc(hl[1]+26)], fill=(245,230,170), outline=(40,40,40), width=int(3*S))
# front gusset
line(d, P(185,795), P(365,770), (30,30,30), 18)
# main beam: polygon
x1,z1 = 185,795
x2,z2 = 1025,425
dx,dz = x2-x1, z2-z1
L = math.hypot(dx,dz)
ux,uz = dx/L, dz/L
px,pz = -uz, ux
half = 57.5
pts = [(P(x1+px*half, z1+pz*half)), (P(x2+px*half, z2+pz*half)),
       (P(x2-px*half, z2-pz*half)), (P(x1-px*half, z1-pz*half))]
d.polygon([(sc(x),sc(y)) for x,y in pts], fill=(35,35,35))
# beam accent
line(d, P(250,760), P(950,470), (235,150,80), 4)
# side panel
line(d, P(330,770), P(900,500), (90,90,90), 6)

# seat
seat_c = P(945,475)
# seat cushion ellipse
d.ellipse([sc(seat_c[0]-300), sc(seat_c[1]-75), sc(seat_c[0]+300), sc(seat_c[1]+75)],
          fill=(145,105,75), outline=(80,55,35), width=int(3*S))
# nose
d.ellipse([sc(P(755,460)[0]-140), sc(P(755,460)[1]-55), sc(P(755,460)[0]+140), sc(P(755,460)[1]+55)],
          fill=(145,105,75), outline=(80,55,35), width=int(3*S))
# backrest
d.ellipse([sc(P(1115,495)[0]-80), sc(P(1115,495)[1]-105), sc(P(1115,495)[0]+80), sc(P(1115,495)[1]+105)],
          fill=(145,105,75), outline=(80,55,35), width=int(3*S))
# seat pan
line(d, P(700,430), P(1200,430), (40,40,40), 8)
# seat post
line(d, P(950,410), P(950,455), (40,40,40), 10)

# rear subframe / seat base
line(d, P(1025,425), P(1145,310), (40,40,40), 15)
line(d, P(1145,310), P(1150,240), (40,40,40), 17)
# rear subframe box
line(d, P(1090,310), P(1150,240), (45,45,45), 35)

# rear suspension arms
line(d, P(950,380), P(1145,310), (60,60,60), 9)
line(d, P(1070,380), P(1145,310), (60,60,60), 9)
line(d, P(930,190), P(1145,160), (60,60,60), 9)
line(d, P(1080,190), P(1145,160), (60,60,60), 9)
# upright
line(d, P(1145,310), P(1145,160), (35,35,35), 14)
# coilover
spring(d, P(1030,235), P(1005,455), coils=6, width=38, color=(200,200,200), wire=5)
line(d, P(1030,235), P(1005,455), (55,55,55), 4)
# rear axle / hub
line(d, P(1150,127), P(1150,127), (0,0,0), 1)

# wheelie bar
line(d, P(1250,185), P(1365,60), (55,55,55), 5)
line(d, P(1365,60), P(1380,45), (55,55,55), 5)
roller = P(1380,45)
d.ellipse([sc(roller[0]-30), sc(roller[1]-30), sc(roller[0]+30), sc(roller[1]+30)],
          fill=(235,235,235), outline=(80,80,80), width=int(3*S))

# dimension: overall length (no wheelie bar)
dim_h(d, P(-286,0)[0], P(1277,0)[0], GROUND+95, "1556 mm（不含防翻尾轮）", ORANGE, 27)
# wheelbase
dim_h(d, P(0,0)[0], P(1150,0)[0], GROUND+170, "轴距 1150 mm", ORANGE, 27)
# seat height
dim_v(d, 1280, GROUND, P(945,550)[1], "座高约 550", ORANGE, 25, side="right")
# handlebar height
dim_v(d, 380, GROUND, P(70,1050)[1], "车把约 1050", ORANGE, 25, side="left")
# ground clearance

# overall height
dim_v(d, 1900, GROUND, P(85,1130)[1], "全高约 1130", ORANGE, 24, side="right")
# head angle arc
# approximate arc at head tube
arc_center = P(185,805)
r = 150
d.arc([sc(arc_center[0]-r), sc(arc_center[1]-r), sc(arc_center[0]+r), sc(arc_center[1]+r)],
      start=238, end=270, fill=BLUE, width=int(3*S))
text(d, (arc_center[0]+30, arc_center[1]-70), "68°", 26, BLUE, "lm", bold=True)

# labels with leader lines
def label(point, txt, offset, size=25, color=INK, bold=False):
    px,py = point
    tx,ty = px+offset[0], py+offset[1]
    line(d, (px,py), (tx,ty), (140,140,140), 1.5)
    text(d, (tx,ty), txt, size=size, fill=color, anchor="lm" if offset[0]>=0 else "rm", bold=bold)

label(P(0,286), "前轮 20×4.0 胖胎", (-20, -330), 25)
label(P(1150,127), "后轮 10×3.0 轮毂电机", (30, -210), 24)
label(P(1030,345), "双A臂独立悬挂", (-330, -100), 24)
label(P(950,475), "宽体皮质鞍座", (-80, -150), 24)
label(P(300,770), "主梁式电池仓", (120, -100), 24)
label(P(160,900), "68°头管 / 约65mm拖曳距", (-120, -40), 23)
label(P(1380,45), "防翻尾轮（选装）", (40, -100), 24)
label(P(500,700), "前叉行程约100–120mm", (-330, -20), 23)

# title / notes
text(d, (100, 80), "三角兽 / Tri-3 侧视概念尺寸图", 44, INK, "la", bold=True)
text(d, (100, 135), "单位：mm　|　尺寸为概念估算　|　按标注读数，加工前用实物复核", 24, GREY, "la")
# note box
bx, by = 1750, 80
d.rectangle([sc(bx), sc(by), sc(W-80), sc(by+205)], outline=(200,200,200), width=int(1.5*S), fill=(248,248,248))
text(d, (bx+20, by+15), "读取顺序", 25, INK, "la", bold=True)
text(d, (bx+20, by+55), "① 前轮 20×4.0（Ø572，宽约100）", 20, INK, "la")
text(d, (bx+20, by+90), "② 轴距 1150 / 后轮距 640", 22, INK, "la")
text(d, (bx+20, by+125), "③ 头管 68° / 拖曳距约 65", 22, INK, "la")
text(d, (bx+20, by+160), "④ 加工前用实物复核", 22, RED, "la", bold=True)
# scale bar
line(d, (100, 1600), (200, 1600), INK, 4)
for i in range(0, 101, 20):
    x = 100 + i
    line(d, (x, 1590), (x, 1610), INK, 2)
text(d, (150, 1620), "100 mm", 20, INK, "ma")
text(d, (W-90, 1620), "概念模型：TRI-3 / 单位 mm", 20, GREY, "ra")

# downsample
img = img.resize((W, H), Image.LANCZOS)
img.save(os.path.join(OUT, "三角兽_尺寸示意_侧视.png"))
print("saved side")

# =============================================================================
# REAR VIEW
# =============================================================================
W2, H2 = 1800, 1500
img2 = Image.new("RGB", (W2*S, H2*S), WHITE)
d2 = ImageDraw.Draw(img2)
GROUND2 = 1220
def R2(x_mm, z_mm):
    # x_mm is lateral y, 0 center; z height
    return (900 + x_mm, GROUND2 - z_mm)

# ground
line(d2, (80, GROUND2), (W2-80, GROUND2), (120,120,120), 2)
# wheels
wheel(d2, R2(-320,127)[0], R2(-320,127)[1], 127, 85, knobby=True, spokes=8, hub_r=62, rim_color=(35,35,35))
wheel(d2, R2(+320,127)[0], R2(+320,127)[1], 127, 85, knobby=True, spokes=8, hub_r=62, rim_color=(35,35,35))
# rear track dimension
dim_h(d2, R2(-320,0)[0], R2(320,0)[0], GROUND2+85, "后轮距 640", ORANGE, 28)
# overall width
dim_h(d2, R2(-360,0)[0], R2(360,0)[0], GROUND2+155, "车把/整宽约 720", ORANGE, 26)
# rear axle line
line(d2, R2(-320,127), R2(320,127), (80,80,80), 2)
# seat
seat_c2 = R2(0,475)
d2.ellipse([sc(seat_c2[0]-225), sc(seat_c2[1]-75), sc(seat_c2[0]+225), sc(seat_c2[1]+75)],
           fill=(145,105,75), outline=(80,55,35), width=int(3*S))
# seat back
sb = R2(0,520)
d2.ellipse([sc(sb[0]-215), sc(sb[1]-95), sc(sb[0]+215), sc(sb[1]+95)],
           fill=(145,105,75), outline=(80,55,35), width=int(3*S))
# suspension arms left/right
for sign in (-1, 1):
    y = sign*100
    line(d2, R2(y,380), R2(sign*270,310), (50,50,50), 9)
    line(d2, R2(y,380), R2(sign*270,310), (50,50,50), 9)
    line(d2, R2(y,190), R2(sign*275,160), (50,50,50), 9)
    # coilover
    spring(d2, R2(sign*195,235), R2(sign*85,455), coils=6, width=34, color=(190,190,190), wire=5)
    line(d2, R2(sign*195,235), R2(sign*85,455), (55,55,55), 4)
    # upright
    line(d2, R2(sign*258,310), R2(sign*258,160), (35,35,35), 14)
    # hub
    d2.ellipse([sc(R2(sign*320,127)[0]-62), sc(R2(sign*320,127)[1]-62), sc(R2(sign*320,127)[0]+62), sc(R2(sign*320,127)[1]+62)],
               fill=(40,40,40))
    d2.ellipse([sc(R2(sign*320,127)[0]-26), sc(R2(sign*320,127)[1]-26), sc(R2(sign*320,127)[0]+26), sc(R2(sign*320,127)[1]+26)],
               fill=(180,180,180), outline=(50,50,50), width=int(2*S))
# central frame
line(d2, R2(-70,330), R2(70,330), (30,30,30), 40)
line(d2, R2(0,330), R2(0,250), (30,30,30), 35)
# wheelie bar
line(d2, R2(-30,180), R2(-70,40), (55,55,55), 5)
line(d2, R2(30,180), R2(70,40), (55,55,55), 5)
line(d2, R2(-70,40), R2(70,40), (55,55,55), 5)
for sign in (-1,1):
    d2.ellipse([sc(R2(sign*70,40)[0]-25), sc(R2(sign*70,40)[1]-25), sc(R2(sign*70,40)[0]+25), sc(R2(sign*70,40)[1]+25)],
               fill=(235,235,235), outline=(80,80,80), width=int(3*S))
# seat height
dim_v(d2, 120, GROUND2, R2(0,550)[1], "座高约 550", ORANGE, 25, side="right")
# labels
text(d2, (100, 80), "三角兽 / Tri-3 后视概念尺寸图", 40, INK, "la", bold=True)
text(d2, (100, 130), "双A臂 + 两支独立减震；后轮保持近垂直，车身绕纵向轴侧倾", 23, GREY, "la")
# note box
d2.rectangle([sc(1120), sc(70), sc(W2-80), sc(250)], outline=(200,200,200), width=int(1.5*S), fill=(248,248,248))
text(d2, (1140, 85), "侧倾角说明", 25, INK, "la", bold=True)
text(d2, (1140, 120), "品牌宣称：26°", 22, INK, "la")
text(d2, (1140, 155), "首台样车建议：先限 20°", 22, ORANGE, "la", bold=True)
text(d2, (1140, 190), "达到26°需约140mm/侧行程", 20, GREY, "la")
text(d2, (100, 1500), "概念尺寸，非原厂图纸；26°为品牌宣称值，首台样车建议先限制在20°。", 22, RED, "la", bold=True)
img2 = img2.resize((W2, H2), Image.LANCZOS)
img2.save(os.path.join(OUT, "三角兽_尺寸示意_后视.png"))
print("saved rear")
