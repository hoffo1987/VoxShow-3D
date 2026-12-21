"""091 · Inventario e totali. Una voce per sessione, foto reali e brief prima di modellare.
Blender sempre tramite MCP, anche per le varianti e le verifiche. Dettagli da primo piano.
UE e gioco solo a foyer finito e a richiesta esplicita. Quote in cm, D = -Y verso la sala.
"""
from math import cos, sin, tau, pi, atan2
from pathlib import Path
import sys

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE))
from comune import Model, export_static
from SM_Accordo import (Relief, BRASS, INK, FELT, WALNUT, OAK, ENAMEL, circle, turn,
                        rounded, extrude, screw, area)

CLOTH=4.46
LINE=5.70
GILT=6.58


def loop(p):
    return zip(p,p[1:]+p[:1])


def bezier(path):
    out=[]
    p=path[0]
    for b,c,d,n in path[1:]:
        for i in range(n):
            t=i/n
            out.append(tuple((1-t)**3*u+3*t*(1-t)**2*v+3*t*t*(1-t)*w+t**3*q
                             for u,v,w,q in zip(p,b,c,d)))
        p=d
    return out+[p]


def nib(path):
    """Tratto di spessore variabile e terminali arrotondati."""
    samples=bezier(path)
    pts=[Vector(v[:2]) for v in samples]
    left,right=[],[]
    for i,(p,(_,_,r)) in enumerate(zip(pts,samples)):
        v=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        n=Vector((-v.y,v.x))
        left.append(tuple(p+r*n))
        right.append(tuple(p-r*n))
        if i in (0,len(pts)-1):
            t=atan2(n.y,n.x)+(pi if i==0 else 0)
            arc=[tuple(p+r*Vector((cos(t-k*pi/9),sin(t-k*pi/9)))) for k in range(1,9)]
            if i==0:
                start=arc
    return left+arc+right[::-1]+start


def winding(x,z,path):
    total=0
    for (u,y),(v,h) in loop(path):
        if (y>z)!=(h>z) and x<u+(v-u)*(z-y)/(h-y):
            total+=1 if h>y else -1
    return total


def silhouette(paths):
    """Unione piana. Il materiale è continuo anche agli incroci tra le volute."""
    edges=[]
    points=[]
    for path in paths:
        base=len(points)
        edges.extend((base+i,base+(i+1)%len(path)) for i in range(len(path)))
        points.extend(Vector(v) for v in path)
    verts,_,faces,*_=delaunay_2d_cdt(points,edges,[],0,.00002)
    boundary=set()
    for tri in faces:
        x,z=sum((verts[i] for i in tri),Vector((0,0)))/len(tri)
        if not any(winding(x,z,p) for p in paths):
            continue
        for i,j in loop(list(tri)):
            if (j,i) in boundary:
                boundary.remove((j,i))
            else:
                boundary.add((i,j))
    follow=dict(boundary)
    assert len(follow)==len(boundary)
    outlines=[]
    while follow:
        start=i=min(follow)
        ring=[]
        while True:
            ring.append(verts[i])
            i=follow.pop(i)
            if i==start:
                break
        # Eliminare frazioni di bordo dovute al taglio di due archi quasi tangenti.
        changed=True
        while changed:
            changed=False
            for i,v in enumerate(ring):
                a=v-ring[i-1]
                b=ring[(i+1)%len(ring)]-v
                if a.length<.029 or abs(a.cross(b))<.000005:
                    ring.pop(i)
                    changed=True
                    break
        outlines.append([tuple(v) for v in ring])
    outlines.sort(key=area,reverse=True)
    assert area(outlines[0])>0 and all(area(p)<0 for p in outlines[1:])
    return outlines


