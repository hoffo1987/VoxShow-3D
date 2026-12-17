"""Banco di mescita a penisola. Rivestimento curvo e poggiapiedi."""

from math import sin, cos, pi, degrees
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bar import (Bar, export_static, NUT, OAK, TEAL, DARK, BLACK, GOLD, IVORY, GLOW)


def path(inset):
    # Il raggio è continuo fra il naso della penisola e il ritorno a destra.
    points=[]
    for i in range(17):
        t=-pi/2+i*pi/32
        points.append((305+(43-inset)*cos(t),279+(43-inset)*sin(t)))
    points.extend([(348-inset,396),(274+inset,396)])
    for i in range(9):
        t=-pi*i/16
        points.append((264+(10+inset)*cos(t),320+(10+inset)*sin(t)))
    for i in range(25):
        t=pi/2+i*pi/24
        points.append((-10+(37-inset)*cos(t),273+(37-inset)*sin(t)))
    return points


def trim(m,slot,profile):
    m.loft(slot,[[(x,y,z) for x,y in path(inset)] for z,inset in profile])


def reeding(m):
    # Listelli scanalati posati sulla tangente di ciascuna curva.
    positions=[]
    for k in range(65):
        positions.append((-10+(k+.5)*315/65,243,0))
    for k in range(19):
        a=(k+.5)*pi/38
        positions.append((-10-30*sin(a),273-30*cos(a),-degrees(a)))
    for k in range(12):
        a=(k+.5)*pi/24
        positions.append((305+36*sin(a),279-36*cos(a),degrees(a)))
    for k in range(23):
        positions.append((341,281.5+k*4.92,90))
    for i,(x,y,a) in enumerate(positions):
        # Listelli in noce su fondo in smalto.
        m.box(OAK if i%7==1 else NUT,(x,y,54),(4.1,3.8,73.6),1.78,.41,3,(0,0,a))


def rail(m):
    # Poggiapiedi in tubo curvato su staffe di ottone.
    curve=[(x,229,22) for x in (-5,65,136,208,296)]
    for j in range(1,13):
        t=pi*j/24
        curve.append((296+55*sin(t),284-55*cos(t),22))
    curve.extend([(351,334,22),(351,389,22)])
    m.pipe(GOLD,2.14,curve,16)
    for x in (-5,65,136,208,296):
        m.wheel(DARK,x,246,22,4.52,5.87)
        m.wheel(GOLD,x,241,22,3.71,2.37)
        m.wheel(GOLD,x,239,22,1.56,10.43)
        m.rod(DARK,(x-1.11,229,22),(x+1.11,229,22),2.44,14)
    for y in (297,381):
        m.rod(GOLD,(340,y,22),(351,y,22),1.54)
        m.rod(DARK,(342,y,22),(344,y,22),3.41)


def build(name):
    m=Bar()
    trim(m,BLACK,[(0,13),(15,13)])
    trim(m,GOLD,[(11.81,10.41),(14.31,10.41)])
    trim(m,TEAL,[(14,9.81),(16,7.36),(95,7.36),(99,5.31)])
    reeding(m)
    trim(m,NUT,[(14,8),(15,4.6),(18,4.6),(19,5.21)])
    trim(m,NUT,[(89,5.26),(91,4.21),(96,4.21)])
    trim(m,GLOW,[(95.81,4.08),(97,4.08)])
    trim(m,DARK,[(96.87,4),(99.8,1.84)])
    trim(m,IVORY,[(99,1.34),(100,0),(104.71,0),(105.63,.37),(106,1.23)])
    trim(m,GOLD,[(100.21,-.19),(101.06,-.19)])
    rail(m)
    return m.finish(name,70000)


if __name__ == "__main__":
    export_static(__file__,build)
