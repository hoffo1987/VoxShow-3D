"""Frollino con bordo smerlato, pasta granulosa e schegge di cioccolato fondente."""

import sys
from math import cos, exp, sin, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model, material
from frolla import MORSELS, UNDERSIDE, generate


DOUGH = "MI_Frolla"
COCOA = "MI_Cacao"
STEPS = 144


def crown(x, y):
    """La pasta si gonfia al centro, ritirandosi tutt'intorno alle inclusioni."""
    h = 1.504-.028*(x*x+y*y)
    h += .028*sin(3.21*x+1.6*y)*sin(2.74*y-x)+.017*cos(8.76*y+2.42*x)
    h += .013*sin(12.81*x-7.12*y)+.011*cos(24.31*x+1.85*y)*sin(13*y)
    for a,b,r in MORSELS:
        d = ((x-a)**2+(y-b)**2)/r**2
        if d < 6:
            h += r*(.103*exp(-((d-1.69)/.73)**2)-.32*exp(-d/1.26))
    return h


def pastry(m):
    # Scanalature dello stampo e svasatura della base. Il fondo appoggia sull'anello
    # a quota zero. I solchi si attenuano avvicinandosi al centro.
    profile = [(.43,.009), (1.7,.009), (2.24,0), (2.39,.039), (2.51,.112),
               (2.594,.219), (2.648,.344), (2.658,.463), (2.651,.63),
               (2.643,.81), (2.635,.932), (2.608,1.027), (2.56,1.14),
               (2.487,1.242), (2.402,1.303), (2.339,1.325), (2.276,1.301),
               (2.232,1.247), (2.19,1.264), (2.135,1.335)]
    profile += [(2.07-.069*k,None) for k in range(29)]
    rng = Random(45051)
    rings = []
    for r,z in profile:
        ring = []
        for i in range(STEPS):
            t = i*tau/STEPS
            tooth = sin(16*t+.152*sin(3*t)+.18*(r-2.65))
            scale = min(1., max(0., (r-1.86)/.65))
            crimp = .097*tooth+.017*cos(3*t)+.011*sin(7*t)
            radius = r+scale*(crimp+rng.uniform(-.011,.011))
            x, y = radius*cos(t), radius*sin(t)
            if z is None:
                h = crown(x,y)+rng.uniform(-.009,.009)
            elif z > .18:
                h = z+.018*cos(7*t)+.019*sin(5*t+1.84*z)+rng.uniform(-.012,.012)
                h -= .137*(.5-.5*tooth)**2*exp(-((r-2.412)/.244)**2)
            else:
                h = z
            ring.append((x,y,h))
        rings.append(ring)
    m.loft(DOUGH, rings)
    return len(profile)


def chunk(m, rng, center, size, normal, lift):
    """Scheggia dai bordi irregolari, smussata dove il cioccolato si è fuso."""
    n = Vector(normal)
    u = n.orthogonal().normalized()
    v = n.cross(u)
    theta = rng.uniform(0,tau)
    drift = rng.uniform(-.44,.44)
    squash = rng.uniform(.56,.95)
    rays = []
    for j in range(13):
        a = tau*j/13
        radius = size*rng.uniform(.917,1.093)*(1+.114*cos(3*a+theta)+.118*sin(4*a))
        x,y = radius*cos(a), squash*radius*sin(a)
        rays.append((x*cos(theta)-y*sin(theta), y*cos(theta)+x*sin(theta)))
    rings = []
    for h,k in ((-.216,.68),(-.084,1.075),(.0,1.027),(.51*lift,.936),
                (.87*lift,.725), (lift,.417), (1.039*lift,.198)):
        ring = []
        for x,y in rays:
            a = x*k+max(0,h)*drift
            b = y*k-.22*max(0,h)
            height = h+min(1.,lift/.073)*k*(.116*x+.075*y+rng.uniform(-.013,.013))
            if n.z < 0:
                height = h
            ring.append(Vector(center)+a*u+b*v+height*n)
        rings.append(ring)
    m.loft(COCOA, rings)


def map_surface(mesh, rows):
    """La trama del fianco si svolge in una fascia. La cucitura è sul retro."""
    last = (rows-1)*STEPS
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        row,col = divmod(face.index,STEPS)
        base = face.index == last or row < 5
        side = 5 <= row < 12
        if face.index >= last+2:
            axis = max(range(3), key=lambda k: abs(face.normal[k]))
            a,b = ((1,2),(0,2),(0,1))[axis]
        for j, index in enumerate(face.loop_indices):
            pt = 100*mesh.vertices[mesh.loops[index].vertex_index].co
            if face.index >= last+2:
                x,y = 872+42*pt[a], 1392+77*pt[b]
            elif base:
                x,y = 360+116*pt.x,1388+116*pt.y
            elif side:
                x,y = 2048*(col+(j in (1,2)))/STEPS,1800+142*pt.z
            else:
                x,y = 512+166*pt.x,512+166*pt.y
            uv[index].uv = (x/1024,y/2048)


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder)
    for slot in (DOUGH,COCOA):
        if slot not in bpy.data.materials:
            mat = material("MI_Ocra").copy()
            mat.name = slot
    m = Model()
    rows = pastry(m)
    rng = Random(45052)
    for x,y,r in MORSELS:
        lift = rng.uniform(.28,.65)*r
        chunk(m, rng, (x,y,crown(x,y)+.205*r), r, (0,0,1), lift)
    for x,y,r in UNDERSIDE:
        chunk(m, rng, (x,y,.054), r, (0,0,-1), .049)
    # Frammenti intercettati dallo stampo sulla fascia esterna.
    for j,h,r in ((1,.54,.106),(4,.43,.166),(9,.81,.128),(13,.72,.182),(15,.52,.094)):
        t = (j+.25)*tau/16
        chunk(m, rng, (2.687*cos(t),2.687*sin(t),h), r, (cos(t),sin(t),0), .072)
    body = Model()
    body.loft(DOUGH, [[(r*cos(t),r*sin(t),z) for t in (tau*i/16 for i in range(16))]
                      for r,z in ((2.5,0),(2.78,.76),(2.34,1.43),(1.72,1.62))])
    body.finish(f"UCX_{name}_00", 130).data.materials.clear()
    obj = m.finish(name, 22500)
    map_surface(obj.data, rows)
    return obj


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
