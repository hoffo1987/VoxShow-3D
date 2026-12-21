"""Fregi e smalti della coppia da caffè dello studio. Quote in centimetri."""

from math import cos, sin, tau

import bpy

from comune import material


CREAM = "MI_SmaltoPanna"
TEAL = "MI_SmaltoMare"
AMBER = "MI_SmaltoAmbra"
GOLD = "MI_Ottone"


def glazes():
    # I tre slot rimangono distinguibili anche nella scena di sola modellazione.
    for slot, tint in ((CREAM,(.93,.817,.626)), (TEAL,(.012,.164,.177)), (AMBER,(.921,.353,.054))):
        if slot not in bpy.data.materials:
            mat = material("MI_Ceramica").copy()
            mat.name = slot
            mat.diffuse_color = (*tint,1.)
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = mat.diffuse_color
            shader.inputs["Roughness"].default_value = .22


def glaze(m, rings, colors):
    """Ogni filetto è parte del profilo tornito. Il colore cambia tra due sezioni."""
    start = len(m.surface)
    n = len(rings[0])
    m.loft(CREAM, rings)
    for i, slot in enumerate(colors[:-1]):
        if slot != CREAM:
            a = start+n*i
            m.surface[a:a+n] = [(slot, True)]*n


def seal(m, x, z, k):
    """Timbro del laboratorio sotto il piede ad anello. Sette barre per la forma d'onda."""
    m.collar(TEAL, (x,0,z), (0,0,1), 1.64*k,1.56*k,.026,72)
    m.collar(AMBER, (x,0,z), (0,0,1), 1.435*k,1.402*k,.026,72)
    for i,h in enumerate((.39,.82,1.24,2.13,1.4,.74,.43)):
        m.box(TEAL, (x+(i-3)*.286*k,0,z), (.153*k,h*k,.029), .072*k,steps=4)


def sunset(m, x, z, k):
    """Disco arancio e riflessi dipinti a pennello sul fondo piano."""
    m.rod(AMBER, (x,.835*k,z-.014), (x,.835*k,z+.012), .722*k, 64)
    for i,span in enumerate((1.94,1.62,1.04,.71)):
        sections = []
        for j in range(41):
            t = j/20-1
            u = span*t+.088*sin(i*3.9)
            v = -.11-i*.301+.087*sin(4*t+i*.61)
            w = .013+.07*(1-t**4)
            sections.append([(x+k*u, k*(v+d), z+h)
                             for d,h in ((-w,-.012),(w,-.012),(w,.015),(-w,.015))])
        m.loft(GOLD if i==1 else TEAL, sections, False)