def bevel(contours,b):
    rings=[]
    for path in contours:
        p=[Vector(q) for q in path]
        offsets=[]
        for i,v in enumerate(p):
            u,w=v-p[i-1],p[(i+1)%len(p)]-v
            limit=.39*min(u.length,w.length)
            u.normalize()
            w.normalize()
            n=Vector((-u.y-w.y,u.x+w.x))
            offsets.append(n.normalized()*min(2*b/max(n.length,.01),2.3*b,limit))
        rings.append((p,offsets))
    return lambda t:[[tuple(q+t*v) for q,v in zip(p,d)] for p,d in rings]


def support(a,key,contours,low=LINE,high=GILT):
    # Scegliere i perni sul tratto pieno, mai dentro il foro di una minima.
    count=0
    for k in range(-2,3):
        z=7*k
        hits=sorted(u+(v-u)*(z-y)/(h-y) for path in contours for (u,y),(v,h) in loop(path)
                    if (y>z)!=(h>z))
        for l,r in zip(hits[::2],hits[1::2]):
            if r-l<.79:
                continue
            x=(l+r)/2
            if not all(sum(winding(u,v,p) for p in contours)
                       for u,v in circle(x,z,.29,12)):
                continue
            a.lathe(INK,x,z,[(low,.242),(low+.09,.246),(low+.16,.174),
                            (high-.11,.174),(high-.05,.24),(high,.24)],16)
            a.mark(f'{key}.pin.{count}','line.'+str(k))
            count+=1
    assert count>0,key
    links=[f'{key}.pin.{i}' for i in range(count)]
    if key=='three':
        a.lathe(INK,-32.57,10.08,[(CLOTH,.46),(CLOTH+.12,.46),
                (CLOTH+.28,.29),(GILT-.19,.29),(GILT,.36)],24)
        links.append(a.mark('three.anchor','cloth'))
    return links


def symbol(a,key,paths,holes=(),height=8.61,b=.128):
    outlines=silhouette(paths)+list(holes)
    supports=support(a,key,outlines)
    section=bevel(outlines,b)
    # Sottile controforma brunita fra i piedini e il corpo d'ottone.
    shadow=section(.81)
    a.pierced(INK,[(GILT,shadow),(GILT+.26,shadow)])
    bed=a.mark(key+'.shoe',*supports)
    a.pierced(BRASS,[(d,section(f)) for d,f in
              ((GILT+.26,.72),(GILT+.36,.17),(GILT+.49,0),(height-.18,0),
               (height-.067,.18),(height-.018,.54),(height,1))])
    return a.mark(key,bed)


def clef(a):
    path=[(-51,-21,1.15),
          ((-53,-26.4,.93),(-41,-29.4,.59),(-43,-18,.68),22),
          ((-46,-5,.74),(-54,18,.62),(-46,25,1.06),43),
          ((-43,27.56,1.29),(-40.54,21,1.59),(-43,16,1.74),23),
          ((-46.89,8,2.04),(-57,4,2.08),(-57,-4,1.73),34),
          ((-57,-19,.72),(-38,-18,.96),(-38,-7,1.44),39),
          ((-38,3,2.02),(-52,2,2.27),(-51,-6,1.52),35),
          ((-51,-8,.98),(-49,-9,.73),(-48,-9,.43),13)]
    key=symbol(a,'clef',[nib(path),circle(-51,-21,2.76,56)],height=8.88,b=.169)
    a.lathe(BRASS,-51,-21,[(8.88,2.28),(9,2.32),(9.28,2.28),(9.39,2.09),
            (9.41,1.86),(9.35,1.74),(8.88,1.74)],64,True)
    a.mark('clef.setting',key)
    a.lathe(ENAMEL,-51,-21,[(8.88,1.62),(9.39,1.62),(9.66,1.41),(9.82,1.07),
            (9.89,.63),(9.92,.17)],64)
    a.mark('clef.jewel',key)
    # Numeri incisi a mano, due tratti pieni in corrispondenza delle righe di appoggio.
    three=[(-32.71,10.22,.96),((-31.55,13.4,.73),(-25.22,12.55,1.22),(-26.47,9.57,1.09),18),
           ((-26.85,8.52,.98),(-28.13,7.66,.86),(-30.26,7.51,.67),10)]
    tail=[(-30.26,7.51,.67),((-28.54,7.5,.83),(-25.86,7.12,1.46),(-26.02,4.76,1.31),12),
          ((-26.24,1.75,1.06),(-31.71,.89,.73),(-32.82,3.98,.96),19)]
    symbol(a,'three',[nib(three),nib(tail),circle(-32.57,10.08,1.24,24),
           circle(-32.59,4.04,1.31,24)])
    four=[(-28.92,-1.23),(-26.37,-1.23),(-26.37,-8.32),(-24.77,-8.32),(-24.77,-9.62),
          (-26.37,-9.73),(-26.37,-11.63),(-25.24,-11.63),(-25.24,-12.86),
          (-30.39,-12.86),(-30.39,-11.63),(-29.02,-11.63),(-29.02,-9.76),
          (-34.33,-9.88),(-34.33,-8.37)]
    hole=[(-32.42,-8.32),(-29.02,-3.65),(-29.02,-8.32)]
    symbol(a,'four',[four],[hole])


