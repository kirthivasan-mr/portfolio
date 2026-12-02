"""Prepare responsive landscape layers and smaller illustrated section plates."""
from paint import *

def smooth(a,b,x):
    q=np.clip((x-a)/(b-a),0,1)
    return q*q*(3-2*q)

def landscape():
    source=SOURCE/'mountains-source.webp'
    raw=Image.open(source).convert("RGB").resize((W,H),Image.Resampling.LANCZOS)
    pixels=np.array(raw,dtype=float);reference=np.median(pixels[45:220,230:530],axis=(0,1))
    paper=np.array(PAPER)
    yy,xx=np.mgrid[:H,:W];x=xx/W;y=yy/H
    # Retain mountain detail while transferring the print onto the page's pale paper.
    light=np.clip(np.sum(pixels*np.array([.26,.62,.12]),axis=2)/np.dot(reference,[.26,.62,.12]),0,1.04)**2.2
    shifted=pixels+(paper-reference)[None,None,:]*light[:,:,None]
    left=.09+.91*smooth(.24,.64,x)+.20*smooth(.83,1,y)*(1-smooth(.24,.64,x))
    shifted=paper+(shifted-paper)*np.clip(left,.08,1)[:,:,None]
    plate=Image.fromarray(np.uint8(np.clip(shifted,0,255)))
    ridge=.90-.60*x+.055*np.sin(x*15)-.027*np.sin(x*39)
    alpha=smooth(ridge-.025,ridge+.055,y)
    # A diffuse continuation of the far range remains behind the independently moving midground.
    distant=Image.blend(plate.filter(ImageFilter.GaussianBlur(8)),Image.new("RGB",(W,H),PAPER),.22)
    mask=Image.fromarray(np.uint8(alpha*255))
    far=Image.composite(distant,plate,mask).convert("RGBA")
    aff=np.maximum(0,np.minimum(1,1-((x-.28)**2*1.8+(y-.61)**2*.40)))
    far.putalpha(Image.fromarray(np.uint8(np.clip(.92+.08*aff,0,1)*255)))
    save(far,'home/far',False)
    mid=plate.convert('RGBA');mid.putalpha(mask);save(mid,'home/mid',False)
    return plate

def pine(im,x,y,scale=1,old=True):
    def xy(p):return [(x+a*scale,y+b*scale) for a,b in p]
    def stem(points,w):
        linep=curve(*xy(points),30)
        stroke(im,linep,(60,65,49,255),w*scale,.14,.5)
        if w>7:
            line(im,[(a+1*scale,b) for a,b in linep[1:-2]],(134,123,87,230),max(1,scale*1.2))
    limbs=[([(0,0),(18,-34),(-29,-37),(-3,-67)],13),([(-3,-65),(18,-87),(3,-113),(18,-134)],8),([(-3,-60),(-17,-77),(-54,-63),(-67,-87)],8),([(4,-75),(25,-87),(45,-75),(65,-95)],7),([(8,-104),(-5,-118),(-24,-105),(-35,-120)],6),([(12,-116),(24,-129),(39,-120),(47,-133)],4)]
    if not old:limbs=[([(0,0),(1,-13),(-4,-38),(4,-74)],6),([(0,-25),(-9,-39),(-20,-37),(-26,-42)],3),([(0,-47),(9,-55),(20,-52),(23,-60)],3)]
    for p,w in limbs:stem(p,w)
    foliage=[(-61,-88,37),(-37,-81,26),(53,-96,31),(28,-95,22),(-24,-121,26),(23,-138,26),(48,-133,16)] if old else [(-21,-46,13),(17,-60,11),(4,-75,13)]
    for xx,yy,r in foliage:
        for _ in range(round(r*3)):
            ax=rng.uniform(-r,r);ay=-(1-(ax/r)**2)*rng.uniform(0,r*.48)+rng.uniform(-2,2)
            px=x+(xx+ax)*scale;py=y+(yy+ay)*scale
            c=rng.choice([(67,82,58,234),(83,102,72,233),(109,126,90,232),(123,138,95,223)])
            rr=rng.uniform(2,6)*scale
            for n in range(5):
                ang=-pi*.91+n*pi*.2+rng.uniform(-.14,.14)
                line(im,[(px,py),(px+cos(ang)*rr,py+sin(ang)*rr)],c,scale*.8)

