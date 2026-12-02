"""Original portfolio illustration plates. Run with Pillow, NumPy and SciPy."""
from pathlib import Path
from math import sin, cos, pi, hypot, atan2
import random
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
W, H = 1600, 800
rng = random.Random(9130)
np_rng = np.random.default_rng(9130)
PAPER = (249, 246, 237)
INK = (48, 53, 45)

def blank(size=(W,H)):
    return Image.new("RGBA",size)

def pts(points):
    return [(round(x),round(y)) for x,y in points]

def pigment(im):
    """Uneven pigment deposition across the dry edges of each painted shape."""
    a=np.array(im)
    h,w=a.shape[:2]
    if not a[:,:,3].any(): return im
    fine=np_rng.normal(0,1.2,(h,w)).astype(np.float32)
    small=Image.fromarray(np_rng.integers(65,190,(max(2,h//13),max(2,w//13)),dtype=np.uint8))
    wash=(np.asarray(small.resize((w,h),Image.Resampling.BICUBIC)).astype(float)-127)/19
    for k in range(3): a[:,:,k]=np.clip(a[:,:,k].astype(float)+fine+wash,0,255).astype(np.uint8)
    a[:,:,3]=np.clip(a[:,:,3].astype(float)*(1+np.clip(fine/100+wash/65,-.18,.05)),0,255).astype(np.uint8)
    return Image.fromarray(a)

def save(im, path, texture=True):
    if texture: im=pigment(im)
    path=ROOT/(path+'.webp')
    path.parent.mkdir(exist_ok=True,parents=True)
    im.save(path,method=6,quality=85,alpha_quality=83)
    return im

def curve(p0,p1,p2,p3,n=32):
    return [(p0[0]*(1-t)**3+3*p1[0]*t*(1-t)**2+3*p2[0]*t*t*(1-t)+p3[0]*t**3,
             p0[1]*(1-t)**3+3*p1[1]*t*(1-t)**2+3*p2[1]*t*t*(1-t)+p3[1]*t**3) for t in np.linspace(0,1,n)]

def stroke(im,points,col,width=2, taper=.18,rough=.35):
    if len(points)<2: return
    left=[];right=[]
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)]
        dx=b[0]-a[0];dy=b[1]-a[1];l=hypot(dx,dy) or 1
        n=i/max(1,len(points)-1); thick=width*.5*((1-n)*(1-taper)+taper)
        nx=-dy/l;ny=dx/l
        left.append((x+nx*(thick+rng.uniform(-rough,rough)),y+ny*thick))
        right.append((x-nx*(thick+rng.uniform(-rough,rough)),y-ny*thick))
    ImageDraw.Draw(im).polygon(pts(left+right[::-1]),fill=col)

def line(im,points,col,w=1):
    ImageDraw.Draw(im).line(pts(points),fill=col,width=max(1,round(w)),joint='curve')

def poly(im,points,col,outline=None,w=1):
    d=ImageDraw.Draw(im)
    d.polygon(pts(points),fill=col)
    if outline:line(im,points+[points[0]],outline,w)

def ellipse(im,x,y,rx,ry,col):
    ImageDraw.Draw(im).ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=col)

def flower(im,x,y,r,stage=2):
    if stage==0:
        ellipse(im,x,y,r*.45,r*.74,(145,73,61,218))
        line(im,[(x-r*.13,y+r*.6),(x+r*.25,y+r*.16)],(70,66,47,211))
        return
    k=5 if stage==2 else 3
    angle=rng.random()*pi
    for i in range(k):
        a=angle+i*2*pi/k
        p=[]
        for j in range(21):
            t=j/20*2*pi
            long=r*(.42+.44*cos(t));short=r*.40*sin(t)*(.88+.12*cos(t))
            p.append((x+long*cos(a)-short*sin(a),y+long*sin(a)+short*cos(a)))
        col=rng.choice([(199,131,117,246),(218,157,141,245),(183,107,97,247),(229,178,157,250),(209,137,125,255)])
        poly(im,p,col)
        line(im,[(x+.13*r*cos(a),y+.13*r*sin(a)),(x+.62*r*cos(a),y+.62*r*sin(a))],(149,85,74,180))
    ellipse(im,x,y,max(1,r*.17),max(1,r*.14),(151,96,48,245))
    for _ in range(3):
        t=rng.random()*2*pi
        ellipse(im,x+cos(t)*r*.19,y+sin(t)*r*.19,max(.5,r*.055),max(.5,r*.055),(241,214,166,245))

def branch_plate():
    im=blank()
    def woody(path,width,twigs=True):
        stroke(im,path,(60,58,47,249),width,.115,1)
        for _ in range(max(1,round(width/2.2))):
            o=rng.uniform(-.36,.36)*width
            cut=rng.randrange(0,max(1,len(path)//3))
            s=[(x,y+o*(1-i/len(path))) for i,(x,y) in enumerate(path)][cut:]
            line(im,s,rng.choice([(88,79,60,216),(111,100,72,202),(37,44,37,224)]),1)
        if twigs:
            for i in range(8,len(path),rng.randint(4,6)):
                x,y=path[i];a=rng.uniform(-2.75,-.55) if rng.random()<.53 else rng.uniform(1.35,3.05)
                ll=rng.uniform(12,42)
                tip=(x+ll*cos(a),y+ll*sin(a))
                twig=curve((x,y),(x+ll*cos(a)*.4,y+ll*sin(a)*.1),(tip[0]+5,tip[1]+3),tip,12)
                stroke(im,twig,(75,61,49,245),2.7,.4)
                for j in (4,8,11):
                    if rng.random()<.86:
                        vx,vy=twig[j];flower(im,vx+rng.uniform(-3,3),vy,rng.uniform(3.5,7.4),rng.choice([0,1,2,2,2]))
    paths=[
       (((1615,-32),(1514,42),(1461,80),(1368,97)),34),
       (((1380,94),(1301,111),(1260,64),(1160,107)),12),
       (((1277,87),(1221,107),(1212,128),(1167,143)),6),
       (((1465,66),(1440,99),(1452,136),(1370,176)),12),
       (((1402,156),(1370,165),(1353,167),(1327,196)),5),
       (((1524,29),(1488,58),(1442,18),(1390,43)),10),
       (((1585,1),(1541,56),(1545,129),(1485,154)),17),
       (((1525,108),(1518,154),(1530,173),(1495,206)),6),
       (((1342,100),(1310,133),(1308,147),(1252,166)),6),
       (((1458,70),(1436,55),(1399,77),(1364,67)),5),
       (((1221,87),(1195,80),(1181,85),(1156,81)),3.4),
    ]
    for path,w in paths: woody(curve(*path,48),w)
    return im

def rocks():
    im=blank()
    # Strata overlap down the bank; a lighter flat stone holds the seated figure.
    bed=[(1047,808),(1048,796),(1090,784),(1112,773),(1154,766),(1171,744),(1189,736),(1199,712),(1231,703),(1236,688),(1269,678),(1312,672),(1344,684),(1365,690),(1416,689),(1453,707),(1483,703),(1513,687),(1557,692),(1610,677),(1620,818)]
    poly(im,bed,(105,111,87,252))
    banks=[([(1067,798),(1129,782),(1184,761),(1239,749),(1280,744),(1327,713),(1372,704),(1356,737),(1287,765),(1229,793),(1183,807)],(145,146,115,252)), ([(1200,713),(1234,702),(1242,689),(1272,681),(1315,677),(1343,688),(1378,697),(1363,708),(1301,704),(1267,717),(1224,723)],(188,183,146,254)), ([(1231,725),(1280,714),(1313,707),(1359,710),(1313,722),(1288,739),(1259,742),(1220,755),(1184,755)],(111,114,88,246)), ([(1390,768),(1411,740),(1438,732),(1447,716),(1486,710),(1509,702),(1555,701),(1528,718),(1506,726),(1477,751),(1442,758)],(157,155,122,248))]
    for p,c in banks:poly(im,p,c)
    # Dry, broken nib strokes follow the dip of the strata.
    mask=im.getchannel('A');lines=blank()
    for _ in range(1600):
        x=rng.uniform(1060,1630);y=rng.uniform(660,825);ll=rng.uniform(4,36)*(1 if y<790 else 1.4)
        slope=rng.uniform(-.52,-.13)
        line(lines,[(x,y),(x+ll*.4,y+ll*slope*.6+rng.uniform(-1,1)),(x+ll,y+ll*slope)],rng.choice([(79,86,66,126),(68,77,59,100),(193,185,147,85),(156,157,123,120)]),rng.choice([1,1,1,2]))
    lines.putalpha(Image.fromarray(np.minimum(np.array(lines.getchannel('A')),np.array(mask))))
    im.alpha_composite(lines)
    line(im,bed[:-1],(75,84,65,202),2)
    for _ in range(170):
        x=rng.uniform(1120,1620)
        top=next((y for y in range(653,798) if mask.getpixel((min(1599,int(x)),y))>0),800)
        if 1218<x<1350 or top>798: continue
        y=top+rng.uniform(0,8);a=rng.uniform(-2.55,-.5);l=rng.uniform(3,15)
        stroke(im,curve((x,y),(x+l*.11,y-l*.4),(x+l*cos(a)*.8,y+l*sin(a)*.7),(x+l*cos(a),y+l*sin(a)),9),rng.choice([(68,85,60,235),(102,111,76,230),(145,149,100,220)]),rng.uniform(1.4,2.7),.1)
    return im

def reader(opened):
    im=blank()
    # A cross-legged student in cotton, seen in three-quarter profile, holding his sketchbook.
    ox,oy,s=1294,683,.96
    def trans(p): return [(ox+x*s,oy+y*s) for x,y in p]
    def fill(p,c,edge=None,w=1):poly(im,trans(p),c,edge,w)
    def draw(p,c,w=1):line(im,trans(p),c,w)
    def dot(x,y,a,b,c):ellipse(im,ox+x*s,oy+y*s,a*s,b*s,c)
    dark=(52,54,47,255); hair=(45,44,38,255); skin=(182,141,100,255); shade=(144,103,76,255)
    fill([(-10,-12),(-33,-18),(-53,-15),(-64,-7),(-60,-3),(-35,-2),(-15,1),(15,-1),(28,-8),(23,-18)],(53,65,64,255),dark)
    fill([(-34,-16),(-47,-26),(-59,-23),(-75,-15),(-79,-10),(-69,-6),(-48,-8),(-26,-3),(-2,-4),(13,-13),(12,-23)],(66,75,73,255),dark)
    draw([(-67,-16),(-47,-18),(-34,-11),(-10,-10)],(110,115,100,230),2)
    fill([(-38,-8),(-53,-8),(-72,-10),(-79,-9),(-76,-6),(-58,-3),(-39,-4)],(114,86,64,255),dark)
    fill([(-51,-4),(-63,-4),(-74,-7),(-86,-5),(-88,-2),(-76,1),(-51,1)],(71,59,49,255),dark)
    # Back and jacket folds.
    fill([(-12,-100),(-2,-104),(8,-96),(17,-90),(22,-81),(25,-59),(29,-37),(29,-20),(25,-13),(11,-12),(-5,-15),(-19,-20),(-23,-28),(-24,-52),(-28,-68),(-25,-84)],(156,72,52,255),(82,63,49,255),2)
    fill([(2,-95),(11,-91),(16,-82),(20,-62),(24,-40),(26,-23),(19,-22),(13,-44),(11,-67),(6,-80)],(178,94,67,255))
    fill([(-15,-81),(-11,-62),(-14,-42),(-21,-31),(-18,-23),(-8,-18),(10,-16),(18,-18),(11,-25),(4,-25),(-3,-32),(-7,-51),(-4,-67)],(128,62,49,240))
    for p in [[(18,-54),(14,-47),(13,-33)],[(20,-36),(16,-30),(15,-24)],[(-4,-27),(6,-22),(13,-22)],[(6,-88),(12,-76),(13,-71)]]:draw(p,(112,64,49,227))
    fill([(-16,-111),(-3,-111),(-2,-100),(-7,-92),(-15,-96),(-23,-103)],skin,(91,71,54,255))
    fill([(-18,-104),(-12,-100),(-6,-96),(-7,-90),(-17,-95),(-24,-100)],(205,158,122,255))
    fill([(-18,-100),(-9,-95),(-10,-90),(-24,-95)],(105,61,45,255))
    # Head facing the page, dark hair and a thin frame on the nose.
    fill([(-33,-128),(-21,-137),(-7,-132),(-1,-123),(-4,-110),(-11,-101),(-18,-102),(-25,-106),(-28,-113),(-34,-116),(-30,-120)],skin,(78,65,51,255))
    fill([(-33,-127),(-35,-133),(-30,-140),(-20,-143),(-7,-139),(-1,-133),(1,-123),(-3,-113),(-8,-110),(-11,-117),(-13,-123),(-22,-125),(-27,-129)],hair)
    for p in [[(-32,-134),(-26,-139),(-19,-140)],[(-26,-132),(-18,-136),(-12,-136)],[(-15,-129),(-9,-127),(-6,-122)]]:draw(p,(86,79,60,214))
    dot(-10,-117,2.7,4.2,skin);draw([(-11,-119),(-9,-117),(-11,-115)],shade)
    draw([(-31,-124),(-24,-124),(-16,-122),(-10,-121)],dark)
    draw([(-33,-123),(-30,-118),(-26,-118),(-24,-122)],dark)
    if opened:dot(-28,-121,1,.85,dark)
    else:draw([(-30,-121),(-27,-120)],dark)
    draw([(-27,-111),(-23,-110)],(100,70,51,255))
    # Cuffed sleeve, hand, folded pages, pencil.
    fill([(-21,-86),(-29,-84),(-33,-73),(-36,-60),(-43,-51),(-40,-45),(-32,-44),(-20,-57),(-14,-71),(-15,-81)],(172,83,58,255),(100,65,50,255))
    draw([(-27,-71),(-30,-64),(-31,-58)],(202,113,79,240),2)
    fill([(-43,-53),(-37,-48),(-41,-42),(-48,-47)],(115,62,48,255))
    fill([(-44,-49),(-54,-46),(-62,-52),(-65,-51),(-62,-45),(-54,-40),(-47,-42),(-41,-44)],skin,dark)
    fill([(-81,-49),(-65,-50),(-53,-46),(-41,-49),(-32,-48),(-44,-36),(-58,-37),(-69,-41)],(223,209,168,255),dark)
    draw([(-65,-48),(-58,-40),(-55,-38)],(140,129,98,255))
    draw([(-74,-46),(-68,-46),(-63,-43)],(139,139,116,255))
    draw([(-67,-50),(-63,-61)],dark,2)
    return im

def reeds(im,x,y,size,n=30,color=(64,78,54,235)):
    for _ in range(n):
        ix=x+rng.uniform(-.55,.55)*size;iy=y+rng.uniform(-.03,.04)*size
        dx=rng.uniform(-.25,.32)*size;dy=-rng.uniform(.18,.81)*size
        path=curve((ix,iy),(ix+dx*.07,iy+dy*.25),(ix+dx*.55,iy+dy*.94),(ix+dx,iy+dy),12)
        stroke(im,path,color,max(1,size*.019),.05)
        if rng.random()<.16:
            stroke(im,path[-4:],(105,93,62,218),max(2,size*.027),.5)

def assemble_home():
    save(branch_plate(),'home/branch')
    save(rocks(),'home/rock')
    state=rng.getstate()
    save(reader(True),'home/character-open');rng.setstate(state)
    save(reader(False),'home/character-closed')
    near=blank();reeds(near,1570,720,135,60);reeds(near,1468,726,54)
    save(near,'home/near-right')
    left=blank()
    for j in range(70):
        x=rng.uniform(-8,420);y=761+sin(x/97)*4+rng.uniform(-5,27)
        ln=rng.uniform(8,46)
        stroke(left,curve((x,y),(x+ln*.2,y+1),(x+ln*.7,y-1),(x+ln,y),9),(119,137,118,rng.randrange(35,76)),rng.uniform(1,2.6),.05)
    save(left,'home/near-left')

if __name__=="__main__": assemble_home()
