"""Due copertine originali, stese da quarta a prima. Le scritte usano i font di Windows."""

import os
import sys
import subprocess
from math import cos, sin, tau, pi
from pathlib import Path
from random import Random

import numpy as np


def generate(folder, name):
    # Pillow si trova nel Python di sistema usato per le stampe del ristoro.
    if "bpy" in sys.modules:
        from shutil import which
        python = which("python")
        if not python:
            raise RuntimeError("Per le copertine serve Python con Pillow e NumPy")
        subprocess.run([python, str(Path(__file__).resolve()), str(folder), name], check=True)
    else:
        global Image, ImageDraw, ImageFont
        from PIL import Image, ImageDraw, ImageFont
        print_run(Path(folder), name.removeprefix("SM_"))


# Tavola di lavoro in decimi di millimetro, ridotta in proporzione per ciascun piatto.
W, H = 1800, 2400
GOLD, CREAM, CLOTH = "#ecb969", "#fff1c8", "#0c393a"
NAVY, SEA, JADE, CORAL = "#102535", "#175461", "#43918b", "#d6422d"


def lettering(img, text, box, color, face="arialbd", track=0, angle=0):
    """Titoli da stampa. Il riquadro misura la parte inchiostrata, senza margini del font."""
    font = ImageFont.truetype(str(Path(os.environ["WINDIR"])/"Fonts"/(face+".ttf")), 230)
    widths = [font.getlength(c)+track for c in text]
    mask = Image.new("L", (int(sum(widths))+120, 420))
    d = ImageDraw.Draw(mask)
    x = 56
    for char, w in zip(text, widths):
        d.text((x,40), char, fill=255, font=font)
        x += w
    x,y,a,b = box
    mask = mask.crop(mask.getbbox())
    if angle:
        mask = mask.rotate(angle, expand=True)
    img.paste(color, (x,y,a,b), mask.resize((a-x,b-y), Image.Resampling.LANCZOS))


def disc(d, x, y, radius, fill=None, edge=None, weight=2):
    d.ellipse((x-radius,y-radius,x+radius,y+radius),fill,edge,weight)


def ornament(d,x,y,size,color=GOLD):
    d.polygon([(x,y-size),(x+size*.24,y-size*.22),(x+size*.76,y),
               (x+size*.24,y+size*.22),(x,y+size),(x-size*.24,y+size*.22),
               (x-size*.76,y),(x-size*.24,y-size*.22)],color)


def volume(front):
    img = Image.new("RGB",(W,H),CLOTH)
    d = ImageDraw.Draw(img)
    # Filetti interrotti a gradino, quattro ventagli negli angoli.
    for delta, size in ((80,8),(100,3),(126,5)):
        for y in (delta,H-delta):
            d.line((224,y,W-224,y),GOLD,size)
        for x in (delta,W-delta):
            d.line((x,224,x,H-224),GOLD,size)
    for sx in (-1,1):
        for sy in (-1,1):
            def pos(x,y):
                return (900+sx*(900-x),1200+sy*(1200-y))
            for i in range(10):
                a = pi*i/18
                d.line([pos(224-48*cos(a),224-48*sin(a)),pos(224-146*cos(a),224-146*sin(a))],GOLD,4)
            ornament(d,*pos(224,224),45)
            d.line([pos(126,224),pos(126,301),pos(166,301),pos(166,341)],GOLD,4)
            d.line([pos(224,126),pos(301,126),pos(301,166),pos(341,166)],GOLD,4)
    if not front:
        for i in range(10):
            disc(d,900,1060,445-i*15,None,GOLD,4)
        for i in range(-18,19):
            h = (1-abs(i/19))**.45*(40+206*cos(i*.85)**2)
            d.rounded_rectangle((891+17*i,1060-h,903+17*i,1060+h),5,GOLD)
        lettering(img,"DALLA CARTA ALLA VOCE",(440,1670,1360,1723),GOLD,"georgia",20)
        lettering(img,"QUADERNI DELLO STUDIO    /    I",(573,2104,1227,2138),GOLD,"arialbd",20)
        return img
    # Microfono a nastro su sospensione, raggi in lamina intorno alla griglia.
    lettering(img,"Q U A D E R N I    D I    D O P P I A G G I O",(417,214,1383,258),GOLD)
    x,y = 900,925
    for r,w in ((574,4),(556,10),(531,3),(363,5),(354,2)):
        disc(d,x,y,r,None,GOLD,w)
    for i in range(128):
        a = i*tau/128
        r = 522 if i%4==0 else (493 if i%2==0 else 449)
        d.line([(x+t*cos(a),y+t*sin(a)) for t in (374,r)], GOLD,7 if i%4==0 else 3)
    for j in (-1,1):
        for k in range(5):
            z = y+36*(k-2)
            d.line((x+j*580,z,x+j*(720-abs(k-2)*42),z),GOLD,7)
        ornament(d,x+j*690,550,48)
        ornament(d,x+j*690,1300,48)
    d.rounded_rectangle((758,648,1042,1061),132,GOLD)
    for k in range(10):
        spread = 117-6*max(0,abs(4.5-k)-2)**2
        for sign in (-1,1):
            a,b = sorted((900+sign*18,900+sign*spread))
            d.rounded_rectangle((a,707+k*31,b,722+k*31),7,CLOTH)
    d.arc((689,699,1111,1136),0,180,GOLD,27)
    for x in (703,1097):
        d.rounded_rectangle((x-14,829,x+14,920),8,GOLD)
        disc(d,x,880,35,GOLD)
        disc(d,x,880,13,CLOTH)
    d.rectangle((884,1120,916,1200),GOLD)
    d.rounded_rectangle((765,1188,1035,1215),10,GOLD)
    lettering(img,"VOX",(397,1578,1403,1935),GOLD,"timesbd",4)
    lettering(img,"L’arte della voce",(472,2013,1328,2114),CREAM,"georgiai")
    for x in (354,1446):
        ornament(d,x,2065,37)
    lettering(img,"E D I Z I O N I    V O X S H O W",(615,2191,1185,2223),GOLD)
    return img


