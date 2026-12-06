"""Render 520 x 110 mm UK plates using the prescribed 79 mm alphabet."""
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen,Request
from PIL import Image,ImageFilter,ImageOps

CHART="https://www.legislation.gov.uk/uksi/2001/561/images/uksi_20010561_en_021"
DIGEST="bd0f4747acdc41d8304521be1e8bba8ed550550ff1c6a12623488bbe4e3fc64a"
SCALE=8

def runs(values):
    result=[];start=None
    for i,active in enumerate([*values,False]):
        if active and start is None:start=i
        elif not active and start is not None:
            if i-start>=6:result.append((start,i))
            start=None
    return result

def split_chart(chart):
    mask=ImageOps.invert(chart.convert("L")).filter(ImageFilter.MedianFilter(3)).point(lambda v:255 if v>110 else 0)
    rows=runs(mask.getprojection()[1])
    if len(rows)!=4:raise ValueError("Expected four rows in the prescribed character chart")
    glyphs={}
    for (a,b),letters in zip(rows,("123456789","ABCDEFGHJ","KLMNOPQRS","TUVYZWX")):
        strip=mask.crop((0,a,mask.width,b))
        cols=runs(strip.getprojection()[0])
        if len(cols)!=len(letters):raise ValueError("Unexpected glyph count in "+letters)
        for letter,(l,r) in zip(letters,cols):
            tile=strip.crop((l,0,r,b-a))
            glyphs[letter]=tile.crop(tile.getbbox())
    glyphs["0"]=glyphs["O"];glyphs["I"]=glyphs["1"]
    return glyphs

@lru_cache(maxsize=2)
def alphabet(local_chart=None):
    if local_chart:raw=Path(local_chart).read_bytes()
    else:
        with urlopen(Request(CHART,headers={"User-Agent":"Santa-Fe-UK-Plate-Builder/0.3"}),timeout=30) as response:
            raw=response.read(500_000)
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError("Unexpected Schedule 4 artwork. Supply the original chart with --glyph-chart.")
    with Image.open(BytesIO(raw)) as chart:return split_chart(chart)

def plate_texture(text,back,glyphs):
    bg=(245,194,25) if back else (244,245,241)
    image=Image.new("RGB",(520*SCALE,110*SCALE),bg)
    glyph_width=lambda ch:14 if ch in "1I" else 50
    groups=text.split()
    group_width=lambda group:sum(glyph_width(c) for c in group)+11*(len(group)-1)
    x=((520-sum(group_width(g) for g in groups)-33*(len(groups)-1))*SCALE)//2
    y=(110-79)*SCALE//2
    for group in groups:
        for i,char in enumerate(group):
            w=glyph_width(char)*SCALE
            # Smooth the printed chart's pixel stair-steps at the final texture scale.
            mask=glyphs[char].resize((w,79*SCALE),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1.25))
            mask=mask.point(lambda v:max(0,min(255,(v-64)*2)))
            image.paste((12,13,13),(x,y,x+w,y+79*SCALE),mask)
            x+=w+(11*SCALE if i<len(group)-1 else 0)
        x+=33*SCALE
    return image
