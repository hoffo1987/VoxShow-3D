"""Libreria per i copioni e i nastri dello studio. Quote dal pavimento in cm."""

from math import cos, sin, sqrt, tau
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from comune import export_model
from archivio import Archive, CORK, generate
from regia import AMBER, DARK, FRONT, GOLD, RUBBER, STEEL, TEAL
from volumi_archivio import scripts, sound, takes, originals

ROLLS=((25,2),(-39,3),(-20,4))


def screw(m,x,y,z,r,d=-1):
    m.tube(GOLD,[(x,y+d*b*r,z,r*a) for b,a in
                 ((-.254,.922),(.189,1),(.328,.907),(.399,.731))],16)
    m.rod(DARK,(x,y+.312*r*d,z),(x,y+.42*r*d,z),r*.443,6)


def plate(m,slot,x,y,z,w,h,d,r,roll=.03):
    m.box(slot,(x,y,z),(w,h,d),r,roll,6,FRONT)


def plinth(m):
    m.box(DARK,(0,.27,3.396),(135.713,35.81,2.284),2.1,.414,6)
    m.box(TEAL,(0,.27,4.248),(135.971,35.902,.574),2.114,.161,6)
    m.box(GOLD,(0,.27,4.49),(136.472,36.093,.204),2.133,.084,6)
    for x in (-62,62):
        for y in (-13.9,13.9):
            m.tube(RUBBER,[(x,y,z,r) for z,r in
                   ((0,2.283),(.068,2.461),(.589,2.461),(.633,2.373))],36)
            m.tube(GOLD,[(x,y,z,r) for z,r in
                   ((.593,2.256),(.664,2.42),(1.134,2.42),(1.235,2.271),(2.489,1.98))],36)
            m.collar(DARK,(x,y,1.786),(0,0,1),2.359,1.757,1.154,36)