def oval(x,z,w,h,n=56):
    return turn([(w*cos(i*tau/n),h*sin(i*tau/n)) for i in range(n)],x,z,.342)


def notes(a,idx,group):
    key=f'phrase.{idx}'
    paths=[]
    holes=[]
    ends=[]
    for x,z,h in group:
        paths.append(oval(x,z,4.64,3.27))
        sign=1 if h>z else -1
        stem=x+3.89*sign
        paths.append(turn(rounded(1.16,abs(h-z)+.78,.31,5),stem,(z+h)/2,0))
        ends.append((stem,h))
        if len(group)==1:
            holes.append(oval(x,z,2.94,1.39)[::-1])
    if len(ends)==2:
        (x,h),(y,k)=ends
        paths.append(turn(rounded(((x-y)**2+(h-k)**2)**.5+1.12,2.76,.41,6),
                          (x+y)/2,(h+k)/2,atan2(k-h,y-x)))
    parent=symbol(a,key,paths,holes,height=8.93)
    for i,(x,z,h) in enumerate(group):
        if holes:
            # Filo superiore con luce interna aperta per tutta la profondità.
            profile=[(8.93,4.16,2.83),(9.15,4.09,2.76),(9.32,3.86,2.53),
                     (9.32,3.59,2.29),(9.18,3.44,2.05),(8.93,3.44,2.05)]
            a.m.loft(BRASS,[[(u,-d,v) for u,v in oval(x,z,w,r)] for d,w,r in profile],closed=True)
        else:
            profile=[(8.93,3.94,2.65),(9.12,3.84,2.58),(9.28,3.35,2.29),
                     (9.39,2.46,1.65),(9.45,1.11,.76),(9.46,.31,.23)]
            a.m.loft(BRASS,[[(u,-d,v) for u,v in oval(x,z,w,r)] for d,w,r in profile])
        a.mark(key+'.crown.'+str(i),parent)


