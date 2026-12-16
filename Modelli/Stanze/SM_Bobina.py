"""Bobina di nastro rimovibile da 32 cm con flange tornite e collisore cilindrico."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def spoke(m, y, z, angle):
    """Asola passante stampata nella flangia. Dietro si vede il nastro."""
    rings = []
    for depth,w,h,r in ((.23,5.5,1.95,.32), (-.23,5.5,1.95,.32),
                        (-.23,3.54,1.1,1.04), (-.108,3.42,.98,.92),
                        (.108,3.42,.98,.92), (.23,3.54,1.1,1.04)):
        ring = []
        for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for step in range(5):
                a = math.tau*(i+step/4)/4
                u = 8+sx*(w-r)+r*math.cos(a)
                v = sz*(h-r)+r*math.sin(a)
                ring.append((u*math.cos(angle)-v*math.sin(angle), y+depth,
                             z+u*math.sin(angle)+v*math.cos(angle)))
        rings.append(ring)
    m.loft("MI_Alluminio", rings, False, closed=True)


def build(name):
    m = Model()
    dark = "MI_Metallo"
    front = (90, 0, 0)
    x, z = 0, 16
    for y in (-10,-7):
        m.collar("MI_Alluminio", (x,y,z), (0,1,0), 16, 13, .52, 48)
        for i in range(6):
            a = i*math.tau/6
            if y == -10 and i == 0:
                # La razza sotto l'etichetta è piena.
                m.box("MI_Alluminio", (x+8,y,z), (11, .46, 3.9))
            else:
                spoke(m, y, z, a)
        m.collar("MI_Alluminio",(x,y,z),(0,1,0),4,1,.6,28)
    m.collar("MI_Noce",(x,-8.5,z),(0,1,0),13.5,1,2.45,48)
    # Avvolgimento, mozzo e fissaggi sulla flangia rivolta verso il vetro.
    for r in (6.,7.1,8.5,9.3,11.1,12.5):
        m.collar(dark,(x,-9.73,z),(0,1,0),r,r-.105,.055,64)
    m.collar("MI_Ottone",(x,-10.31,z),(0,1,0),3.25,1.3,.28,32)
    m.collar(dark,(x,-10.27,z),(0,1,0),15.39,15.19,.08,64)
    for i in range(6):
        a = i*math.tau/6
        u, v = x+14.15*math.cos(a), z+14.15*math.sin(a)
        m.rod(dark,(u,-10.2,v),(u,-10.32,v),.47,12)
        m.rod("MI_Ottone",(u,-10.31,v),(u,-10.4,v),.29,12)
    m.box("MI_Avorio",(x+8.54,-10.28,z),(7.41,2.52,.13),.38,rotation=front)
    # Sigla VOX sul raggio e tratto di nastro guida avorio in testa al rotolo.
    for path in (((5.85,.76),(6.51,-.76),(7.17,.76)),
                 ((7.88,.76),(9.2,.76),(9.2,-.76),(7.88,-.76),(7.88,.76)),
                 ((9.91,.76),(11.23,-.76)), ((9.91,-.76),(11.23,.76))):
        for a,b in zip(path,path[1:]):
            m.rod(dark,(x+a[0],-10.37,z+a[1]),(x+b[0],-10.37,z+b[1]),.101,6)
    m.loft("MI_Avorio", [[(r*math.cos(a),y,z+r*math.sin(a))
                         for r,y in ((13.38,-9.69),(13.54,-9.69),(13.54,-7.31),(13.38,-7.31))]
                         for a in (1.31,1.44,1.57,1.70,1.83)])
    for r in (6.,7.1,8.5,9.3,11.1,12.5):
        m.collar(dark,(x,-7.27,z),(0,1,0),r,r-.105,.055,64)
    for v in m.vertices:
        v.y += 8.5
    # Foro centrale, bordo rullato e doppio fianco visibili anche in mano.
    for side in (-1, 1):
        m.collar("MI_Ottone", (0, side*1.83, z), (0,1,0), 2.98, 1.07, .42, 48)
        # Rondella di bloccaggio e labbro interno della flangia.
        m.collar(dark,(0, side*1.858, z), (0,1,0), 3.91,3.3,.205,48)
        m.collar("MI_Ottone",(0, side*1.811, z), (0,1,0), 13.53,13.21,.152,64)
        for i in range(6):
            a = math.tau*i/6
            u, h = math.cos(a), math.sin(a)
            m.rod("MI_Ottone", (3.56*u,side*1.904,z+3.56*h), (3.56*u,side*1.983,z+3.56*h), .193, 6)
        m.collar(dark, (0, side*1.78, z), (0,1,0), 15.92, 15.74, .19, 80)
        for i in range(12):
            t = math.tau*i/12
            a, b = 13.52*math.cos(t), 13.52*math.sin(t)
            m.rod(dark, (a, side*1.72, z+b), (a, side*1.84, z+b), .18, 12)
    model = m.finish(name, 18000)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.16, depth=.041)
    collider = bpy.context.object
    collider.name = f"UCX_{name}_00"
    collider.data.transform(Matrix.Translation((0,0,.16)) @ Matrix.Rotation(math.pi/2,4,'X'))
    return model


if __name__ == "__main__":
    export_static(__file__, build)