def stone(im,x,y,s):
    outline=[(-119,14),(-108,-3),(-87,-10),(-68,-27),(-43,-31),(-25,-43),(7,-37),(37,-40),(60,-29),(85,-25),(104,-7),(121,8),(106,15),(64,20),(20,24),(-22,22),(-73,24)]
    p=[(x+a*s,y+b*s) for a,b in outline]
    poly(im,p,(155,158,134,255),(84,93,78,236),2*s)
    for off,color in [(0,(201,194,162,245)),(12,(177,180,150,240))]:
        q=[(-103,-3),(-71,-22),(-40,-26),(-25,-37),(6,-33),(21,-35),(8,-28),(-24,-23),(-44,-12),(-66,-13),(-91,-1)]
        poly(im,[(x+a*s+off,y+b*s+off*.35) for a,b in q],color)
    for _ in range(66):
        a=rng.uniform(-85,80);b=rng.uniform(-20,13);ll=rng.uniform(4,14)
        line(im,[(x+a*s,y+b*s),(x+(a+ll)*s,y+(b-ll*.37)*s)],(102,115,92,rng.randint(95,180)))

def tools_plate(kind):
    im=blank((620,360));c=INK
    if kind=='stone':
        stone(im,312,195,1.17)
        for scale in (.62,.80):
            p=[(311+cos(t)*167*scale,227+sin(t)*29*scale) for t in np.linspace(.12*pi,.90*pi,65)]
            line(im,p,(143,157,140,187),1)
    elif kind=='paper':
        for xd,yd in ((0,10),(-5,6),(0,0)):
            poly(im,[(189+xd,126+yd),(366+xd,87+yd),(438+xd,204+yd),(240+xd,249+yd)],(226,216,186,252),(102,104,82,235),2)
        for j in range(5):
            a=(225+j*6,147+j*13);b=(332+j*6+12*sin(j),122+j*13)
            line(im,[a,b],(133,137,111,203),2)
        poly(im,[(402,211),(425,184),(438,204)],(191,181,150,225),(122,120,95,226))
    elif kind=='ink':
        poly(im,[(225,133),(242,118),(305,118),(323,134),(316,211),(310,222),(234,222),(225,205)],(69,76,65,255),(51,59,49,255),3)
        poly(im,[(240,111),(306,111),(305,132),(242,135)],(110,105,82,255),c,2)
        poly(im,[(247,105),(300,104),(302,116),(245,118)],(154,132,91,250),c,2)
        poly(im,[(240,154),(309,151),(306,202),(243,202)],(215,202,164,255))
        ellipse(im,274,178,11,15,(157,76,61,255))
        for off in range(4):line(im,[(232+off*2,149),(234+off*2,201)],(138,148,119,210))
        for i in range(9):
            xx=rng.uniform(335,400);yy=rng.uniform(178,224);rr=rng.uniform(2,9)
            ellipse(im,xx,yy,rr,rr*.49,(70,79,65,223))
    elif kind=='brush':
        poly(im,[(205,244),(214,220),(242,195),(265,181),(275,191),(261,207),(238,224)],(50,59,49,255),c,2)
        poly(im,[(260,186),(271,196),(294,173),(283,163)],(153,142,112,255),c,2)
        poly(im,[(283,163),(294,174),(404,77),(398,69)],(147,104,60,255),c,2)
        line(im,[(286,165),(399,72)],(215,170,104,255),3)
        for j in range(6):line(im,[(211+j*2,235-j),(250+j*2,200),(264+j,193)],(102,105,78,227))
        for j in range(4):line(im,[(266+j*5,183-j*4),(274+j*5,190-j*4)],(77,81,65,255),2)
    return im

def crane_plate():
    im=blank((620,360))
    for xo,yo,s in [(0,0,1),(148,-35,.45)]:
        def q(p): return [(a*s+xo+(1-s)*140,b*s+yo+(1-s)*190) for a,b in p]
        poly(im,q([(168,184),(190,169),(227,152),(244,124),(238,88),(252,107),(272,142),(277,163),(297,173),(316,160),(329,140),(339,146),(325,174),(304,191),(282,196),(247,197),(207,191)]),(221,219,196,255),INK,2)
        for i in range(7):
            p=[(264+i*2,155+i),(238+i*2.8,115+i*2),(233+i*2,81+i*2)]
            stroke(im,curve(*q([p[0],p[1],p[1],p[2]]),20),(63,70,56,244),(4-i*.25)*s,.08)
        line(im,q([(332,145),(339,139),(348,139),(359,144)]),(86,83,64,250),3)
        line(im,q([(238,191),(202,199),(182,205)]),(66,70,56,249),2)
        line(im,q([(243,193),(208,203),(190,210)]),(66,70,56,249),2)
        line(im,q([(337,141),(342,139)]),(169,74,56,248),3)
    return im

