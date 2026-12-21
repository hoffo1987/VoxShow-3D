"""Sedici tagli di rovere. Coordinate in millimetri, origine del PNG in basso."""
from pathlib import Path
import sys
import numpy as np
from numpy import exp, sin, cos, pi, sqrt

base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base/'Personaggi')]
from superfici import field
from tessuto import png, srgb
from banco_ottico import metal

WIDTH, STEP = 4096,240


def oak(index):
    rng=np.random.default_rng(2160+index)
    x,y,n=field(WIDTH,STEP,31850+index)
    x*=3420
    y*=260
    # Le linee di fibra seguono una coordinata continua anche vicino alle deviazioni locali.
    t=y+rng.uniform(-.011,.011)*x+7*sin(x*.006+index)+3*n(7,3)+1.4*n(17,5)
    t+=.59*n(42,14)+.27*n(83,27)+.14*n(159,96)
    knots=np.zeros_like(t)
    resin=np.zeros_like(t)
    for k in range([2,0,3,1,1,3,2,0,2,1,3,1,1,2,0,1][index]):
        cx=480+1120*k+rng.uniform(-260,260)+300*(k==0)
        cy=rng.uniform(29,226)
        radius=rng.uniform(5,21)
        dx=x-cx
        dy=y-cy+.11*dx+.64*n(96,15)
        u=dx/(radius*rng.uniform(1.,1.75))
        v=dy/radius
        r=sqrt(u*u+v*v)+.067*n(101,14)+.025*n(612,66)
        divert=exp(-.027*u*u-.073*v*v)
        t-=radius*1.41*divert*np.tanh(v*1.45)
        knots+=(.17+.085*sin(17*r))*exp(-.44*r*r)+.27*exp(-.065*r*r)
        knots+=.29*exp(-((r-.92)/.128)**2)
        if (index+k)%3!=0:
            split=dy+.054*dx+1.23*sin(.16*dx)+.68*n(231,6)+.34*n(626,16)
            resin=np.maximum(resin,np.clip(6*(.61-r),0,1))
            resin=np.maximum(resin,np.clip((1.84-abs(split)-abs(dx)*.019)*1.6,0,1))
    # La sezione tangenziale del fusto forma le fiammature. Un taglio decentrato
    # mostra invece una vena diritta e i brevi specchi dei raggi midollari.
    centre=[84,-70,147,269,101,-128,150,86,301,61,154,222,-99,138,76,275][index]
    depth=109+index*3+.014*x+8.5*sin(.0038*x+index)+3.6*n(6,2)
    d=sqrt((t-centre)**2+depth**2)
    phase=d/rng.uniform(3.1,4.7)+.62*sin(d*.125+index)+.16*sin(d*.69)+.15*n(20,19)
    spring=exp(-(sin(pi*phase)/.46)**2)
    # Campi stirati con lettura bilineare lungo fibra. Scaglie e vasi non si
    # ripetono periodicamente da un anello all'altro.
    def fibre(cols,rows,track=t):
        a,b=x*(cols/3420),track*(rows/260)
        i,j=np.floor(a).astype('i'),np.floor(b).astype('i')
        a-=i
        b-=j
        z=rng.standard_normal((rows,cols+1),dtype=np.float32)
        j0,j1=j%rows,(j+1)%rows
        return (z[j0,i]*(1-a)+z[j0,i+1]*a)*(1-b)+(z[j1,i]*(1-a)+z[j1,i+1]*a)*b
    fine=n(WIDTH,STEP)
    ray=np.clip(fibre(345,117,t+.021*x)-1.21,0,1.3)*(1.-.72*exp(-((t-centre)/86)**2))
    vessel=np.clip(fibre(588,218)+.27*fine+.42*spring-1.08,0,1.53)
    striae=fibre(57,147)
    veil=fibre(17,34)
    warmth=.049*fibre(12,9)+rng.uniform(-.054,.054)
    shade=1.05+.096*veil+.073*striae+.067*n(8,4)+.037*fine+.043*sin(.38*d)
    shade+=.054*cos(d*.113+index)+.19*ray-.26*spring-.29*vessel-knots
    shade=np.clip(shade*rng.uniform(.82,1.18),.114,1.65)
    rgb=(.204*shade,.092*shade**1.14*(1+warmth),.043*shade**1.24*(1+1.5*warmth))
    fill=.016+.007*n(291,42)+.002*fine
    rgb=tuple(c*(1-resin)+fill*resin for c in rgb)
    height=(.034*striae+.024*veil-.076*spring-.21*vessel+.033*ray+.015*fine-.045*knots)
    height=height*(1-resin)-.21*resin
    rough=.49+.063*striae+.097*spring+.135*vessel-.097*ray+.041*fine+.05*veil-.188*resin
    return rgb,height,rough


def section():
    # Ultima striscia, testate di rovere e listelli trasversali in abete.
    x,y,n=field(WIDTH,256,468012)
    s=x*3420
    t=y*256
    saw=n(391,198)
    d=sqrt((s%285-149)**2+(t+41)**2)+1.7*n(51,7)+.41*n(182,29)
    dark=exp(-(sin(pi*(d*.253+.078*saw))/.51)**2)
    cross=.85-.31*dark+.08*saw+.056*n(180,18)
    bars=np.floor((s+6)/31)
    seams=(s+6)%31<.93
    scales=.93+.126*sin(bars*13.8)-.39*seams+.058*n(1875,6)
    scales+=.071*saw-.144*exp(-(sin(pi*(s*.24+.015*t+.13*n(425,8)))/.62)**2)
    rgb=tuple(np.where(t<136,oak*cross,fir*scales)
              for oak,fir in zip((.218,.086,.038),(.52,.301,.148)))
    return rgb,.064*saw-.142*seams,.62+.099*saw


def textures(folder):
    metal(folder)
    color,normal,rough=[np.empty((WIDTH,WIDTH,3),dtype='u1') for _ in range(3)]
    for i in range(17):
        rgb,h,r=oak(i) if i<16 else section()
        area=slice(STEP*i,STEP*i+h.shape[0])
        color[area]=srgb(np.stack(rgb,axis=-1))
        v,u=np.gradient(h)
        # Y inversa per la normale tangente DirectX.
        xyz=np.stack((-u,v,np.ones_like(u)),axis=-1)
        normal[area]=np.rint(127.5+127.5*xyz/sqrt(1+u*u+v*v)[:,:,None]).astype('u1')
        rough[area]=np.rint(255*np.clip(r,0,1)).astype('u1')[:,:,None]
    for suffix,pixels in (('Tinta',color),('Rilievo',normal),('Ruvido',rough)):
        png(folder/f'T_RovereStudio_{suffix}.png',pixels)


if __name__=='__main__':
    dest=base.parent/'Saved'/'068'/'Modello'
    dest.mkdir(parents=True,exist_ok=True)
    textures(dest)
