"""Raccordi, rivestimenti e giardino d'inverno dietro il divano, in centimetri."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Ali"))
from banco_ala import Joinery
from comune import export_static

W, O, B, K, S = 'MI_Noce','MI_Legno','MI_Ottone','MI_Metallo','MI_Alluminio'
T, L, C, R = 'MI_Petrolio','MI_Smalto','MI_Ceramica','MI_Argilla'
P, D, A, E = 'MI_Avorio','MI_Schermo','MI_Miele','MI_Opale'
F, H, J = 'MI_Parete','MI_Tela','MI_Risvolto'


def build(name):
    m = Joinery()
    # Montaggio delle quattro facce in senso orario. La profondità cresce verso la sala.
    def mount(x,y,a):
        for v in m.vertices[mount.start:]:
            v.x,v.y=x+v.x*cos(a)-v.y*sin(a),y+v.x*sin(a)+v.y*cos(a)
        mount.start=len(m.vertices)
    mount.start=0

    def lining(x,span,n):
        m.panel(K,x,1.15,159.96,span,2.1,318.78)
        for i in range(n):
            pos=x-span*.5+span*(i+.5)/n
            m.panel(F,pos,2.53,195.2,span/n-.31,2.36,220,.94,0)
            m.panel(W,pos,2.61,46.6,span/n-.21,2.52,76.4,.78,0)
            # Cornice incassata dei pannelli bassi. Mostrina disassata sul lato della battuta.
            m.rim(O,pos,3.84,46.6,span/n-8,60,6.42,1.35,.67,3)
            m.rim(B,pos,3.88,46.6,span/n-13,55,4,.34,.24,2)
            m.panel(K,pos+span/n*.5-.4,3.42,190,.6,1.06,204)
        m.panel(K,x,3.55,5.09,span,3.82,9.12,.54)
        m.panel(B,x,5.04,9.96,span,1.11,1.05,.34)
        m.panel(O,x,4.4,83.8,span,3.11,3.04,.81,.37)
        m.panel(B,x,5.14,86.2,span,1.39,.94,.25)
        m.panel(W,x,4.18,303.2,span,3.48,9,.89,.26)
        m.panel(B,x,5.94,300.63,span,.32,.94,.33)
        m.panel(K,x,4.76,295.46,span,1.23,3.61,.64)
        m.panel(E,x,5.23,297.98,span,1.24,1.38,.46)
        m.panel(T,x,3.06,313,span,2.25,12.67,.67)

    def lamp(x,z):
        m.panel(K,x,5.42,z,14.4,4.44,91,6.6,1.32,8)
        m.rim(B,x,7.39,z,13,89,6.23,.57,.53)
        for h in (z-34,z+34):
            m.rail(B,(x,7,h),(x,16,h),1.73,18)
            m.turn(B,x,16,[(h-2.51,4.03),(h-1.6,5.17),(h+1.6,5.17),(h+2.51,4.03)],32)
        m.turn(E,x,16,[(z-32,3.8),(z-31,4.44),(z+31,4.44),(z+32,3.8)],24)
        for h in (z-39,z+39):
            m.turn(K,x,16,[(h-2.56,2.4),(h-.77,3.73),(h+.77,3.73),(h+2.56,2.4)],16)
            m.turn(B,x,16,[(h-.85,4.1),(h+.85,4.1)],20)
        for s in (-1,1):
            m.rail(B,(x+s*3.71,18,z-32),(x+s*3.71,18,z+32),.36,10)

    lining(0,899.94,12)
    for x in (-393,400):
        lamp(x,183)
    mount(0,499.98,0)
    # Pannelli sul fondo. Il centro resta libero per il televisore e l'impianto stereo.
    lining(0,986,14)
    for s in (-1,1):
        for i in range(25):
            x=s*(232+i*7.9)
            h=101+167*(.5+.5*cos((i-6)*.195))
            m.panel((W,O,O)[i%3],x,6.51,155,6.8,5.8,h,3,.68,3)
            if i in (0,10,19):
                m.panel(B,x,9.33,155,2.91,1,h-8,1.31)
        lamp(s*454,177)
    mount(449.98,0,-pi/2)
    # Tre grandi campate a vetro rigato e battuta in ottone.
    lining(0,899.92,12)
    for i,x in enumerate((-220,-35,150)):
        height=(216,236,202)[i]
        z=62+height*.5
        m.panel(W,x,5.04,z,182,4.9,height+4,81,1.8,16)
        m.panel(K,x,7.04,z,175,3.77,height-2,80,1.1,16)
        m.rim(B,x,8.95,z,171,height-6,77,2.24,1.42,16)
        m.panel('MI_LED',x,9.13,z,165,1.17,height-12,74,.36,16)
        for j in range(-14,15):
            offset=5.52*j
            corner=max(abs(offset)-6,0)
            h=height-14-2*(74-(74**2-corner**2)**.5)
            m.panel((L,T,L)[(j+i)%3],x+offset,10.06,z,4.61,2.12,h,2.21,0,3)
        # Ventagli d'ottone e borchia di maiolica sulle campate.
        top=z+height*.5-83
        for j in range(1,12):
            a=pi*j/12
            m.rail(B,(x+16*cos(a),11.41,top+16*sin(a)),
                     (x+76*cos(a),11.41,top+76*sin(a)),.63,7)
        m.rail(B,(x-77,11.44,top),(x+77,11.44,top),.88,10)
        m.dial(W,x,11.02,top,16.3,1.32,32)
        m.dial(B,x,12.29,top,13.43,1.33,32)
        m.dial(C,x,13.49,top,11.31,1.18,32)
        for j in (-1,1):
            m.panel(B,x+j*46,11,z-30,1.32,2.91,height-105,.62,.22)
    for x in (-367,295,352):
        for i in range(6):
            m.panel(O,x+7.13*i,6.7,161,5.33,7.6,266-4*i,2.55,.91)
    for x in (-395,414):
        lamp(x,163)
    mount(0,-499.98,pi)
    # Il portale opposto alle vetrate misura 280 cm. Le spalle si fermano ai lati del foro.
    for s in (-1,1):
        lining(s*316.5,353,5)
        m.panel(O,s*148,5.81,133.7,15.77,7.88,266.04,.85,.39)
        m.panel(B,s*145,9.73,133.8,1.12,.73,264,.49)
        for i in range(22):
            p=(i/21)*pi
            h=53+129*sin(p)**2
            m.panel((O,W,L)[i%3],s*(217+i*10.4),6.31,173+32*cos(p),8.36,5.7,h,4.09,.92,3)
        lamp(s*184,162)
    # Orologio a muro sopra il calcio balilla. Quadrante in porcellana su tamburo di noce.
    x,z=-326,186
    m.dial(W,x,8.36,z,45.21,6,64)
    m.dial(K,x,14.18,z,43.13,3.11,64)
    m.collar(B,(x,-17.2,z),(0,1,0),42.89,40.5,2.15,64)
    m.dial(C,x,17,z,39.86,.68,64)
    m.collar(T,(x,-17.79,z),(0,1,0),37.42,37.01,.31,64)
    for k in range(60):
        a=tau*k/60
        major=k%5==0
        rr=32.55 if major else 34.67
        m.panel(W if major else K,x+rr*sin(a),17.86,z+rr*cos(a),
                2.67 if major else .63,.48,7.21 if major else 2.18,tilt=k*6)
    for a,h,w,d,mat in ((-53,21,3.1,18.66,K),(62,29,2.1,19.41,K),(187,32,.77,20.36,R)):
        m.panel(mat,x+.36*h*sin(a*pi/180),d,z+.36*h*cos(a*pi/180),w,.83,h*1.28,tilt=a)
    m.dial(B,x,18.5,z,3.45,3.01)
    m.dial(K,x,21.32,z,1.41,.84)
    m.panel(K,0,2.5,289.9,280,4.93,59.7)
    m.panel(O,0,5.57,265,312,8.19,9.88,1.02,.37)
    m.panel(T,0,5.61,284,308,3.18,27.83,6.93,.74)
    m.panel(E,0,7.4,264.5,203,5.41,1.77,.84,.41)
    m.rim(B,0,7.1,284,304,23.3,6,.76,.62)
    for sign in (-1,1):
        for j in range(3):
            m.panel(B,sign*(111+9*j),7.68,284,2.7,.74,15-3*j,1.1,0,3,-23*sign)
    mount(-449.98,0,pi/2)
    return m.finish(name,86000)


if __name__ == "__main__":
    export_static(__file__, build)