def issue(front):
    img = Image.new("RGB",(W,H),NAVY)
    d = ImageDraw.Draw(img)
    if not front:
        for side in (-1,1):
            for i in range(23):
                x = 900+side*729
                d.rounded_rectangle((x-42,51+101*i,x+42,111+101*i),10,CREAM)
        for i in range(3):
            y = 438+763*i
            d.rectangle((273,y-366,1527,y+366),SEA)
            d.pieslice((582,y-318,1218,y+318),-90,25+79*i,JADE)
            d.line((900,y-366,900,y+366),CREAM,3)
            d.line((273,y,1527,y),CREAM,3)
            for r in (290,312):
                disc(d,900,y,r,None,CREAM,5)
            lettering(img,str(3-i),(802,y-150,998,y+150),CREAM,"impact")
        return img
    rng = Random(31)
    # Manifesto serigrafato a sei tinte, dal cielo al riflesso nel porto.
    d.rectangle((0,0,W,512),CREAM)
    lettering(img,"RULLO",(73,99,1727,439),NAVY,"impact",2)
    lettering(img,"CINEMA   /   VOCI   /   PERSONE",(78,35,801,69),NAVY,"arialbd",24)
    lettering(img,"N. 03     •     DICEMBRE",(1238,35,1722,69),CORAL,"arialbd",15)
    for y in range(486,1440):
        t = (y-486)/954
        d.line((0,y,W,y),(int(194+59*t),int(53+127*t),int(47+34*t)))
    disc(d,1143,1145,481,"#ffe5a0")
    for i in range(29):
        y = rng.randrange(725,1340)
        x = rng.choice((rng.randrange(-125,750),rng.randrange(1240,1850)))
        w = rng.randrange(38,476)
        d.rounded_rectangle((x,y,x+w,y+rng.randrange(2,15)),6,rng.choice((CORAL,"#ffb554")))
    d.polygon([(0,1100),(249,1069),(462,1122),(612,1196),(701,1202),(862,1270),
               (1256,1341),(1429,1238),(1563,1204),(1800,959),(1800,1550),(0,1550)],"#b34b3b")
    d.polygon([(0,1283),(386,1184),(795,1335),(1123,1399),(1386,1342),(1553,1210),
               (1800,1177),(1800,1599),(0,1570)],SEA)
    for i in range(32):
        x = rng.randrange(1360,1840)
        h = rng.randrange(102,184)
        y = 1437-(x-1360)*.33-rng.randrange(68)
        w = rng.randrange(30,74)
        d.rectangle((x,y,x+w,y+h),rng.choice((CREAM,"#cd7043","#e8aa73")))
        d.polygon([(x-4,y),(x+w/2,y-18),(x+w+4,y)],CORAL)
        for j in range(2):
            d.rectangle((x+8,y+14+31*j,x+18,y+28+31*j),NAVY)
    d.rectangle((0,1419,W,1917),JADE)
    for i in range(235):
        x,y = rng.randrange(-128,1880),rng.randrange(1425,1923)
        w = rng.randrange(20,225)
        glow = abs(x-1020)<rng.randrange(160,450)
        d.rounded_rectangle((x,y,x+w,y+rng.randrange(2,16)),4,
                            rng.choice((CREAM,"#ffbb57",CORAL) if glow else (NAVY,JADE,SEA)))
    # Faro bianco a fasce, lanterna, ringhiera e pennello di luce.
    d.polygon([(415,865),(475,833),(1339,562),(853,785)],"#ffd28b")
    for j in range(6):
        a,b = 332-9*j,476+9*j
        y = 944+91*j
        d.polygon([(a,y),(b,y),(b+9,y+92),(a-9,y+92)],CREAM if j%2==0 else CORAL)
        d.polygon([(a,y),(a+44,y),(a+39,y+92),(a-9,y+92)],SEA if j%2==0 else "#993937")
        if j%2==0:
            d.rounded_rectangle((402,y+28,422,y+69),8,NAVY)
    d.rectangle((278,909,530,946),NAVY)
    d.rectangle((343,824,465,914),NAVY)
    d.rectangle((367,842,451,889),CREAM)
    d.polygon([(307,825),(501,825),(404,758)],NAVY)
    d.line((404,698,404,787),NAVY,9)
    for x in range(289,528,26):
        d.line((x,878,x,918),NAVY,5)
    d.line((287,878,526,878),NAVY,6)
    d.polygon([(0,1325),(237,1359),(293,1436),(544,1437),(722,1511),(802,1605),
               (391,1590),(253,1645),(0,1688)],NAVY)
    for x,y,s in ((883,919,50),(1052,791,38),(1204,877,72),(772,834,25)):
        d.polygon([(x-s,y-14),(x-22,y-12),(x,y),(x+22,y-11),(x+s,y-14),(x,y+15)],NAVY)
    # Traghetto in avvicinamento. Prospettiva dei ponti e della scia.
    d.polygon([(488,1671),(1248,1633),(1608,1705),(1395,1741),(919,1719)],CREAM)
    d.polygon([(1055,1490),(1055,1327),(1120,1327),(1120,1490)],CORAL)
    d.rectangle((1055,1321,1120,1346),NAVY)
    d.line((1328,1195,1328,1546),NAVY,9)
    d.polygon([(1328,1205),(1252,1205),(1276,1223),(1252,1240),(1328,1240)],CORAL)
    for i in range(2):
        x,y = 1062-i*140,1364+86*i
        d.polygon([(x,y+30),(1416,y),(1477,y+14),(1477,y+121),(x,y+122)],CREAM)
        d.polygon([(x-19,y+26),(1416,y-6),(1496,y+11),(1496,y+22),(1416,y+13),(x-19,y+39)],NAVY)
        for j in range(8+i*3):
            a = 1377-j*43
            b = y+23+3*j
            d.rectangle((a,b,a+26,b+35),NAVY)
    d.polygon([(828,1571),(1582,1501),(1484,1673),(974,1663)],NAVY)
    d.polygon([(900,1614),(1541,1590),(1521,1625),(937,1632)],CORAL)
    for j in range(9):
        disc(d,1080+j*45,1571-j*4,7,CREAM)
    d.polygon([(0,1684),(274,1727),(599,1804),(932,1849),(1343,1827),(1800,1748),(1800,2400),(0,2400)],NAVY)
    lettering(img,"IL TRAGHETTO",(87,1929,1713,2163),CREAM,"impact",4)
    lettering(img,"Le voci dall’altra riva",(92,2223,960,2307),"#ffb859","georgiai")
    lettering(img,"EDIZIONE SPECIALE",(1241,2250,1705,2293),CREAM,"arialbd",18)
    return img

