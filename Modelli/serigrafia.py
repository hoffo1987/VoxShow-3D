"""Serigrafie dei moduli, scale degli strumenti e targhetta di officina."""

import os
import sys
import subprocess
from pathlib import Path
from math import cos, sin, pi
from functools import lru_cache

# Stessa proiezione della faccia anteriore del rack. Quote in centimetri.
BANDS = ('31','45','63','90','125','180','250','355','500','710','1k',
         '1k4','2k','2k8','4k','5k6','8k','11k','13k','16k','20k')
DARK, TEAL, SILVER = '#242d35','#14565b','#b6b0a1'
INK, IVORY, GOLD, RED = '#191f24','#fff2d6','#eab970','#c63b24'


@lru_cache(maxsize=62)
def typeface(face, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(Path(os.environ["WINDIR"])/"Fonts"/(face+".ttf")), size)


class Plate:
    def __init__(self, size, background, origin, scale):
        from PIL import Image, ImageDraw
        self.sheet = Image.new("RGB",size,background)
        self.draw = ImageDraw.Draw(self.sheet)
        self.x, self.z = origin
        self.u, self.v = scale

    def xy(self,x,z):
        return round(self.x+x*self.u),round(self.z-z*self.v)

    def label(self,x,z,text,h,color=IVORY,face="arialbd",anchor="mm"):
        self.draw.text(self.xy(x,z),text,fill=color,anchor=anchor,font=typeface(face,round(h*self.v)))

    def box(self,x,z,w,h,color,r=0):
        self.draw.rounded_rectangle([self.xy(x-w*.5,z+h*.5),self.xy(x+w*.5,z-h*.5)],
                                    round(r*self.u),fill=color)

    def line(self,x,z,a,b,w=.045,color=IVORY):
        self.draw.line([self.xy(x,z),self.xy(a,b)],fill=color,width=max(1,round(w*self.u)))

    def mark(self,x,z,s=1,color=GOLD):
        for i,k in enumerate((.29,.63,1.01,.54,1.19,.74,.31)):
            self.box(x+s*(i-3)*.233,z,.127*s,k*s,color,.063*s)

    def scale(self,x,z,r,large):
        for i in range(-20,21,1 if large else 2):
            a = i*.11781
            major = not i%4
            c = GOLD if i >= 16 else IVORY
            end = r+(.312 if large else .184)*(1. if major else .4)
            self.line(x+r*sin(a),z+r*cos(a),x+end*sin(a),z+end*cos(a),
                      .061 if major else .033,c)
            if major and (large or i in (-20,0,20)):
                w = end+(.357 if large else .267)
                self.label(x+w*sin(a),z+w*cos(a),str(5+i//4 if large else 35+i*5//4),
                           .444 if large else .33,c,'consolab')


def panels():
    p = Plate((2048,4096),DARK,(1024,4096*117/108),(40,4096/108))
    # La vernice dei frontali prosegue sotto le rondelle.
    for z,h,c in ((92,12,TEAL),(80,12,DARK),(65,18,SILVER),(49,14,DARK),
                  (35,14,TEAL),(19,18,'#1c282b')):
        p.box(0,z,51,h,c)
    for z,h in ((108,16),(92,12),(80,12),(65,18),(49,14),(35,14),(19,18)):
        for sign in (-1,1):
            p.line(22.17*sign,z-h/2+.63,22.17*sign,z+h/2-.63,.046,INK if z==65 else '#a89979')
    # Matrice a tre file. Gruppi di quattro vie e identificazione del ritorno cuffie.
    for row in range(3):
        z=103+5*row
        for i in range(16):
            x=(i-7.5)*2.8
            col=('#eadaaf','#468b88','#f0dfc5','#d49850')[i//4]
            if i==12 and row==2:
                col='#ecb543'
            p.box(x,z+1.97,2.795,1.15,col)
            p.box(x-1.383,z+1.97,.057,.96,INK)
            p.label(x,z+1.947,"CBA"[row]+f"{i+1:02}",.655,IVORY if i//4==1 else INK,'consolab')
            p.box(x,z-.976,.69,.059,col)
    p.mark(0,100.63,.43)
    p.label(-19,100.63,'RACCORDERIA',.402)
    p.label(19,100.63,'48   •   TRS',.41,GOLD,'consolab')
    # Due file di preamplificatori. Gli ingressi mantengono lo stesso passo.
    for row,z in enumerate((92,80)):
        p.label(-20.91,z+4.878,'P'+str(1+row),.688,GOLD)
        p.label(19.81,z+4.878,'MIC  /  6',.49,GOLD)
        p.label(0,z+4.902,('PREAMPLIFICATORE    •    VOCE','PREAMPLIFICATORE    •    SALA')[row],.519)
        for side in (-1,1):
            p.line(6.51*side,z+4.907,17.4*side,z+4.907,.038,GOLD)
        for i in range(6):
            x=(i-2.5)*7.08
            if i:
                p.line(x-3.54,z-5.22,x-3.54,z+4.04,.034,'#93a69e')
            p.scale(x,z-2.23,1.712,False)
            p.label(x,z-4.93,'GUADAGNO   dB',.392)
            p.label(x-2.386,z+3.18,f"{i+1+row*6:02}",.702,GOLD,'consolab')
            p.label(x-2.386,z+.71,'PICCO',.328)
            p.label(x+2.406,z+2.11,'48 V',.358)
            p.label(x+2.406,z+.424,'−20',.366)
    # Scala di lettura bidirezionale e frequenze nominali.
    p.label(-20.82,72.945,'EQ 21',.603,INK)
    p.label(0,72.945,'EQUALIZZATORE   GRAFICO',.564,INK)
    p.label(20.72,72.945,'±12 dB',.538,INK)
    for side in (-1,1):
        p.line(6*side,72.94,18.48*side,72.94,.04,INK)
        for j in range(-4,5):
            p.label(side*21.49,65+j*1.35,('%+d'%(j*3)) if j else '0',.38,INK,'consolab')
    for i,f in enumerate(BANDS):
        x=(i-10)*2.
        p.label(x,71.555,f,.518,INK,'consolab')
        p.box(x,57.937,1.9,.806,('#30373d','#105858','#95492c')[i//7],.07)
        p.label(x,57.901,f,.478,IVORY,'consolab')
        if i:
            for j in range(-8,9):
                p.box(x-1,65+j*.675,1.18 if not j else (.71 if j%2==0 else .36),
                      .092 if not j else .045,INK if j else '#953f27')
    p.label(0,56.836,'FREQUENZA    /    Hz',.392,INK)
    for side,word in ((-1,'BASSI'),(1,'ALTI')):
        p.label(side*14,56.836,word,.392,INK)
    # Compressore e limitatore. Il perno della manopola coincide con il centro della scala.
    for z,caption,model in ((49,'COMPRESSORE   STEREO','CS 02'),(35,'LIMITATORE   OTTICO','LO 04')):
        p.label(0,z+5.987,caption,.53)
        p.label(-19.33,z+5.987,model,.52,GOLD,'consolab')
        p.label(18.64,z+5.987,'S E R I E    V',.4,GOLD)
        for side,word in ((-1,'INGRESSO'),(1,'USCITA')):
            x=side*16.98
            p.line(5.18*side,z+5.97,15.78*side,z+5.97,.039,GOLD)
            p.scale(x,z+.234,3.54,True)
            p.label(x,z-4.11,word,.542)
            p.label(x,z-5.23,'ATTENUAZIONE',.35,GOLD)
            p.label(side*6.034,z-3.85,'CANALE   '+('S' if side<0 else 'D'),.413)
            for i,level in enumerate(('−20','−12','−6','−3','0','+1','+2','+3')):
                p.label(side*6.034+(i-3.5)*1.084,z-5.99,level,.31)
        p.mark(0,z-4.959,.958)
    p.mark(0,25.89,1.127)
    p.label(0,24.443,'V O X S H O W',.563)
    p.label(0,16.932,'RETE',.469)
    p.label(0,13.775,'PROTEZIONE',.434)
    p.label(0,11.31,'ALIMENTAZIONE    •    AR 24',.604,GOLD)
    for side in (-1,1):
        p.line(side*6.32,11.31,side*21.31,11.31,.051,GOLD)
    return p.sheet


def instruments():
    p=Plate((1024,1024),'#f8e4ba',(512,333),(100,100))
    x0,z0=0,-2.36
    def point(a,r):
        return x0+r*sin(a),z0+r*cos(a)
    def arc(a,b,r,width,tint):
        coords=[p.xy(*point(a+(b-a)*i/144,r)) for i in range(145)]
        p.draw.line(coords,fill=tint,width=width,joint="curve")
    # Avanzamento dell'ago lineare in tensione, lettura superiore in dB.
    def angle(db):
        return -.913+1.826*10**((db-3)/20)
    arc(-.913,angle(0),4.284,5,INK)
    arc(angle(0),angle(3),4.284,27,RED)
    for i in (-20,-15,-10,-9,-8,-7,-6,-5,-4,-3,-2,-1,0,1,2,3):
        a=angle(i)
        tint=INK if i<0 else RED
        major=i<=-10 or i in (-7,-5,-3,-2,-1,0,1,2,3)
        p.line(*point(a,4.244),*point(a,4.594 if major else 4.438),.044 if major else .026,tint)
        if major:
            p.label(*point(a,4.914),str(i) if i<=0 else '+'+str(i),.367,tint,'arialbd')
    for i in range(11):
        a=-.913+1.826*i/14.125
        p.line(*point(a,4.144),*point(a,3.923 if i%2==0 else 4.018),.032,INK)
        if i%2==0:
            p.label(*point(a,3.682),str(i*10),.28,INK)
    p.label(0,.334,'VU',.798,INK,'arialbd')
    p.label(0,-.353,'0 VU  =  +4 dBu',.249,INK)
    p.label(-3.269,-1.881,'CL.  1,5',.249,INK,'consolab')
    p.label(3.233,-1.881,'V • 024',.253,INK,'consolab')
    for x in (-3.265,3.265):
        p.line(x-1,-1.589,x+1,-1.589,.026,INK)
    p.mark(0,-1.174,.788,RED)
    # Targhetta posteriore nella metà libera della stessa mappa.
    p.box(0,-4.943,10.38,2.97,'#deceb0')
    p.box(0,-4,9.52,.83,TEAL)
    p.mark(-4.174,-4,.56,IVORY)
    p.label(-3.417,-4,'VOXSHOW   /   REGIA',.433,IVORY,'arialbd','lm')
    p.label(4.393,-4,'SR  •  24',.394,IVORY,'consolab','rm')
    p.label(-4.542,-4.966,'MATRICOLA     VS–024–0050',.354,INK,'consolab','lm')
    p.label(-4.542,-5.641,'230 V ~   50 Hz    •    T 3,15 A',.289,INK,'consolab','lm')
    p.line(-4.542,-5.285,4.551,-5.285,.028,INK)
    p.label(4.443,-4.97,'REGIA  01',.3,INK,'consolab','rm')
    p.label(4.443,-5.67,'CONTROLLO AUDIO',.248,INK,'arialbd','rm')
    return p.sheet


def maps(folder,sheets=None):
    import numpy as np
    from PIL import Image, ImageFilter
    # Sviluppo della treccia in UV cilindriche, con un giro di guaina per modulo.
    sys.path.insert(0,str(Path(__file__).resolve().parent/"Personaggi"))
    from superfici import field,write
    u,v,noise=field(512,512,502)
    a,b=2*pi*18*(u+v),2*pi*18*(u-v)
    contact=np.sin(a)*np.sin(b)
    fine=noise(512,512)
    value=.91+.047*contact+.039*fine
    write(folder,"CalzaRack",(value,value,value),.164*contact+.022*fine,
          .5+.17*contact+.046*fine)
    del u,v,a,b,contact,fine,value
    for series,sheet in sheets or (('Serigrafia',panels()),('Quadrante',instruments())):
        w,h=sheet.size
        rng=np.random.default_rng(501)
        lum=np.array(sheet.convert('L'),dtype=np.float32)
        row=rng.normal(size=(h,1)).astype('f')
        grain=rng.normal(size=(h,w)).astype('f')
        profile=(grain*.67+row*.88) if series!='Quadrante' else grain*.65
        ink=lum>196
        # Lo smalto chiaro interrompe le righe della spazzolatura.
        tint=np.asarray(sheet,dtype=np.float32)
        tint*=1+(profile*.025)[:,:,None]
        Image.fromarray(np.clip(tint,0,255).astype('uint8')).save(folder/f"T_{series}_Tinta.png",compress_level=2)
        del tint
        Image.fromarray(np.clip(121+profile*9+ink*19,0,255).astype('uint8')).convert('RGB').save(folder/f"T_{series}_Ruvido.png",compress_level=2)
        high=np.array(sheet.convert('L').filter(ImageFilter.GaussianBlur(1)),dtype='f')
        dy,dx=np.gradient(high*.002+profile*.016)
        normal=np.stack([127.5-127*dx,127.5+127*dy,255-60*(dx*dx+dy*dy)],axis=2)
        Image.fromarray(np.clip(normal,0,255).astype('uint8')).save(folder/f"T_{series}_Rilievo.png",compress_level=2)
        del normal,lum,grain,profile,high,dx,dy


def generate(folder):
    if 'bpy' in sys.modules:
        from shutil import which
        python=which('python')
        if not python:
            raise RuntimeError("Per la serigrafia del rack occorrono Python, Pillow e NumPy")
        subprocess.run([python,str(Path(__file__).resolve()),str(folder)],check=True)
    else:
        maps(folder)


if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    maps(dest)