def small_sets(plate):
    def vignette(image):
        image=image.convert('RGBA');w,h=image.size
        yy,xx=np.mgrid[:h,:w];fade=smooth(0,.13,xx/w)*smooth(0,.13,1-xx/w)*smooth(0,.14,yy/h)*smooth(0,.13,1-yy/h)
        image.putalpha(Image.fromarray((fade*255).astype('uint8')))
        return image
    def small_canvas():return blank((620,360))
    save(vignette(plate.crop((110,500,1590,800)).resize((1120,228))),'work/pond-band',False)
    lake=vignette(plate.crop((440,280,1600,800)).resize((1000,448)));save(lake,'contact/lake',False)
    island=vignette(plate.crop((610,556,1150,796)).resize((620,360)));save(island,'contact/island',False)
    sap=small_canvas();pine(sap,317,281,1.9,False)
    save(sap,'profile/sapling');save(sap,'profile/bonsai-young')
    for typ,sc in [('bonsai-old',1.45),('tree',1.7)]:
        im=small_canvas();stone(im,314,280,1.05);pine(im,310,255,sc)
        save(im,'profile/'+typ)
    im=small_canvas()
    for x,y,l in [(225,311,230),(300,331,218),(383,300,248)]:
        lean=rng.uniform(-.20,.25)
        for i in range(6):
            a=(x+i*lean*l/6,y-i*l/6);b=(x+(i+1)*lean*l/6,y-(i+1)*l/6)
            stroke(im,[a,b],(99,119,78,230),7-i*.7,.86)
            line(im,[(a[0]-4,a[1]+1),(a[0]+4,a[1]-1)],(58,76,53,238),2)
            if i in (2,4,5):
                for side in (-1,1):
                    xx=a[0]+side*rng.uniform(29,54);yy=a[1]-rng.uniform(16,38)
                    line(im,[a,(xx,yy)],(77,90,63,235),2)
                    for j in range(5):
                        q=rng.uniform(.2,1);px=a[0]*(1-q)+xx*q;py=a[1]*(1-q)+yy*q
                        dy=rng.choice([-1,1])*rng.uniform(6,21);dx=side*rng.uniform(11,28)
                        poly(im,[(px,py),(px+dx*.45,py+dy*.38-3),(px+dx,py+dy),(px+dx*.36,py+dy*.45+2)],(83,105,66,234))
    save(im,'profile/bamboo')
    books=small_canvas()
    for j,(cover,pages,xo) in enumerate([((117,133,107,255),(226,215,187,255),0),((160,94,69,255),(230,219,188,255),9),((94,115,117,255),(223,209,181,255),-2)]):
        y=235-j*20
        poly(books,[(189+xo,y-24),(351+xo,y-52),(425+xo,y-17),(256+xo,y+16),(190+xo,y-8)],cover,INK,2)
        poly(books,[(257+xo,y+6),(420+xo,y-23),(419+xo,y-16),(257+xo,y+14)],pages)
        line(books,[(200+xo,y-23),(257+xo,y+4),(418+xo,y-26)],(213,209,167,255),2)
    save(books,'profile/books')
    arts={k:tools_plate(k) for k in ('ink','brush','paper','stone')}
    for k,img in arts.items():save(img,'skills/'+k)
    t=small_canvas();t.alpha_composite(arts['ink'].resize((410,238)),(28,72));t.alpha_composite(arts['brush'].resize((435,253)),(166,31))
    save(t,'profile/tools')
    for k,obj in [('meeting','ink'),('prototype','paper'),('build','brush')]:
        im=arts[obj].copy()
        if k=='meeting':
            im.alpha_composite(books.resize((432,251)),(169,72))
        if k=='prototype':
            im.alpha_composite(arts['brush'].resize((370,216)),(173,96))
        if k=='build': im.alpha_composite(arts['stone'].resize((315,182)),(88,125))
        save(im,'skills/'+k)
    for i in (1,2,3):
        im=small_canvas();d=ImageDraw.Draw(im)
        d.rounded_rectangle((280,155,336,206),radius=4,outline=(158,75,58,227),width=4)
        seq=[[(291,169),(293,195),(303,191),(304,166),(314,165),(315,193),(324,192),(324,165)],[(289,169),(324,168),(307,178),(324,183),(296,197),(296,178)],[(290,188),(304,172),(312,183),(323,166),(323,196),(290,195)]][i-1]
        line(im,seq,(161,72,57,242),4)
        save(im,'skills/mark-'+str(i))
        wave=small_canvas()
        for j in range(5):
            w=36+j*34+i*3;h=5+j*5.8
            for k in range(2):
                a=rng.uniform(-.3,.2)+pi*k;b=a+pi*rng.uniform(.72,.98)
                line(wave,[(310+cos(t)*w,185+sin(t)*h+sin(5*t)*1.6) for t in np.linspace(a,b,80)],(109,135,118,220-j*19),2 if j<3 else 1)
        save(wave,'process/ripple-'+str(i))
    branch=Image.open(ROOT/'home/branch.webp').convert('RGBA').crop((1140,0,1600,220))
    save(branch,'contact/twig',False);save(branch,'work/twig',False)
    for i,k in enumerate(('bud','half','open')):
        im=blank((120,120));line(im,[(49,84),(57,64),(63,57)],(85,77,61,245),3);flower(im,62,58,34,i);save(im,'work/'+k)
    for i in (1,2,3):
        im=blank((128,500));p=curve((58+6*i,-8),(28+i*2,155),(100-i*9,305),(52+i,510),62)
        stroke(im,p,(90,79,63,231),9-i*.5,.72,1)
        for j in (11,26,49):
            x,y=p[j];side=rng.choice([-1,1])
            stroke(im,curve((x,y),(x+side*12,y-6),(x+side*24,y-32),(x+side*31,y-48),22),(98,83,65,230),3)
        save(im,'work/trunk-'+str(i))
    for k in ('cluster','petals','moss','perch'):
        im=small_canvas()
        if k=='cluster':im.alpha_composite(branch.resize((459,214)),(68,57))
        if k=='petals':
            for _ in range(19):
                x=rng.uniform(75,550);y=rng.uniform(35,300)
                poly(im,[(x,y),(x+6,y-2),(x+9,y+1),(x+4,y+6),(x+1,y+6)],(194,121,108,213))
        if k=='moss':stone(im,311,220,.9);reeds(im,259,186,61,19)
        if k=='perch':stone(im,315,223,1.2)
        save(im,'work/'+k)
    save(crane_plate(),'contact/crane')
    for frame in ('open','closed'):
        img=Image.open(ROOT/f'home/character-{frame}.webp').convert('RGBA').crop((1173,519,1350,700))
        pre=small_canvas();pre.alpha_composite(img,(220,123));save(pre,'profile/character-'+frame,False)
    ph=vignette(plate.crop((500,0,1600,800)).resize((880,640)))
    ph.alpha_composite(Image.open(ROOT/'home/rock.webp').resize((1050,525)),(-130,115))
    ph.alpha_composite(Image.open(ROOT/'home/character-open.webp').resize((1050,525)),(-130,115))
    save(ph,'profile/hero',False)

