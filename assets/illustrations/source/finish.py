"""Apply the original hand-painted figure and botanical plates to the scene."""
from scipy import ndimage
from scenery import *

def original(stem):
    path=SOURCE/(stem+'-source.webp')
    return Image.open(path).convert('RGBA')

def fit(image,size):
    return ImageOps.contain(image,size,method=Image.Resampling.LANCZOS)

def framed(image,bounds=(404,285),size=(620,360),offset=(0,0)):
    im=blank(size); art=fit(image,bounds)
    pos=tuple(round((s-a)/2+delta) for a,s,delta in zip(art.size,size,offset))
    im.alpha_composite(art,pos);return im

def cut_plate(atlas,col,row):
    w,h=atlas.size
    box=(round(col*w/3),round(row*h/3),round((col+1)*w/3),round((row+1)*h/3))
    raw=np.array(atlas.crop(box).convert('RGB'))
    weak=(raw.min(axis=2)>230)&(raw.max(axis=2).astype(float)-raw.min(axis=2)<14)
    labels,_=ndimage.label(weak)
    boundary=np.unique(np.concatenate((labels[0],labels[-1],labels[:,0],labels[:,-1])))
    outside=np.isin(labels,boundary[boundary>0])
    mask=np.where(outside,0,255).astype(np.uint8)
    # The tiny connected dark component left at a grid boundary belongs to the next specimen.
    components,n=ndimage.label(mask>0)
    areas=np.bincount(components.ravel());areas[0]=0
    largest=areas.argmax()
    if n>1:
        close=ndimage.binary_dilation(components==largest,iterations=11)
        keep=np.unique(components[close]);keep=keep[keep>0]
        mask=np.where(np.isin(components,keep),mask,0).astype(np.uint8)
    image=Image.fromarray(raw).convert('RGBA')
    image.putalpha(Image.fromarray(mask).filter(ImageFilter.GaussianBlur(.35)))
    bbox=image.getbbox()
    return image.crop(bbox) if bbox else image

def figure():
    original_art=original('figure')
    bounds=original_art.getbbox()
    seated=original_art.crop(bounds)
    states={}
    for state in ('open','closed'):
        art=seated.copy()
        if state=='closed':
            # Close the single visible eye. Preserve the surrounding engraved facial contour.
            x,y=541-bounds[0],183-bounds[1]
            sample=art.crop((x-3,y+4,x+8,y+10)).resize((13,8))
            art.paste(sample,(x-4,y-1))
            line(art,[(x-3,y+3),(x,y+6),(x+5,y+5)],(63,57,42,242),2)
        small=fit(art,(163,177))
        im=blank()
        im.alpha_composite(small,(1339-small.width,687-small.height))
        save(im,'home/character-'+state,False)
        states[state]=art
        save(framed(art,(232,259),offset=(26,5)),'profile/character-'+state,False)
    return states

def main():
    bank=original('bank')
    rock=blank()
    rock.alpha_composite(bank.resize((681,302),Image.Resampling.LANCZOS),(937,507))
    save(rock,'home/rock',False)
    bough=original('branch')
    branch=blank()
    branch.alpha_composite(bough.resize((485,202),Image.Resampling.LANCZOS),(1136,-8))
    save(branch,'home/branch',False)
    twig=fit(bough.crop(bough.getbbox()),(580,260))
    for place in ('contact/twig','work/twig','work/cluster'):
        save(twig,place,False)
    shelf=bank.crop((65,370,1510,809)).resize((620,188),Image.Resampling.LANCZOS)
    perch=blank((620,360));perch.alpha_composite(shelf,(0,90))
    save(perch,'work/perch',False)
    states=figure()
    atlas=original('botanical')
    names=['ink','brush','paper','stone','old','books','crane','bamboo','young']
    art={name:cut_plate(atlas,i%3,i//3) for i,name in enumerate(names)}
    for key in ('ink','brush','paper','stone'):
        save(framed(art[key]),'skills/'+key,False)
    for key,slug in [('books','books'),('bamboo','bamboo'),('young','bonsai-young'),('young','sapling'),('old','bonsai-old'),('old','tree')]:
        save(framed(art[key],(458,315) if key!='young' else (292,232),offset=(0,4 if key!='young' else 43)),'profile/'+slug,False)
    save(framed(art['crane'],(474,315)),'contact/crane',False)
    def objects(code,sets):
        im=blank((620,360))
        for key,box in sets:
            obj=fit(art[key],(box[2],box[3]))
            im.alpha_composite(obj,(box[0],box[1]))
        save(im,code,False)
    objects('profile/tools',[('ink',(151,120,128,159)),('brush',(289,36,205,214)),('paper',(228,179,197,129))])
    objects('skills/meeting',[('books',(112,102,239,184)),('ink',(357,100,111,153))])
    objects('skills/prototype',[('paper',(109,90,252,187)),('brush',(306,54,219,212))])
    objects('skills/build',[('stone',(105,159,194,114)),('brush',(249,50,228,225)),('ink',(375,159,90,116))])
    # Profile landscape uses the same student looking across the pond.
    plate=landscape()
    ph=plate.crop((500,0,1600,800)).resize((880,640)).convert('RGBA')
    ph.alpha_composite(Image.open(ROOT/'home/rock.webp').resize((1050,525)),(-130,115))
    ph.alpha_composite(Image.open(ROOT/'home/character-open.webp').resize((1050,525)),(-130,115))
    yy,xx=np.mgrid[:640,:880]
    fade=smooth(0,.12,xx/880)*smooth(0,.09,1-xx/880)*smooth(0,.09,yy/640)*smooth(0,.09,1-yy/640)
    ph.putalpha(Image.fromarray(np.uint8(fade*255)))
    save(ph,'profile/hero',False)

if __name__=='__main__':main()
