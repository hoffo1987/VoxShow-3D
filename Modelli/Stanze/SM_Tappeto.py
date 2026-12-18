"""Tappeto dello studio. Vello scolpito, testate a tela, cimose avvolte e frange."""

import sys
from math import cos, sin, pi
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_model, material
from annodatura import generate
from frange import COTTON, LINEN, HONEY, fringe
from telaio import LEVELS, chart


PILE, SEA, RUST, BACK = "MI_Tappeto", "MI_OrditoMare", "MI_OrditoRame", "MI_Rovescio"
WIDTH, DEPTH, RADIUS = 154.84, 129.75, 9.5
TINTS = {
    PILE:(1.,1.,1.), SEA:(.022,.114,.121), RUST:(.509,.114,.038),
    COTTON:(.81,.666,.443), LINEN:(.46,.30,.162), HONEY:(.64,.278,.043), BACK:(.31,.191,.087),
}


def cloth(m):
    # Campionare più fitto sulle fasce rasate. Negli angoli il reticolo si
    # chiude su un quarto di cerchio senza tagliare o sovrapporre i quadranti.
    a = np.r_[np.arange(1,111)*1.34,np.linspace(148.,151.2,5),151.57,151.8,152.,153.,154.,154.54,WIDTH]
    b = np.r_[np.arange(1,96)*1.34,128.35,129.06,129.50,DEPTH]
    x,y = np.meshgrid(np.r_[-a[::-1],0.,a],np.r_[-b[::-1],0.,b])
    u = np.maximum(0,(np.abs(x)-WIDTH+RADIUS)/RADIUS)
    v = np.maximum(0,(np.abs(y)-DEPTH+RADIUS)/RADIUS)
    x -= np.sign(x)*u*RADIUS*(1-np.sqrt(1-.5*v*v))
    y -= np.sign(y)*v*RADIUS*(1-np.sqrt(1-.5*u*u))
    # I bagni più chiari vengono rasati un po' più alti.
    rng = np.random.default_rng(465)
    z = LEVELS[chart(x,y)]+.006*np.sin(x*.52+y*.32)+.007*np.cos(y*.96)
    z += .005*rng.standard_normal(x.shape)
    z = np.clip(z,.455,.60)
    ramp = np.clip((np.abs(x)-151.50)/.51,0,1)
    z += (.302+.016*np.sin(y*2.7)-z)*ramp
    z -= .11*np.clip((np.abs(y)-129.03)/.72,0,1)
    z -= .053*np.clip((np.abs(x)-154.5)/.34,0,1)
    ny,nx = x.shape
    m.vertices.extend(Vector(p) for p in zip(x.flat,y.flat,z.flat))
    for j in range(ny-1):
        for i in range(j*nx,(j+1)*nx-1):
            m.face((i,i+1,i+1+nx,i+nx),PILE,True)
    rim = np.arange(nx*ny).reshape(ny,nx)
    perimeter = np.r_[rim[0,:-1],rim[:-1,-1],rim[-1,:0:-1],rim[:0:-1,0]].tolist()
    # La costa si ritira verso il fondo. Il rovescio conserva il disegno sotto
    # le catenelle trasversali. Il ventaglio chiude solo la superficie piana.
    for factor,h,slot in ((1.00045,.186,SEA),(.9998,.065,SEA),(.9991,.048,BACK)):
        start = len(m.vertices)
        for k in perimeter:
            px,py,_ = m.vertices[k]
            m.vertices.append(Vector((factor*px,factor*py,h)))
        ring = list(range(start,len(m.vertices)))
        for i,k in enumerate(perimeter):
            m.face((k,perimeter[i-1],ring[i-1],ring[i]),slot,True)
        perimeter = ring
    center = len(m.vertices)
    m.vertices.append(Vector((0,0,.048)))
    for i,k in enumerate(perimeter):
        m.face((k,perimeter[i-1],center),PILE)