def print_run(folder, series):
    book = series == "Libro"
    draw = volume if book else issue
    spine = Image.new("RGB",(327,H),CLOTH if book else NAVY)
    d = ImageDraw.Draw(spine)
    for x in (29,298):
        d.line((x,0,x,H), GOLD if book else CREAM,6)
    for y in (392,2008):
        ornament(d,164,y,61)
    lettering(spine,"VOX    /    L’ARTE DELLA VOCE" if book else "RULLO      03     IL TRAGHETTO",
              (100,575,224,1825),GOLD if book else CREAM,"timesbd" if book else "arialbd",10,90)
    cover = Image.new("RGB",(4096,2048))
    for image,x,w in ((draw(False),0,1884),(spine,1884,328),(draw(True),2212,1884)):
        cover.paste(image.resize((w,2048),Image.Resampling.LANCZOS),(x,0))

    # Le tre mappe hanno lo stesso registro. La fibra si interrompe sotto la lamina.
    def save(kind,data):
        Image.fromarray(data).save(folder/f"T_{series}_{kind}.png", compress_level=2)
    rgb = np.array(cover)
    noise = np.random.default_rng(550+book)
    ink = (rgb[:,:,0] > 137).astype('f')
    foil = ink*(rgb[:,:,2]<160) if book else ink*0
    x = np.arange(4096, dtype='f')[None,:]
    y = np.arange(2048, dtype='f')[:,None]
    weave = np.cos(1.63*x)*np.cos(2.4*y)
    tooth = noise.standard_normal(ink.shape, dtype=np.float32)
    relief = (.18*weave+.061*tooth)*(1-.9*foil)-.69*foil if book else .038*tooth+.075*ink
    for channel in range(3):
        value = rgb[:,:,channel]*(1+(.05*weave if book else 0)+.035*tooth)
        rgb[:,:,channel] = np.clip(value,0,255)
    save("Tinta",rgb)
    slope_y,slope_x = np.gradient(relief)
    normal = np.stack((-slope_x,-slope_y,np.ones_like(relief)),axis=2)
    normal /= np.linalg.norm(normal,axis=2)[:,:,None]
    save("Rilievo",np.clip(128+127*normal,0,255).astype('u1'))
    masks = np.empty_like(rgb)
    masks[:,:,0] = np.clip((204-188*foil if book else 115-27*ink)+9*tooth,0,255)
    masks[:,:,1] = foil*204
    masks[:,:,2] = 0
    save("Ruvido",masks)


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True,parents=True)
    for model in sys.argv[2:]:
        generate(dest, model)
