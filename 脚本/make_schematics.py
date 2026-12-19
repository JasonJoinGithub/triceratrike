from PIL import Image, ImageDraw, ImageFont
import math, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付")
FONT = "/System/Library/Fonts/PingFang.ttc"
S = 2

def font(size):
    return ImageFont.truetype(FONT, size*S)

def sc(v): return int(round(v*S))
def line(d,p1,p2,fill=(20,20,20),width=4):
    d.line([sc(p1[0]),sc(p1[1]),sc(p2[0]),sc(p2[1])],fill=fill,width=max(1,int(width*S)))
def arrow(d,p1,p2,fill=(20,20,20),width=3,head=14):
    line(d,p1,p2,fill,width)
    ang=math.atan2(p2[1]-p1[1],p2[0]-p1[0])
    for a in (ang+math.pi*0.82,ang-math.pi*0.82):
        d.line([sc(p2[0]),sc(p2[1]),sc(p2[0]+head*math.cos(a)),sc(p2[1]+head*math.sin(a))],fill=fill,width=max(1,int(width*S)))
def text(d,xy,s,size=28,fill=(18,18,18),anchor="ma",bold=False):
    f=font(size)
    if bold:
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
            d.text((sc(xy[0]+dx),sc(xy[1]+dy)),s,font=f,fill=fill,anchor=anchor)
    else:
        d.text((sc(xy[0]),sc(xy[1])),s,font=f,fill=fill,anchor=anchor)

def box(d, xy, wh, title, sub="", fill=(246,246,246), outline=(60,60,60), color=(18,18,18), title_size=28, sub_size=21):
    x,y=xy; w,h=wh
    d.rounded_rectangle([sc(x),sc(y),sc(x+w),sc(y+h)], radius=sc(18), fill=fill, outline=outline, width=int(3*S))
    text(d,(x+w/2,y+22),title,title_size,color,"ma",bold=True)
    if sub:
        # split sub into lines
        lines=sub.split("\n")
        for i,ln in enumerate(lines):
            text(d,(x+w/2,y+62+i*(sub_size+10)),ln,sub_size,color,"ma")

# =============================================================================
# WIRING BLOCK DIAGRAM
# =============================================================================
W,H=2000,1450
img=Image.new("RGB",(W*S,H*S),"white")
d=ImageDraw.Draw(img)
text(d,(80,60),"三角兽 / Tri-3 电气接线示意（框图）",46,(18,18,18),"la",bold=True)
text(d,(80,115),"按 48V / 14S5P / 1260Wh / 双电机 方案绘制；具体线序以控制器、仪表、电池说明书为准。",23,(90,90,90),"la")

# battery
box(d,(80,520),(360,320),"电池 14S5P 50S","1260Wh / 50.4V\n25Ah / 80A BMS\n满电 58.8V",fill=(252,244,238),outline=(180,80,20),title_size=28,sub_size=21)
# fuse + kill switch
box(d,(510,590),(300,160),"主保险 + 急停","80A 保险；急停开关\n装在电池正极出口",fill=(255,250,235),outline=(180,120,20),title_size=26,sub_size=20)
# controllers
box(d,(960,350),(320,200),"控制器 L","48V 40A 正弦波\n三相 + 霍尔",fill=(238,244,252),outline=(30,80,160),title_size=27,sub_size=21)
box(d,(960,760),(320,200),"控制器 R","48V 40A 正弦波\n三相 + 霍尔",fill=(238,244,252),outline=(30,80,160),title_size=27,sub_size=21)
# motors
box(d,(1360,360),(360,180),"后轮电机 L","10寸 48V 1750W\n齿轮减速 / 轮毂",fill=(240,248,240),outline=(30,120,70),title_size=27,sub_size=21)
box(d,(1360,770),(360,180),"后轮电机 R","10寸 48V 1750W\n齿轮减速 / 轮毂",fill=(240,248,240),outline=(30,120,70),title_size=27,sub_size=21)
# display / NFC
box(d,(780,150),(420,150),"全彩仪表 + NFC","钥匙/刷卡上电；显示速度\n电压、里程、故障码",fill=(240,248,252),outline=(30,110,150),title_size=27,sub_size=20)
# throttle / brakes
box(d,(1260,170),(300,120),"油门转把","thumb throttle",fill=(244,244,244),outline=(80,80,80),title_size=25,sub_size=20)
box(d,(1600,170),(300,120),"左右刹车","油刹 + 刹车断电信号",fill=(244,244,244),outline=(80,80,80),title_size=25,sub_size=20)
# DC-DC and lights
box(d,(760,1120),(380,180),"DC-DC 48V→12V","10A；仅供灯/喇叭\n不要给控制器供电",fill=(252,246,238),outline=(180,90,20),title_size=26,sub_size=20)
box(d,(1280,1120),(520,180),"灯 / 喇叭","前大灯、尾灯/刹车灯、喇叭\n全部 12V，保险独立",fill=(248,248,248),outline=(80,80,80),title_size=26,sub_size=20)
# charger port
box(d,(80,1080),(360,140),"充电口","58.8V 5A；带保险\n充电时断开主回路",fill=(248,248,248),outline=(80,80,80),title_size=25,sub_size=20)

