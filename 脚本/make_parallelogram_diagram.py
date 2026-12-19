from PIL import Image, ImageDraw, ImageFont
import math, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付")
FONT = "/System/Library/Fonts/PingFang.ttc"
S = 2
W, H = 1800, 1300
img = Image.new("RGB", (W*S, H*S), "white")
d = ImageDraw.Draw(img)
def sc(v): return int(round(v*S))
def font(size): return ImageFont.truetype(FONT, size*S)
def line(p1,p2,fill=(20,20,20),width=4):
    d.line([sc(p1[0]),sc(p1[1]),sc(p2[0]),sc(p2[1])],fill=fill,width=max(1,int(width*S)))
def arrow(p1,p2,fill=(20,20,20),width=3,head=15):
    line(p1,p2,fill,width)
    a=math.atan2(p2[1]-p1[1],p2[0]-p1[0])
    for aa in (a+math.pi*0.82,a-math.pi*0.82):
        d.line([sc(p2[0]),sc(p2[1]),sc(p2[0]+head*math.cos(aa)),sc(p2[1]+head*math.sin(aa))],fill=fill,width=max(1,int(width*S)))
def text(xy,s,size=28,fill=(18,18,18),anchor="ma",bold=False):
    f=font(size)
    if bold:
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)):
            d.text((sc(xy[0]+dx),sc(xy[1]+dy)),s,font=f,fill=fill,anchor=anchor)
    else:
        d.text((sc(xy[0]),sc(xy[1])),s,font=f,fill=fill,anchor=anchor)
def spring(p1,p2,turns=7,width=34,color=(70,120,190),wire=5):
    x1,y1=p1; x2,y2=p2; dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; nx,ny=-uy,ux
    pts=[(x1,y1)]; n=turns*2
    for i in range(1,n):
        t=i/n; s=(i%2)*2-1
        pts.append((x1+dx*t+nx*width*s*0.5,y1+dy*t+ny*width*s*0.5))
    pts.append((x2,y2))
    for a,b in zip(pts,pts[1:]): line(a,b,color,wire)

text((80,60),"三角兽 / Tri-3 后悬挂：纵轴 pivot + 平行四边形（原理示意）",44,(18,18,18),"la",True)
text((80,112),"这不是原厂图纸；是一种能实现“车身侧倾、后轮近垂直”的候选机构。需要回正阻尼/限位，且要防止停车时倒向一侧。",23,(90,90,90),"la")

# ground
line((140,1120),(1660,1120),(120,120,120),3)
# main frame
d.rounded_rectangle([sc(820),sc(170),sc(980),sc(650)],radius=sc(18),fill=(35,35,35),outline=(20,20,20),width=int(3*S))
text((900,135),"主车架",26,(30,30,30),"ma",True)
# pivot
d.ellipse([sc(850),sc(570),sc(950),sc(670)],fill=(240,240,240),outline=(20,20,20),width=int(4*S))
d.ellipse([sc(885),sc(605),sc(915),sc(635)],fill=(200,60,20))
text((900,690),"纵轴 pivot",24,(180,60,20),"ma",True)
text((1080,600),"沿车身前后方向\n（X 轴）",20,(90,90,90),"la")
arrow((1060,630),(1160,630),(90,90,90),3)
# rear cradle / parallelogram (skewed slightly)
# top link
line((620,720),(1180,700),(50,50,50),10)
# bottom link
line((620,1000),(1180,980),(50,50,50),10)
# side links
line((620,720),(620,1000),(50,50,50),10)
line((1180,700),(1180,980),(50,50,50),10)
# pivot to cradle center
line((900,650),(900,760),(50,50,50),8)
text((900,775),"后桥 cradle / 平行四边形",22,(30,30,30),"ma",True)
# wheels (capsules)
for cx in (520,1280):
    x0,x1 = cx-42, cx+42
    y0,y1 = 850, 1210
    d.rounded_rectangle([sc(x0),sc(y0),sc(x1),sc(y1)],radius=sc(42),fill=(45,45,45),outline=(20,20,20),width=int(3*S))
    # tread
    for yy in range(870,1200,35):
        line((x0+6,yy),(x0+22,yy),(100,100,100),2)
        line((x1-22,yy),(x1-6,yy),(100,100,100),2)
    # hub
    d.ellipse([sc(cx-55),sc(1030-55),sc(cx+55),sc(1030+55)],fill=(80,80,80),outline=(20,20,20),width=int(2*S))
    d.ellipse([sc(cx-22),sc(1030-22),sc(cx+22),sc(1030+22)],fill=(190,190,190),outline=(30,30,30),width=int(2*S))
# coilovers
spring((640,980),(810,650),turns=6,width=36,color=(180,180,180),wire=5)
line((640,980),(810,650),(40,40,40),4)
spring((1160,960),(990,650),turns=6,width=36,color=(180,180,180),wire=5)
line((1160,960),(990,650),(40,40,40),4)
# return spring/damper at pivot
spring((900,540),(900,400),turns=5,width=50,color=(200,40,40),wire=4)
line((900,540),(900,400),(40,40,40),4)
text((1030,410),"回正弹簧/阻尼",23,(200,40,40),"la",True)
text((1030,445),"停车/低速防倒",20,(90,90,90),"la")
# limit strap
line((720,700),(720,560),(30,120,70),3)
text((740,545),"限位带",21,(30,120,70),"la",True)
# labels
text((280,740),"后轮（保持近垂直）",22,(30,30,30),"ma",True)
text((1500,740),"后轮（保持近垂直）",22,(30,30,30),"ma",True)
text((730,900),"上/下平行连杆",21,(30,30,30),"lm",True)
text((480,600),"车身侧倾",23,(180,60,20),"la",True)
arrow((760,640),(680,700),(180,60,20),3)
# bottom notes
text((80,1160),"工作方式：主车架绕纵轴 pivot 侧倾；后桥 cradle 的平行四边形变形，左右后轮保持近垂直；\n斜置避震提供支撑/吸震，回正弹簧或阻尼器提供低速回正，限位带限制最大侧倾。",21,(60,60,60),"la")
text((80,1230),"关键风险：pivot 轴承/衬套间隙、连杆卡滞、回正不足导致停车倒车、限位失效；必须做运动学干涉检查。",20,(180,60,20),"la",True)
img=img.resize((W,H),Image.LANCZOS)
img.save(os.path.join(OUT,"三角兽_后悬挂_纵轴平行四边形.png"))
print("saved")
