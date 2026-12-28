"""Original, deterministic 32-cat percussion sprites. Requires Pillow only.

paint_cat(index, left, right) returns a standalone 112 × 108 RGBA sprite.
Coordinates are viewer-facing. Down paws hit sprite pixel (38, 96) or (74, 96);
resting paws hover 11 px higher. No external images, fonts, or other assets.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = (112, 108)
PAW_TARGETS = ((38, 96), (74, 96))
INK = "#292e39"
# base, markings, cream/face patch, pad/nose (each row is an original coat)
COATS = [
    ("#f5a857","#bc5d35","#fff0d2","#c66f6b"), # ginger
    ("#9e7a5b","#554339","#fae3c6","#c48279"), # brown tabby
    ("#3c4252","#222733","#f8f1de","#b76d7c"), # tuxedo
    ("#fbf0d7","#c48665","#fff9e7","#cf8290"), # calico
    ("#adbed0","#687b96","#eef3ef","#c08195"), # blue mackerel
    ("#f5e6c9","#735857","#fff3d5","#c07a83"), # pointed
    ("#e2a180","#976860","#fae9dc","#c97f8a"), # tortie
    ("#f1ecdf","#c3b4ac","#fff9ed","#d0838c"), # ivory
]
ACCESSORIES = ("scarf", "bandanna", "bow", "pin")
ACCENT = ("#54bfb2","#f2ae56","#dd7c92","#93a7f2",
          "#7cd3ae","#f5c96a","#82c5df","#d3a9db")
COLOR_EYES = ("#234c48","#38486f","#52382f","#302e3b")


@lru_cache(maxsize=128)
def _sprite(index, left, right):
    s = 3
    w,h=SIZE
    out=Image.new('RGBA',(w*s,h*s)); d=ImageDraw.Draw(out)
    def box(b): return tuple(round(x*s) for x in b)
    def pts(p): return [(round(x*s),round(y*s)) for x,y in p]
    def ellipse(b, fill, outline=None, width=1):
        d.ellipse(box(b),fill,outline,width=max(1,round(width*s)))
    def poly(p, fill):
        d.polygon(pts(p),fill)
    def line(p, fill=INK, width=2):
        d.line(pts(p),fill,width=max(1,round(width*s)),joint='curve')
    def arc(b, a1,a2, fill=INK, width=2):
        d.arc(box(b),a1,a2,fill,width=max(1,round(width*s)))
    def oval_rectangle(b, radius, fill, outline=None, width=1):
        d.rounded_rectangle(box(b),round(radius*s),fill,outline,width=max(1,round(width*s)))
    variant,index8=divmod(index,8)
    base,mark,muzzle,rose=COATS[index8]
    acc=ACCENT[(index8+3*variant)%8]
    eyec=COLOR_EYES[(index8+variant)%4]
    # Compressed torso and looped tail read naturally in a near-overhead camera.
    if (index8+variant)%2:
        tail=[(80,70),(94,67),(103,55),(103,48),(97,43),(90,46)]
    else:
        tail=[(31,70),(17,66),(9,55),(10,46),(16,43),(22,47)]
    line(tail,INK,13); line(tail,base,9)
    a,b=tail[-1]; ellipse((a-5,b-5,a+5,b+5),INK)
    ellipse((a-3,b-3,a+3,b+3),mark)
    ellipse((23,49,89,94),base,INK,3)
    ellipse((38,62,74,90),muzzle)
    # Head and marking shapes, drawn against a tight head ellipse.
    head=(15,19,97,76)
    ear_l=[(23,38),(19,10),(22,6),(29,7),(47,25)]
    ear_r=[(65,25),(83,7),(90,6),(93,10),(89,38)]
    for p in (ear_l,ear_r):
        poly(p,INK)
    poly([(25,34),(22,12),(24,9),(29,10),(43,27)],base)
    poly([(69,27),(83,10),(88,9),(90,12),(87,34)],base)
    poly([(27,28),(25,14),(37,24)],rose); poly([(75,24),(87,14),(85,28)],rose)
    ellipse(head,base,INK,3)
    if index8 in (0,1,4):  # different stripe count and taper
        poly([(46,23),(50,22),(54,22),(53,38),(51,40)],mark)
        poly([(56,22),(61,23),(64,24),(59,36)],mark)
        if index8!=0:
            poly([(37,26),(43,24),(44,36),(42,37)],mark)
        for side in (0,1):
            mirror=lambda seq:[(112-x if side else x,y) for x,y in seq]
            poly(mirror([(20,42),(23,37),(35,43),(37,46)]),mark)
            poly(mirror([(19,49),(24,50),(33,56),(34,59),(21,55)]),mark)
    if index8==2:
        poly([(52,36),(60,35),(66,47),(77,50),(90,55),(85,64),
              (75,71),(61,73),(46,72),(31,67),(22,54),(32,51),(46,47)],muzzle)
    if index8==3:
        poly([(23,34),(32,28),(46,25),(51,32),(46,42),(41,46),
              (32,48),(22,44)],"#eea25f")
        poly([(65,22),(78,26),(86,31),(91,38),(92,44),(83,46),
              (71,42),(66,36)],"#554654")
        ellipse((32,53,43,59),"#d08966")
    if index8==5:
        ellipse((28,36,84,67),mark)
        ellipse((41,48,71,69),muzzle)
    if index8==6:
        poly([(26,33),(35,28),(42,25),(45,35),(40,42),(27,49),(20,48)],mark)
        poly([(56,24),(75,26),(87,35),(91,44),(85,47),(68,41),(64,35),(52,32)],"#684d59")
        poly([(39,51),(44,57),(44,66),(40,68),(29,65),(26,60)],"#f6cdab")
    if index8==7:
        ellipse((30,28,41,33),mark); ellipse((70,28,80,33),mark)
        ellipse((26,54,32,58),mark); ellipse((77,54,84,59),mark)
    # A light muzzle around the chin guards expression readability at 32 px.
    if index8 not in (2,5):
        ellipse((37,49,76,69),muzzle)
    for x in (38,74):
        if variant==1 and x==(38 if index8%2 else 74):  # characteristic wink
            arc((x-5,40,x+6,50),195,340,eyec,2.6)
        elif variant==2:
            ellipse((x-3.9,41,x+3.9,51),eyec)
            ellipse((x-2.6,42,x-0.1,45),"#fffdf2")
        elif variant==3 and index8%3==0:
            arc((x-5,40,x+6,50),190,345,eyec,2.7)
        else:
            ellipse((x-3.6,40.5,x+3.6,50.5),eyec)
            ellipse((x-2.3,41.8,x-0.1,44.6),"#fffdf2")
    ellipse((27,52,36,56),rose); ellipse((76,52,85,56),rose)
    poly([(50,54),(62,54),(56,59)],rose)
    arc((47,56,56,64),15,154,INK,1.5); arc((56,56,65,64),27,166,INK,1.5)
    # Original accessories are intentionally big enough for the distant ring.
    if variant == 0:
        oval_rectangle((42,69,70,77),4,acc,INK,1.6)
        poly([(59,75),(68,73),(74,82),(67,86)],acc)
    elif variant == 1:
        poly([(42,70),(70,70),(66,80),(56,84),(46,79)],INK)
        poly([(45,71),(67,71),(63,78),(56,81),(48,78)],acc)
        ellipse((53,74,57,78),"#fff4cc")
    elif variant == 2:
        poly([(42,69),(53,71),(56,74),(61,70),(70,69),(70,80),
              (61,79),(56,76),(52,79),(42,80)],INK)
        poly([(44,71),(54,74),(44,78)],acc); poly([(58,74),(68,71),(68,78)],acc)
        ellipse((53,71,59,77),acc,INK,1)
    else:
        # forehead star pin, off-centre so it doesn't cover the left/right eyes
        star=[(77,21),(80,25),(85,26),(82,30),(83,35),(78,33),
              (73,35),(74,30),(71,26),(75,25)]
        poly(star,INK); poly([(78,23),(80,27),(83,27),(80,30),(81,33),
                            (78,31),(75,33),(76,29),(73,27),(76,27)],acc)
    # Each leg is permanently socketed at the shoulder. A press extends the
    # same leg to a fixed station (left/right states are independent).
    for i,active in enumerate((left,right)):
        x=(38,74)[i]
        shoulder=(29,83)[i]
        y=93 if active else 82
        elbow=(x-4 if i==0 else x+4, (76+y)/2)
        stroke=[(shoulder,66),elbow,(x,y)]
        line(stroke,INK,15); line(stroke,base,10)
        ellipse((x-9,y-5,x+9,y+7),INK)
        ellipse((x-6.8,y-3.5,x+6.8,y+4.6),muzzle)
        for dx in (-3,1):
            line([(x+dx,y+1),(x+dx,y+3)],rose,1.2)
    return out.resize(SIZE,Image.Resampling.LANCZOS)


def paint_cat(index: int,left: bool,right: bool) -> Image.Image:
    """Generate an independently mutable sprite for 0 <= index < 32."""
    if not isinstance(index,int) or not 0<=index<32:
        raise ValueError("cat index must be 0–31")
    return _sprite(index,bool(left),bool(right)).copy()


def contact_sheet(output: Path) -> None:
    """Render a media-free verification sheet and assert 4 independent states."""
    sheet=Image.new("RGB",(1040,580),"#11252b"); g=ImageDraw.Draw(sheet)
    g.text((18,14),"32 ORIGINAL PERCUSSION CATS  /  SATIN INK & CREAM",fill="#fff4da",font_size=22)
    g.text((19,43),"Left ring: 32 cast members at stage size     Right: same cat / four independent paw states",fill="#a8d3cb",font_size=13)
    hashes=set()
    for j in range(32):
        poses=[paint_cat(j,*b) for b in [(0,0),(1,0),(0,1),(1,1)]]
        assert all(p.mode=="RGBA" and p.size==SIZE and p.getpixel((0,0))[3]==0 for p in poses)
        assert len({p.tobytes() for p in poses})==4
        for state,p in enumerate(poses):
            for paw,(x,y) in enumerate(PAW_TARGETS):
                expected=bool(state & (1<<paw))
                assert bool(p.getpixel((x,y))[3]>190)==expected
        hashes.add(poses[0].tobytes())
        p=poses[(j+j//8)%4].resize((57,55),Image.Resampling.LANCZOS)
        cx=18+(j%8)*67; cy=78+(j//8)*98
        g.rounded_rectangle((cx,cy,cx+62,cy+82),radius=8,fill="#1b3337")
        g.ellipse((cx+13,cy+48,cx+26,cy+55),fill="#37786f")
        g.ellipse((cx+33,cy+48,cx+46,cy+55),fill="#37786f")
        sheet.paste(p,(cx+2,cy+3),p);g.text((cx+24,cy+64),f"{j+1:02}",fill="#96c2b9")
    assert len(hashes)==32
    for k,(left,right) in enumerate(((0,0),(1,0),(0,1),(1,1))):
        cx=577+(k%2)*222;cy=70+(k//2)*229
        p=paint_cat(0,left,right).resize((170,164),Image.Resampling.LANCZOS)
        g.rounded_rectangle((cx,cy,cx+201,cy+216),radius=14,fill="#204044")
        g.rounded_rectangle((cx+52,cy+153,cx+88,cy+164),radius=5,fill="#f3ce71" if left else "#37786f")
        g.rounded_rectangle((cx+106,cy+153,cx+142,cy+164),radius=5,fill="#f3ce71" if right else "#37786f")
        sheet.paste(p,(cx+13,cy+6),p)
        g.text((cx+20,cy+182),f"LEFT {left}  /  RIGHT {right}",fill="#fff4da",font_size=15)
    g.text((19,540),"Training wheels off: no external sprite, no traced character, no runtime font needed for the cats.",
           fill="#a5c7bf",font_size=14)
    sheet.save(output)
    print(f"OK: 32 distinct cats × 4 transparent states; 64 paw hit positions verified. Sheet: {output}")


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("cats-contact-sheet.png"))
    contact_sheet(parser.parse_args().out)