def cabinet(m):
    # Le spalle e i montanti portano la venatura fino alla cornice superiore.
    for sign in (-1,1):
        x=sign*67
        m.panel((x,0,97.75),(4,37.816,180.564),.821,.519,'side',sign*11)
        m.box(DARK,(x,-18.445,97.75),(4.13,1.699,180.61),.821,.337,6)
        m.panel((x,-18.853,97.75),(3.497,1.519,180.424),.746,.327,'rail',sign*9)
        plate(m,TEAL,x,-19.57,97.75,1.057,175.931,.211,.49,.092)
        plate(m,GOLD,x,-19.683,97.75,.175,173.182,.103,.08,.037)
        for z in (9.874,185.577):
            screw(m,x,-19.621,z,.424)
        for j in range(1,5):
            z=7.5+37*j
            # Fori dei reggipiani e staffe alle estremità.
            for y in (-13.487,11.548):
                for h in (3.184,6.384,27.616,30.816):
                    m.rod(DARK,(65.121*sign,y,z+h),(64.974*sign,y,z+h),.238,14)
                    m.collar(GOLD,(64.984*sign,y,z+h),(1,0,0),.288,.199,.051,14)
                m.box(DARK,(64.732*sign,y,z+32.115),(.53,2.679,3.719),.254,.111,4)
                m.box(GOLD,(63.961*sign,y,z+33.702),(2.026,2.644,.588),.65,.093,4)
                m.rod(STEEL,(65.02*sign,y,z+31.474),(64.37*sign,y,z+31.474),.381,16)
        # Tre scanalature sul fianco visibile di profilo.
        for k in range(3):
            y=-15.845+k*.967
            m.box(TEAL,(69.002*sign,y,97.629),(.124,.658,175.993),.061,.026,4)
    m.panel((0,17.093,97.736),(130.18,2.052,180.624),.464,.207,'back')
    for j in range(-4,5):
        x=14.317*j
        plate(m,DARK,x,16.046,97.731,.138,180.496,.078,.061,.024)
        plate(m,DARK,x,18.127,97.731,.195,180.496,.122,.089,.036)
    for i in range(6):
        z=6+37*i
        w=138 if i in (0,5) else 130.114
        m.panel((0,0,z),(w,38,3),1.014,.377,'shelf',-15+i*5.87,8)
        m.box(DARK,(0,-18.828,z-.393),(w-.616,1.439,1.426),.467,.172,6)
        m.panel((0,-19.107,z+.331),(w-.392,1.017,1.916),.493,.19,'shelf',14-i*5.38)
        plate(m,GOLD,0,-19.61,z+.756,w-1.487,.133,.079,.062,.025)
        plate(m,TEAL,0,-19.549,z-.908,w-1.565,.236,.094,.108,.038)
        if i in (0,5):
            for x in (-66.997,66.997):
                screw(m,x,-19.622,z-.093,.42)
        if i not in (0,5):
            # Indice inciso a sinistra e viti sotto la traiettoria delle bobine.
            plate(m,GOLD,-55.76,-19.636,z,13.754,2.521,.39,.584,.138)
            plate(m,DARK,-55.76,-19.835,z,13.306,2.189,.109,.468,.043)
            m.label('index'+str(i-1),-55.76,-19.894,z,10.03,1.912)
            for x in (-61.572,-49.948):
                screw(m,x,-19.874,z,.233)
            for k in range(i):
                plate(m,GOLD,59.728+.728*(k-(i-1)/2),-19.632,z,.327,1.26,.152,.162,.061)
        if i>=2:
            # La gola maschera la sorgente a chi sta seduto di fronte alla regia.
            m.box(DARK,(0,-13.913,z-1.691),(126.893,1.931,.482),.673,.129,5)
            m.box(AMBER,(0,-13.913,z-1.947),(124.47,1.143,.191),.51,.074,5)
            m.box(GOLD,(0,-14.928,z-1.815),(126.418,.179,.623),.087,.053,4)
            for x in (-62.803,62.803):
                m.rod(STEEL,(x,-13.913,z-1.86),(x,-13.913,z-2.036),.315,18)
                m.rod(DARK,(x,-13.913,z-2),(x,-13.913,z-2.053),.146,6)
    plate(m,GOLD,0,-19.622,190.982,15.841,2.675,.294,.851,.101)
    plate(m,DARK,0,-19.797,190.982,15.477,2.356,.126,.698,.05)
    m.label('badge',0,-19.861,190.982,10.413,2.249)
    for x in (-6.35,6.35):
        screw(m,x,-19.849,190.982,.283)
    # Pannello d'ispezione sul retro e contrassegno dell'alimentazione.
    for z in (8.95,41.32,77.941,114.941,151.941,187.31):
        plate(m,DARK,0,18.193,z,129.697,1.058,.429,.484,.133)
        for x in (-61.862,-32,0,32,61.862):
            screw(m,x,18.412,z,.296,1)
    plate(m,DARK,-47.54,18.428,19.62,22.289,9.389,.787,.924,.236)
    m.label('service',-47.54,18.839,19.62,17.921,6.729,reverse=True)
    for x in (-57.694,-37.386):
        for z in (16.32,22.92):
            screw(m,x,18.816,z,.29,1)
    for j in range(-6,7):
        plate(m,DARK,2.073*j,18.13,21.47,.782,8.851,.107,.38,.047)