# wires
# battery + -> fuse
arrow(d,(440,650),(510,650),(200,35,35),5)
text(d,(475,620),"主正 8AWG",19,(200,35,35),"ma",bold=True)
# battery - -> negative bus
line(d,(260,840),(260,1000),(30,30,30),5)
line(d,(260,1000),(860,1000),(30,30,30),5)
line(d,(860,1000),(860,450),(30,30,30),5)
arrow(d,(860,450),(960,450),(30,30,30),4)
arrow(d,(860,860),(960,860),(30,30,30),4)
text(d,(520,1015),"主负 8AWG",19,(30,30,30),"ma",bold=True)
# fuse -> positive bus
line(d,(810,650),(900,650),(200,35,35),5)
line(d,(900,650),(900,500),(200,35,35),5)
line(d,(900,650),(900,860),(200,35,35),5)
arrow(d,(900,500),(960,500),(200,35,35),4)
arrow(d,(900,860),(960,860),(200,35,35),4)
text(d,(880,475),"分到两路控制器",18,(200,35,35),"ra",bold=True)
# controllers -> motors (phase)
for y in (450,860):
    arrow(d,(1280,y),(1360,y),(230,120,20),5)
    text(d,(1320,y-28),"三相 12AWG",16,(230,120,20),"ma",bold=True)
# display signal to controllers
line(d,(900,300),(900,350),(30,100,180),3)
line(d,(1000,300),(1000,350),(30,100,180),3)
text(d,(950,318),"信号/供电",17,(30,100,180),"ma",bold=True)
# throttle to controllers
line(d,(1410,290),(1410,320),(30,100,180),3)
line(d,(1410,320),(1100,320),(30,100,180),3)
line(d,(1100,320),(1100,350),(30,100,180),4)
text(d,(1250,300),"油门信号",17,(30,100,180),"ma",bold=True)
# brake to controllers
line(d,(1750,290),(1750,300),(30,100,180),3)
line(d,(1750,300),(1060,300),(30,100,180),3)
line(d,(1060,300),(1060,350),(30,100,180),4)
text(d,(1460,282),"刹车断电",17,(30,100,180),"ma",bold=True)
# battery to DC-DC
line(d,(440,760),(700,760),(200,35,35),4)
line(d,(700,760),(700,1120),(200,35,35),4)
text(d,(560,780),"48V 取电 16AWG",17,(200,35,35),"ma",bold=True)
# DC-DC to lights
arrow(d,(1140,1210),(1280,1210),(230,150,20),4)
text(d,(1210,1180),"12V",18,(230,150,20),"ma",bold=True)
# charger to battery
line(d,(260,1080),(260,840),(80,80,80),3)
text(d,(300,960),"充电",18,(80,80,80),"ma",bold=True)

# notes box
d.rounded_rectangle([sc(80),sc(250),sc(660),sc(480)], radius=sc(16), fill=(255,250,245), outline=(200,100,40), width=int(2*S))
text(d,(100,265),"接线纪律",26,(180,60,20),"la",bold=True)
notes=[
 "1. 先接保险丝，再接控制器；主正极先串 80A 保险。",
 "2. 所有插拔先断电；第一次上电让电机悬空，确认转向。",
 "3. 刹车断电信号必须接控制器；没有刹车断电不下地。",
 "4. 48V 不能直接接灯/喇叭，必须经过 DC-DC。",
 "5. 电池、控制器、电机线序以实物说明书为准。",
]
for i,n in enumerate(notes):
    text(d,(100,305+i*32),n,18,(60,40,30),"la")

text(d,(W-80,H-40),"概念框图，不替代电气原理图；请让有经验的电工/电动车维修师傅复核。",19,(160,40,40),"ra",bold=True)
img=img.resize((W,H),Image.LANCZOS)
img.save(os.path.join(OUT,"三角兽_接线示意.png"))
print("saved wiring")

