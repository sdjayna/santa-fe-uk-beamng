"""Draw an original brochure-style illustration for the public conversion kit."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

def render():
    w,h=1440,810
    im=Image.new("RGB",(w,h));d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h;d.line((0,y,w,y),fill=(int(23+14*t),int(30+15*t),int(30+15*t)))
    def font(size,bold=False):
        for n in (("DejaVuSans-Bold.ttf","arialbd.ttf") if bold else ("DejaVuSans.ttf","arial.ttf")):
            try:return ImageFont.truetype(n,size)
            except OSError:pass
        return ImageFont.load_default(size=size)
    d.text((75,48),"Hyundai SANTA FE",font=font(85,True),fill="#f3eee4")
    d.text((81,155),"2025 UK Premium  ·  1.6T 253 PS Plug-in Hybrid 4WD  ·  7 seats",font=font(31),fill="#d1d7c8")
    for i in range(28):
        k=25+i;d.ellipse((182-i,540-i/3,1260+i,600+i/3),fill=(k,k+4,k+3))
    d.polygon([(145,445),(156,343),(195,310),(258,283),(738,278),(845,300),(980,373),(1180,385),(1269,413),(1297,475),(1285,539),(1255,552),(166,552),(135,522)],fill="#aa502f",outline="#e1a079",width=3)
    d.polygon([(172,398),(195,333),(265,302),(741,299),(836,316),(930,372),(927,389),(172,392)],fill="#182729")
    for pts in [[(185,376),(207,339),(270,312),(425,312),(422,373)],[(442,372),(445,312),(612,312),(609,372)],[(634,371),(636,312),(740,312),(824,328),(893,371)]]:
        d.polygon(pts,fill="#516465");d.line(pts[:2],fill="#a4b1a4",width=3)
    d.line([(189,399),(919,393),(975,381),(1180,392)],fill="#ed9770",width=4)
    d.line([(242,284),(275,272),(746,270),(793,279)],fill="#93a09b",width=5)
    for x in (431,622,909):d.line([(x,395),(x+5,454),(x+3,514)],fill="#81452e",width=3)
    for x in (451,643,861):d.rounded_rectangle((x,410,x+36,416),3,fill="#4d4038")
    d.polygon([(139,498),(228,493),(266,486),(1054,487),(1140,479),(1294,471),(1295,522),(1258,549),(165,549)],fill="#4a4741")
    d.rounded_rectangle((434,515,967,526),5,fill="#9a8b78")
    for cx in (325,1110):
        cy=523;d.ellipse((cx-87,cy-87,cx+87,cy+63),fill="#3a3531")
        d.ellipse((cx-73,cy-73,cx+73,cy+73),fill="#171c1b",outline="#555953",width=4)
        d.ellipse((cx-51,cy-51,cx+51,cy+51),fill="#717873",outline="#b3b8af",width=4)
        for k in range(10):
            a=k*math.pi/5;point=lambda r,ang:(cx+r*math.cos(ang),cy+r*math.sin(ang))
            d.polygon([point(15,a),point(49,a+.08),point(46,a+.43),point(20,a+.25)],fill="#343d3c")
        d.ellipse((cx-14,cy-14,cx+14,cy+14),fill="#aab1a7")
    d.rounded_rectangle((1211,414,1278,426),3,fill="#fcf1cf");d.rectangle((1218,409,1226,435),fill="#fff0d0");d.rectangle((1263,409,1271,434),fill="#fff0d0")
    d.rectangle((149,422,169,448),fill="#e16951")
    d.line((76,649,1364,649),fill="#637069",width=2)
    for x,big,small in [(80,"RHD","UK driving position"),(435,"13.8 kWh","Traction battery"),(829,"6-speed","Automatic"),(1100,"4WD","Drivetrain")]:
        d.text((x,676),big,font=font(37,True),fill="#f2eadb");d.text((x,730),small,font=font(23),fill="#bdc7bd")
    out=Path(__file__).parent/"previews"/"uk-premium.jpg"
    im.save(out,quality=93)
if __name__=="__main__":render()