def doors(m):
    m.box(DARK,(0,-16.37,24.5),(129.937,1.114,33.997),.437,.143,5)
    for sign in (-1,1):
        x=32.501*sign
        m.panel((x,-17.855,24.5),(64.389,2.527,33.481),.633,.271,'door')
        # La cornice smaltata raccoglie trenta costole di noce.
        plate(m,DARK,x,-19.038,24.555,61.524,30.124,.427,1.953,.189)
        plate(m,GOLD,x,-19.258,24.555,61.054,29.638,.21,1.844,.087)
        plate(m,TEAL,x,-19.36,24.555,60.708,29.275,.174,1.681,.081)
        for k in range(30):
            a=x+(k-14.5)*1.954
            m.panel((a,-19.419,24.555),(1.776,1.414,27.383),.699,.272,'door',steps=4)
        # Portacartellino bordato e viti a esagono incassato.
        plate(m,GOLD,x,-20.127,26.61,18.756,6.614,.518,.946,.166)
        plate(m,DARK,x,-20.394,26.61,16.253,5.706,.183,.405,.071)
        m.label('door'+str((sign+1)//2),x,-20.49,26.61,15.75,5.291)
        for a in (x-8.667,x+8.667):
            screw(m,a,-20.382,26.61,.327)
        # Griglia con cornice autonoma, feritoie incassate e labbri sovrapposti.
        plate(m,GOLD,x,-20.105,16.386,30.934,4.876,.469,1.493,.146)
        plate(m,TEAL,x,-20.323,16.386,30.512,4.473,.278,1.322,.093)
        for z in (15.197,16.386,17.575):
            plate(m,DARK,x,-20.464,z,26.883,.826,.136,.408,.061)
            plate(m,GOLD,x,-20.524,z+.281,26.323,.157,.16,.076,.044)
        for a in (-14.238,14.238):
            screw(m,x+a,-20.463,16.386,.291)
        # Tirante verticale con rosette e boccole tornite.
        x=sign*8.755
        plate(m,GOLD,x,-20.054,26.1,4.21,21.874,.49,2.04,.186)
        plate(m,TEAL,x,-20.287,26.1,3.776,21.467,.281,1.839,.102)
        for z in (18.227,33.973):
            m.tube(GOLD,[(x,y,z,r) for y,r in
                   ((-20.325,1.389),(-20.62,1.389),(-20.858,1.194),
                    (-21.134,.808),(-22.627,.618),(-22.864,.612))],32)
            m.collar(DARK,(x,-20.985,z),(0,1,0),1.063,.719,.141,32)
        m.tube(GOLD,[(x,-22.703,z,r) for z,r in
               ((16.963,.636),(17.073,.769),(17.232,.814),
                (34.968,.814),(35.127,.769),(35.237,.636))],40)
        for i in range(32):
            a=i*tau/32
            u,v=x+.813*cos(a),-22.703+.813*sin(a)
            m.rod(GOLD,(u,v,20.075),(u,v,32.125),.042,7)
        for z in (19.722,19.975,32.225,32.478):
            m.collar(DARK,(x,-22.703,z),(0,0,1),.861,.76,.128,40)
        for z in (16.421,35.779):
            screw(m,x,-20.438,z,.274)
        for z in (13.515,35.623):
            u=sign*64.638
            plate(m,DARK,u,-19.171,z,1.969,5.213,.384,.413,.094)
            for j in range(3):
                h=z+1.489*(j-1)
                m.rod(GOLD if j!=1 else STEEL,(u,-19.576,h-.706),(u,-19.576,h+.706),.407,20)


def seats(m):
    # Le selle rimangono nel mobile anche quando il giocatore estrae un nastro.
    for i,(x,level) in enumerate(ROLLS):
        z=7.5+37*level
        m.box(DARK,(x,-13.326,z+.387),(21.377,1.65,.77),.782,.133,5)
        for s in (-1,1):
            u=x+s*7.57
            m.box(TEAL,(u,-8.713,z+.271),(4.318,10.943,.542),1.183,.178,6)
            # La superficie in sughero segue il diametro di 320 mm delle flange.
            profile=[(-1.833,.495),(1.833,.495)]
            for j in range(13):
                t=1.833-j*3.666/12
                profile.append((t,16.1-sqrt(16**2-(7.57+s*t)**2)-.009))
            m.loft(CORK,[[(u+t,y,z+h) for t,h in profile] for y in (-4.238,-12.969)],False)
            for y in (-3.832,-13.531):
                m.rod(GOLD,(u,y,z+.48),(u,y,z+.59),.28,20)
                m.rod(DARK,(u,y,z+.573),(u,y,z+.607),.135,6)
        plate(m,GOLD,x,-14.072,z+.971,11.422,1.936,.518,.567,.137)
        m.label('roll'+str(i),x,-14.342,z+.971,8.061,1.612)
        for a in (-4.875,4.875):
            screw(m,x+a,-14.321,z+.971,.204)


def build(name,fabric_folder=None,sections=None):
    if fabric_folder:
        generate(fabric_folder)
    m=Archive()
    for part in (cabinet,plinth,doors,seats,scripts,sound,takes,originals):
        start=len(m.vertices)
        part(m)
        if sections is not None:
            sections[part.__name__]=range(start,len(m.vertices))
    m.collision((0,0,22.25),(138,38,44.5))
    m.collision((0,17,118),(130,2,147))
    for side in (-1,1):
        m.collision((side*67,0,118),(4,38,147))
    for j in range(2,6):
        m.collision((0,0,6+37*j),(130,38,3))
    for j,left,right in ((1,-62,61),(2,-62,-6),(3,-15,56),(4,16,63)):
        m.collision(((left+right)/2,-3,21+37*j),(right-left,25,27))
    return m.complete(name)


if __name__=='__main__':
    export_model(__file__,build,with_textures=True)