def work_index(plate):
    # An eight-layer walking scene uses the same distant landscape and ink palette.
    back=plate.filter(ImageFilter.GaussianBlur(1)).convert('RGBA')
    save(back,'work-index/back',False)
    tree=blank();pine(tree,1457,720,3.6);save(tree,'work-index/tree')
    ground=blank();poly(ground,[(0,800),(0,779),(180,768),(390,760),(600,718),(790,720),(976,703),(1170,715),(1340,683),(1600,710),(1600,800)],(177,184,147,248));save(ground,'work-index/ground')
    meadow=blank()
    for i in range(168):
        x=rng.uniform(0,W);y=rng.uniform(735,818);s=rng.uniform(4,17)
        reeds(meadow,x,y,s,rng.randint(3,9),rng.choice([(101,125,87,190),(150,159,115,194),(119,137,91,201)]))
    save(meadow,'work-index/meadow')
    path=blank();p=curve((797,805),(883,755),(1233,756),(1133,710),65)
    stroke(path,p,(215,203,156,250),91,.10,2)
    for _ in range(160):
        j=rng.randrange(52);x,y=p[j];d=(1-j/65)*36
        x+=rng.uniform(-d,d);y+=rng.uniform(-d,d)*.16
        line(path,[(x,y),(x+rng.uniform(2,9),y-1)],(181,175,134,180))
    save(path,'work-index/path')
    walker=blank();x=1111;y=729
    ellipse(walker,x,y-65,7,9,(75,66,55,249))
    poly(walker,[(x-6,y-56),(x+6,y-57),(x+12,y-33),(x+7,y-27),(x-8,y-27),(x-11,y-36)],(153,79,57,255),INK)
    line(walker,[(x-5,y-29),(x-4,y-15),(x-13,y)],(66,73,62,255),5)
    line(walker,[(x+5,y-29),(x+8,y-17),(x+17,y-4)],(66,73,62,255),5)
    line(walker,[(x+2,y-51),(x+11,y-44),(x+21,y-46)],(119,84,60,255),4)
    save(walker,'work-index/figure')
    for k in ('grass','reeds'):
        im=blank()
        for x in (29,94,1480,1540,1591) if k=='reeds' else (135,370,709,1435):
            reeds(im,x,813,rng.uniform(80,155) if k=='reeds' else rng.uniform(28,56),32,(94,112,77,230))
        save(im,'work-index/'+k)

if __name__=='__main__':
    img=landscape();small_sets(img);work_index(img)