def cabinet(a):
    for mat,name,parent,d0,d1,r in (
        (WALNUT,'back',None,0,1.94,.39),
        (BRASS,'edging','back',1.94,2.13,.061),
        (WALNUT,'case','edging',2.13,3.54,.34)):
        a.block(mat,0,0,d0,d1,144,96,11.6,r,15)
        a.mark(name,*([parent] if parent else []))
    a.band(WALNUT,143,95,11.1,[(3.54,.12),(3.68,0),(4.34,0),(4.72,.08),(4.95,.28),
                               (5.06,.53),(5.06,.73),(4.99,.92),(4.74,1.13),(3.54,1.13)])
    a.mark('rim','case')
    a.block(INK,0,0,3.54,4.14,140.46,92.46,9.83,.14,14)
    a.mark('tray','case')
    a.band(BRASS,140,92,9.6,[(4.14,.06),(4.21,0),(4.56,0),(4.68,.09),(4.72,.21),
                            (4.72,.38),(4.67,.51),(4.56,.57),(4.14,.57)])
    a.mark('fillet','tray')
    a.block(FELT,0,0,4.14,CLOTH,138.6,90.6,8.9,.127,15)
    a.mark('cloth','tray')
    path=list(rounded(136.86,88.86,8.03,9))
    k=0
    for p,q in loop(path):
        step=Vector(q)-Vector(p)
        n=max(1,round(step.length/1.49))
        for i in range(n):
            x,z=Vector(p)+step*((i+.5)/n)
            u,v=step.normalized()
            arc=[(-.429,-.043,.044),(-.39,.018,.048),(-.3,.044,.05),
                 (.3,.044,.05),(.39,.018,.048),(.429,-.043,.044)]
            a.m.tube('MI_Tela',[(x+u*t,-CLOTH-d,z+v*t,r) for t,d,r in arc],6)
            a.mark('thread.'+str(k),'cloth')
            k+=1
    a.band(BRASS,137,89,8.1,[(-.14,.03),(-.11,0),(0,0),(0,.22),
                              (-.12,.22),(-.14,.18)])
    a.mark('verso','back')
    for s in (-1,1):
        x=s*37.5
        extrude(a,INK,x,24,[(0,30.72),(1.2,30.72),(1.2,29),(1.5,29),
          (1.5,30.98),(1.41,31.08),(.32,31.08),(.32,34.49),(.24,34.57),(0,34.57)])
        clip=a.mark('clip.'+str(s),'back')
        extrude(a,BRASS,x,24,[(2,25.4),(2,29.03),(1.69,29.03),(1.69,29),
          (1.09,29),(1.09,30.72),(.79,30.72),(.79,28.77),(.89,28.67),
          (1.69,28.67),(1.69,25.49),(1.78,25.4)])
        rail=a.mark('rail.'+str(s),clip)
        for i in range(3):
            u=x+(i-1)*9.14
            screw(a,clip+'.screw.'+str(i),u,32.78,-.32,i*1.41+s,clip,-1,.49)
            screw(a,rail+'.screw.'+str(i),u,27.05,-1.69,i*2.35-s,rail,1,.49)
        px=50*s
        a.lathe(BRASS,px,-36,[(-1.54,1.76),(-1.47,1.92),(-1.36,1.98),(-1.27,1.94),
               (-1.12,1.65),(-.47,1.65),(-.36,1.81),(-.29,2.07),(-.13,2.17),(0,2.17)])
        ring=a.mark('foot.'+str(s),'back')
        a.lathe('MI_Tela',px,-36,[(-2,1.59),(-1.94,1.68),(-1.61,1.68),(-1.54,1.62)])
        a.mark('pad.'+str(s),ring)