# =============================================================================
# DOUBLE WISHBONE SCHEMATIC
# =============================================================================
W2,H2=1800,1200
img2=Image.new("RGB",(W2*S,H2*S),"white")
d2=ImageDraw.Draw(img2)
text(d2,(80,60),"后轮双A臂独立悬挂原理（单侧示意）",44,(18,18,18),"la",bold=True)
text(d2,(80,112),"车身可绕纵向轴侧倾；上/下A臂与转向节共同控制轮端外倾，减震器承担垂向载荷。",23,(90,90,90),"la")

# frame spine
d2.rounded_rectangle([sc(360),sc(300),sc(470),sc(900)], radius=sc(18), fill=(35,35,35), outline=(20,20,20), width=int(3*S))
text(d2,(415,250),"车架主梁",22,(30,30,30),"ma",bold=True)
# ground
line(d2,(200,1000),(1550,1000),(120,120,120),3)
# wheel (torus/capsule-ish)
cx,cy=1180,650
bpy=140
d2.ellipse([sc(cx-bpy),sc(cy-bpy),sc(cx+bpy),sc(cy+bpy)], fill=None, outline=(50,50,50), width=int(55*S))
d2.ellipse([sc(cx-70),sc(cy-70),sc(cx+70),sc(cy+70)], fill=(45,45,45))
d2.ellipse([sc(cx-26),sc(cy-26),sc(cx+26),sc(cy+26)], fill=(185,185,185), outline=(30,30,30), width=int(2*S))
# upright
line(d2,(1050,470),(1050,850),(35,35,35),22)
# upper A-arm
line(d2,(470,470),(1050,470),(50,50,50),10)
line(d2,(470,470),(950,470),(50,50,50),10)
# lower A-arm
line(d2,(470,820),(1050,820),(50,50,50),10)
line(d2,(470,820),(970,820),(50,50,50),10)
# joints
for p in [(1050,470),(1050,820),(470,470),(470,820),(950,470),(970,820)]:
    d2.ellipse([sc(p[0]-16),sc(p[1]-16),sc(p[0]+16),sc(p[1]+16)], fill=(210,210,210), outline=(40,40,40), width=int(2*S))
# coilover
line(d2,(650,850),(720,330),(50,50,50),5)
# spring zigzag
def spring2(d,p1,p2,coils=7,width=34,color=(80,130,200),wire=4):
    x1,y1=p1; x2,y2=p2; dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; nx,ny=-uy,ux
    pts=[(x1,y1)]; n=coils*2
    for i in range(1,n):
        t=i/n; s=(i%2)*2-1
        pts.append((x1+dx*t+nx*width*s*0.5,y1+dy*t+ny*width*s*0.5))
    pts.append((x2,y2))
    for a,b in zip(pts,pts[1:]): line(d,a,b,color,wire)
spring2(d2,(670,780),(730,400),coils=6,width=42,color=(70,120,190),wire=5)
# arrows for compression / extension
arrow(d2,(880,1000),(880,900),(200,40,40),4)
text(d2,(900,940),"压缩一侧",20,(200,40,40),"la",bold=True)
arrow(d2,(1380,1000),(1380,900),(30,120,70),4)
text(d2,(1400,940),"另一侧伸出",20,(30,120,70),"la",bold=True)
# labels
text(d2,(500,410),"上A臂",25,(30,30,30),"lm",bold=True)
text(d2,(500,760),"下A臂",25,(30,30,30),"lm",bold=True)
text(d2,(1090,370),"转向节 / 轮毂电机",23,(30,30,30),"la",bold=True)
text(d2,(740,300),"减震器 + 弹簧",23,(30,80,160),"la",bold=True)
text(d2,(1180,950),"后轮",23,(30,30,30),"ma",bold=True)
text(d2,(1300,520),"轮端保持近垂直",22,(30,90,60),"la",bold=True)
text(d2,(80,1050),"为什么用双A臂：上、下臂长度不同会改变车轮外倾；车身侧倾时，轮端仍能保持接地。",21,(80,80,80),"la")
text(d2,(80,1095),"代价：零件多、球头/衬套多、需要反复调校；3D打印件只能做演示，不能用于承载。",21,(180,60,20),"la",bold=True)
text(d2,(80,1140),"首台车建议限位20°，用限位带/限位块先验证，再逐步增加。",21,(180,60,20),"la",bold=True)
img2=img2.resize((W2,H2),Image.LANCZOS)
img2.save(os.path.join(OUT,"三角兽_后悬挂示意.png"))
print("saved suspension")
