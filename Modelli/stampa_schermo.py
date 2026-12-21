"""Fondo gommato, linguette, targhette e indicazioni sulle viti di carica."""

from math import pi
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw

from banco_ottico import field, metal, write
from serigrafia import typeface
from indici_telo import ATLAS, SIZE


def marks(folder):
    ink, ivory, warm, teal = '#182326','#fff1d2','#e1b06b','#104447'
    sheet = Image.new("RGB",SIZE,ink)
    d = ImageDraw.Draw(sheet)
    for key,(x,y,w,h) in ATLAS.items():
        def label(u,v,text,pt,color=ivory,font='arialbd'):
            d.text((x+u,y+v),text,fill=color,anchor="mm",font=typeface(font,pt))
        def box(a,b,c,e,color,r=0):
            d.rounded_rectangle((x+a,y+b,x+c,y+e),radius=r,fill=color)
        def mark(u,v,factor):
            for i,s in enumerate((.39,.711,1,.588,1.17,.816,.369)):
                t = u+factor*22*(i-3)
                box(t-6*factor,v-73*s*factor,t+6*factor,v+73*s*factor,warm,6*factor)
        if key=='logo':
            box(0,0,w,h,teal)
            mark(167,131,1.123)
            label(845,130,'V O X S H O W',152)
            box(1477,42,1482,222,warm)
            label(1742,129,'16 : 9',117,warm,'consolab')
        elif key=='type':
            label(296,111,'TELA   240',94,warm)
            box(612,42,616,183,warm)
            label(999,114,'PROIEZIONE',94)
        elif key=='arrow':
            label(298,76,'PRESA',83,ivory,'consolab')
            for i in (-1,0,1):
                u=298+i*118
                d.line([(x+u-44,y+136),(x+u,y+180),(x+u+44,y+136)],width=13,fill=warm)
        elif key=='service':
            box(0,0,w,h,ivory)
            box(0,0,w,123,teal)
            mark(100,62,.562)
            label(719,60,'V O X S H O W     /     PROIEZIONE',66)
            label(721,190,'SCHERMO MANUALE     •     240 × 135 cm',60,ink)
            label(723,276,'TELO BIANCO OPACO   /   FORMATO 16:9',55,ink,'consolab')
            box(47,320,w-47,325,ink)
            label(424,383,'MATRICOLA  VS–058–24',55,ink,'consolab')
            rng = np.random.default_rng(582)
            a=867
            while a<1370:
                width=int(rng.integers(2,11))
                box(a,348,a+width,421,ink)
                a+=width+int(rng.integers(3,10))
        else:
            box(0,0,w,h,teal)
            label(286,75,'TENSIONE',71)
            label(285,247,'−     +',145,warm)
            d.arc((x+170,y+143,x+402,y+375),204,336,fill=warm,width=13)
            d.polygon([(x+411,y+228),(x+359,y+209),(x+396,y+180)],fill=warm)
            label(286,377,'1 / 4   GIRO',51,ivory,'consolab')
    grain=np.random.default_rng(583).standard_normal((SIZE[1],SIZE[0]),dtype='f')
    rgb=np.array(sheet,dtype='f')[::-1]/255
    rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    t=rgb*(1+.029*grain[:,:,None])
    write(folder,'TargaTelo',tuple(t[:,:,i] for i in range(3)),
          rgb.mean(axis=2)*.154+.031*grain,.5+.026*grain,False)


def backing(folder):
    # Trama della tela oscurante, con costole orizzontali molto ravvicinate.
    x,y,f=field(1024,1024,581)
    u=103*x+.023*f(34,20)
    v=168*y+.018*f(12,65)
    fine=f(1024,1024)
    z=.161*np.cos(2*pi*v)+.052*np.cos(2*pi*u)+.094*np.cos(pi*2*v)*np.sin(pi*2*u)+.042*fine
    t=.895+.317*z+.031*f(29,31)
    write(folder,'TramaTelo',(t,t,t),z,.537+.036*fine-.26*z)


if __name__=='__main__':
    dest=Path(sys.argv[1])
    metal(dest)
    backing(dest)
    marks(dest)