def pipes(a,s):
    z=s*34
    for i in range(13):
        x=(i-6)*8.6
        key=f'pipe.{s}.{i}'
        d=6.24+.81*(1+cos(.48*i-.7*s))
        sections=[]
        for depth,shrink in ((CLOTH,.105),(CLOTH+.12,0),(d-.19,0),
                             (d-.071,.036),(d-.015,.102),(d,.185)):
            contour=turn(rounded(8.23-2*shrink,6.34-2*shrink,.81-shrink,7),x,z,0)
            sections.append((depth,[contour,circle(x,z,1.74+shrink*.29,40)[::-1]]))
        a.pierced(OAK,sections)
        a.mark(key,'cloth')
        # La boccola entra nella canna con gioco. Solo la spalla piana
        # fra 1,84 e 2,22 cm preme contro il legno.
        a.lathe(BRASS,x,z,[(d-1.11,1.65),(d-.05,1.65),(d,1.67),(d,2.19),
                (d+.071,2.27),(d+.167,2.29),(d+.28,2.21),(d+.334,2.04),
                (d+.319,1.83),(d+.237,1.63),(d+.093,1.49),(d-.07,1.44),
                (d-.94,1.44),(d-1.11,1.49)],48,True)
        a.mark(key+'.lip',key)
        a.lathe(INK,x,z,[(CLOTH,1.54),(CLOTH+.096,1.54),(CLOTH+.16,1.48),
                (CLOTH+.16,1.09),(CLOTH+.089,1.03),(CLOTH,1.03)],32,True)
        a.mark(key+'.liner','cloth')
    y=s*40.48
    a.block(OAK,0,y,CLOTH,6.34,111.6,2.75,1.32,.42,9)
    rail=a.mark('header.'+str(s),'cloth')
    a.block(BRASS,0,y,6.34,6.76,106.24,.78,.38,.157)
    a.mark(rail+'.trim',rail)
    for k in (-1,1):
        screw(a,rail+'.screw.'+str(k),54.15*k,y,6.34,.86*s*k,rail,1,.48)
        x=k*62
        key=f'fastener.{s}.{k}'
        a.lathe(BRASS,x,z,[(CLOTH,3.09),(4.57,3.37),(4.96,3.42),(5.19,3.28),
                (5.32,3.04),(5.4,2.84),(5.4,2.6),(5.26,2.39),(CLOTH,2.39)],56,True)
        a.mark(key,'cloth')
        a.lathe(INK,x,z,[(CLOTH,2.25),(5.21,2.25),(5.38,2.13),(5.45,1.95)])
        core=a.mark(key+'.core','cloth')
        screw(a,key+'.bolt',x,z,5.45,s*.49+k*.23,core,1,1.72)


def staff(a):
    for k in range(-2,3):
        z=7*k
        name='line.'+str(k)
        pins=[]
        for x in (-61,-12,37,61):
            a.lathe(INK,x,z,[(CLOTH,.91),(4.57,.96),(4.69,.92),(4.83,.65),
                    (4.99,.61),(5.15,.42),(5.24,.34)],24)
            pins.append(a.mark(name+'.stud.'+str(x),'cloth'))
        a.block(BRASS,0,z,5.24,LINE,123.51,.817,.379,.114)
        a.mark(name,*pins)
    for i,(x,w) in enumerate(((-61,.84),(14,.93),(56,.79),(60,2.28))):
        name='barline.'+str(i)
        pins=[]
        for k in range(-2,3):
            a.lathe(INK,x,k*7,[(LINE,.21),(6.09,.21)],16)
            pins.append(a.mark(name+'.stud.'+str(k),'line.'+str(k)))
        a.block(BRASS,x,0,6.09,7.27,w,29.49,.34,.134)
        a.mark(name,*pins)
    clef(a)
    notes(a,0,[(-19,-7,13.5),(-8,-3.5,17)])
    notes(a,1,[(4,3.5,-18)])
    notes(a,2,[(24,0,-20),(35,7,-14.5)])
    notes(a,3,[(46,-7,16)])


def build(name,record=None):
    parts=record if record is not None else []
    a=Relief(parts)
    a.m=Model()
    cabinet(a)
    for s in (-1,1):
        pipes(a,s)
    staff(a)
    obj=a.finish(name)
    # La fibra corre lungo le due traverse e cambia vena da un blocchetto all'altro.
    coords=obj.data.uv_layers.active.data
    shifts={}
    start=0
    for index,(key,end,_) in enumerate(parts):
        if (key.startswith('header.') and key.count('.')==1 or
                key.startswith('pipe.') and key.count('.')==2):
            shifts.update(dict.fromkeys(range(start,end),(key.startswith('header.'),index*.257%1)))
        start=end
    for corner in obj.data.loops:
        if corner.vertex_index in shifts:
            horizontal,delta=shifts[corner.vertex_index]
            uv=coords[corner.index]
            x,y=uv.uv
            uv.uv=(-y+delta,x) if horizontal else (x+delta,y)
    return obj


if __name__=='__main__':
    export_static(__file__,build)