def binding(m):
    # Percorso continuo da un angolo all'altro. Il filo obliquo stringe la costa
    # e cambia colore a intervalli regolari.
    end = WIDTH-RADIUS
    arc = RADIUS*pi/2
    distance = end+arc

    def profile(t,inset):
        a = min(pi/2,max(0,(abs(t)-end)/RADIUS))
        x = min(end,abs(t))+(RADIUS-inset)*sin(a)
        return (-x if t<0 else x),DEPTH-RADIUS+(RADIUS-inset)*cos(a)

    for sign in (-1,1):
        # Cordoni sotto i punti che avvolgono il bordo.
        for color,inset,z,r in ((SEA,-.067,.257,.183),(RUST,.56,.446,.09),(HONEY,.91,.494,.066)):
            path = []
            for t in np.linspace(-distance,distance,387):
                x,y = profile(t,inset)
                h = min(z,.244) if abs(x)>151.8 else z
                path.append((x,sign*y,h,r))
            m.tube(color,path,7)
        for i,t in enumerate(np.linspace(-distance+.19,distance-.19,696)):
            color = (COTTON if i%16 in (0,1) else HONEY if i%8==4 else RUST if i%8 in (2,6) else SEA)
            path = []
            for u,inside,z,r in ((-.141,.62,.345,.061),(-.081,.336,.486,.086),
                                  (.0,-.076,.422,.089),(.067,-.163,.226,.083),
                                  (.13,-.057,.115,.076),(.165,.23,.112,.066)):
                x,y = profile(t+u,inside)
                z -= max(0,z-.2)*.71*min(1,max(0,(abs(x)-151.41)/.48))
                path.append((x,sign*y,z,r))
            m.tube(color,path,4)
        # La fine del vello lascia tre centimetri alla fascia d'ordito.
        for x,z,r,slot in ((151.94,.322,.09,HONEY),(153.73,.315,.062,LINEN),
                           (154.33,.291,.109,SEA),(154.74,.248,.13,SEA)):
            m.tube(slot,[(sign*x,y,z+.009*sin(y*1.1),r) for y in range(-120,121,2)],7)
        for i in range(480):
            y = -119.75+i*.5
            slot = HONEY if i%12 in (0,1) else COTTON if i%3 else LINEN
            m.tube(slot,[(154.04*sign,y-.164,.263,.052),(154.4*sign,y-.088,.416,.066),
                         (154.78*sign,y,.389,.072),(154.918*sign,y+.087,.192,.068),
                         (154.57*sign,y+.14,.105,.054)],4)


def reverse(m):
    # Passate in cotone grezzo, filo più chiaro alle due estremità.
    for j in range(985):
        x = (j-492)*.3125
        end = 129.36-max(0,abs(x)-144.)**2*.070
        m.rod(LINEN if abs(x)>151 or j%4 else BACK,(x,-end,.051),(x,end,.051),.043,5)
    # Piccola etichetta ripiegata e cucita. Il segno delle sette barre è quello degli altri arredi.
    x,y = 139.,-115.
    m.box(COTTON,(x,y,.019),(11.8,6.6,.03),.20,.008)
    for sign in (-1,1):
        for offset in (4.72,4.96):
            m.rod(RUST,(x+sign*offset,y-3.27,.01),(x+sign*offset,y+3.27,.01),.009,5)
        for i in range(19):
            v = y-2.99+i*.33
            m.rod(LINEN,(x+sign*5.45,v,.014),(x+sign*5.46,v+.21,.014),.014,5)
    for i,h in enumerate((.59,1.30,1.93,1.13,1.65,1.22,.42)):
        m.box(RUST if i==3 else SEA,(x+(i-3)*.84,y,.005),(.43,2*h,.01),.135)


def build(name, fabric_folder=None):
    if fabric_folder:
        generate(fabric_folder)
    for slot,tint in TINTS.items():
        if slot not in bpy.data.materials:
            mat = material("MI_Avorio").copy()
            mat.name = slot
            mat.diffuse_color = (*tint,1.)
    m = Model()
    cloth(m)
    binding(m)
    reverse(m)
    fringe(m)
    obj = m.finish(name,615000)
    data = obj.data
    uv = data.uv_layers.active.data
    face_slot = data.materials.find(PILE)
    for face in data.polygons:
        if face.material_index == face_slot:
            for i in face.loop_indices:
                p = data.vertices[data.loops[i].vertex_index].co
                uv[i].uv = (.5+p.x/3.1,.5+p.y/2.6)
        else:
            for i in face.loop_indices:
                uv[i].uv *= 5.
    return obj


if __name__ == "__main__":
    export_model(__file__, build, with_textures=True)
