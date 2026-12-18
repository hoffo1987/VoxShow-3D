"""Lettere bombate di vetro opalino. Spigoli e occhi disegnati per la spia di regia."""

from math import cos, sin, tau

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from regia import DARK

GLASS = "MI_OpalinaSpia"


def oval(rx,rz,r):
    return [(cx*(rx-r)+r*cos(a),cz*(rz-r)+r*sin(a))
            for j,(cx,cz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for a in ((j+i/14)*tau/4 for i in range(15))]


def round_edges(points,width):
    """Piccoli raccordi fra le aste rettilinee, anche negli angoli rientranti."""
    out = []
    for i,p in enumerate(points):
        b = Vector(p)
        a = b+(Vector(points[i-1])-b).normalized()*width
        c = b+(Vector(points[(i+1)%len(points)])-b).normalized()*width
        for t in (0.,.25,.5,.75,1.):
            out.append((1-t)**2*a+2*t*(1-t)*b+t*t*c)
    return out


def shoulder(x,z,rx,rz):
    return [(x+rx*cos(i*tau/56),z+rz*sin(i*tau/56)) for i in range(-14,15)]


def contours():
    # Occhio della O rettilineo sui fianchi. Le curve oltrepassano leggermente
    # la linea di base e la sommità delle aste per compensazione ottica.
    yield -13.869, oval(3.159,4.099,2.532), oval(1.37,2.467,1.184)
    yield -6.276, round_edges([(-3.151,-3.964),(-1.469,-3.964),(-1.469,.937),
          (1.534,-3.964),(3.151,-3.964),(3.151,3.964),(1.469,3.964),
          (1.469,-.935),(-1.55,3.964),(-3.151,3.964)],.58), ()
    yield 3.49, round_edges([(-3.612,-3.964),(-1.704,-3.964),(-1.225,-2.324),
          (1.217,-2.324),(1.705,-3.964),(3.613,-3.964),
          (1.01,3.964),(-1.017,3.964)],.638), [
              (-.87,-.918),(.87,-.918),(.092,1.833),(-.092,1.833)]
    yield 9.142, oval(.929,3.964,.394), ()
    yield 14.464, [(-3.022,-3.964),(-1.23,-3.964),(-1.23,-.909),(-.137,-.909),
                    (1.415,-3.964),(3.489,-3.964)] + [
                    (.364+2.568*cos(a),1.451+2.513*sin(a)) for a in
                    (-1.048+i*(tau*.25+1.048)/32 for i in range(33))
                  ] + [(-3.022,3.964)], [(-1.23,.694)] + shoulder(.183,1.571,1.006,.877) + [(-1.23,2.448)]


def outline(path,inside):
    vertices = [Vector(v) for v in path]
    if (sum(vertices[i-1].cross(p) for i,p in enumerate(vertices))<0)!=inside:
        vertices.reverse()
    tangents = [(p-vertices[i-1]).normalized() for i,p in enumerate(vertices)]
    normals = [Vector((-v.y,v.x)) for v in tangents]
    return [(p,(a+b)/(1+a.dot(b))) for p,a,b in zip(vertices,normals,normals[1:]+normals[:1])]


def letter(m,x,edge,eye):
    loops = [outline(edge,False)]
    if eye:
        loops.append(outline(eye,True))
    # Zoccolo di metallo brunito e profilo continuo. La superficie in alto
    # si raccorda in cinque passaggi, anche all'interno di O, A e R.
    slices = [(3.716,-.054),(3.798,-.054),(3.827,-.042),(3.842,-.012),
              (3.844,.064),(3.861,.064),(3.997,.064),(4.044,.072),
              (4.091,.095),(4.127,.137),(4.145,.187),(4.15,.231)]
    start = len(m.vertices)
    width = sum(len(loop) for loop in loops)
    for k,(depth,inset) in enumerate(slices):
        for loop in loops:
            base = len(m.vertices)
            for i,(p,n) in enumerate(loop):
                u,z = p+inset*n
                m.vertices.append(Vector((x+u,-depth,8+z)))
                if k:
                    a,b = base+i,base+(i+1)%len(loop)
                    m.face((a-width,b-width,b,a),DARK if k<5 else GLASS,k!=4)
    for k in (0,len(slices)-1):
        inset = slices[k][1]
        caps = [[p+inset*n for p,n in loop] for loop in loops]
        coords = sum(caps,[])
        offset = start+k*width
        for i,j,h in tessellate_polygon(caps):
            if ((coords[j]-coords[i]).cross(coords[h]-coords[i])<0)==bool(k):
                j,h = h,j
            m.face((offset+i,offset+j,offset+h),GLASS if k else DARK)


def letters(m):
    for x,edge,eye in contours():
        letter(m,x,edge,eye)
