"""Anta dal corridoio (−Y). Il cardine sinistro a quota zero è sullo spigolo interno."""

import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import BOTTOM_GAP, PANEL_DEPTH, Model, door_dimensions, export_static


WOOD, METAL = "MI_Legno", "MI_Metallo"
FRONT = (90, 0, 0)


def hardware(m, x, surface, side):
    # La piastra lunga, col cilindro, è sul corridoio. Quote di profondità
    # riferite al legno, perché l'ingombro della leva deve restare di 6,8 cm.
    def y(distance):
        return surface + side * distance

    def boss(z, profile, sides=16):
        m.tube(METAL, [(x, y(d), z, radius) for d, radius in profile], sides)

    height = 22.5 if side < 0 else 13.5
    m.box(METAL, (x, y(.26), 100), (6.2, height, .64), 1.15, .16, 3, FRONT)
    m.box(METAL, (x, y(.64), 100), (5.66, height-.62, .28), .92, .1, 3, FRONT)
    margin = 1.23 if side < 0 else .78
    for z in (100-height/2+margin, 100+height/2-margin):
        boss(z, [(.75, .32), (.83, .32), (.89, .22)], 8)

    # La rosetta è tornita con un incavo tra ghiera fissa e perno.
    boss(103.5, [(.74, 2.03), (.89, 2.03), (1.14, 1.86), (1.21, 1.62),
                 (1.21, 1.36), (1.10, 1.22), (1.10, 1.06), (1.24, .98),
                 (3.67, .98), (4.11, 1.08)], 20)
    # Il gomito e la presa sono un unico profilo, con il terminale
    # leggermente rientrante per non lasciare uno spigolo verso chi passa.
    m.tube(METAL, [(x-dx, y(d), 103.5+dz, r) for dx, d, dz, r in (
        (0, 3.82, 0, 1.04), (0, 4.12, 0, 1.09), (.13, 4.69, 0, 1.13),
        (.58, 5.19, 0, 1.16), (1.26, 5.54, 0, 1.17), (2.12, 5.61, 0, 1.16),
        (4.0, 5.62, .03, 1.12), (9.85, 5.62, .15, 1.18),
        (11.52, 5.57, .17, 1.17), (12.02, 5.47, .17, 1.08),
        (12.28, 5.40, .17, .85), (12.36, 5.38, .17, .57))], 12)
    if side < 0:
        boss(96.28, [(.74, 1.52), (.89, 1.52), (1.06, 1.36), (1.06, 1.09),
                     (.96, 1.03), (1.11, .96)], 16)
        m.box(METAL, (x, y(1.13), 96.28), (.29, 1.22, .09), .13, rotation=FRONT)
    else:
        boss(97.68, [(.72, 1.3), (1.21, 1.3), (1.42, 1.13)], 12)
        m.box(METAL, (x, y(1.68), 97.68), (2.82, .74, .82), .35, .19, 2, FRONT)


def build(name):
    _, _, _, width, height = door_dimensions()
    if width < .40 or height < 1.20:
        raise ValueError("L'anta è troppo piccola per la maniglia")
    w, h, depth, gap = width*100, height*100, PANEL_DEPTH*100, BOTTOM_GAP*100
    m = Model()
    # Due facce in rovere, bordi pieni e una fresatura a V sottile lungo
    # il perimetro. Il profilo continua anche sul retro dell'anta.
    profile = [(3.38, 0), (3.08, .14), (2.9, .14), (2.62, 0), (.35, 0),
               (.12, .09), (0, .34)]
    rings = []
    for side, values in ((1, profile), (-1, reversed(profile))):
        for inset, d in values:
            y = -d if side == 1 else -depth+d
            rings.append([(x, y, z+gap) for x, z in
                          [(inset, inset), (w-inset, inset), (w-inset, h-inset), (inset, h-inset)]])
    m.loft(WOOD, rings, False)
    # Il taglio destro ha una piccola mortasa per la piastra. Arretriamo
    # il legno sotto il metallo per lasciare la serratura a filo.
    right = (len(profile)-1)*4+1
    outer = m.faces[right]
    del m.faces[right]
    del m.surface[right]
    # L'ordine segue l'estrusione: basso interno, alto interno, alto esterno,
    # basso esterno. Le quattro pareti circondano l'incavo senza tappi.
    for x in (w, w-.32):
        start = len(m.vertices)
        m.vertices.extend(Vector((x, y, z)) for y, z in
                          [(-.51, 90.84), (-.51, 111.54),
                           (.51-depth, 111.54), (.51-depth, 90.84)])
        inner = list(range(start, start+4))
        for i in range(4):
            j = (i+1) % 4
            m.face((outer[i], outer[j], inner[j], inner[i]), WOOD)
        outer = inner
    m.face(outer, WOOD)
    for side in (-1, 1):
        hardware(m, w-8.5, -depth if side < 0 else 0, side)
        # Bordo intarsiato e raccordo in ottone alla base della leva.
        y = -depth if side < 0 else 0
        m.collar("MI_Ottone",(w-8.5,y+side*1.57,103.5),(0,1,0),1.23,.93,.32,30)
        for k in (-1,1):
            m.box("MI_Noce", (w/2+k*(w/2-4.9),y+side*.012,gap+h/2),(.61,.07,h-9.16))
            m.box("MI_Ottone", (w/2+k*(w/2-4.9),y+side*.049,gap+h/2),(.16,.047,h-9.16))
            m.box("MI_Noce",(w/2,y+side*.012,gap+h/2+k*(h/2-4.9)),(w-10.41,.07,.61))
            m.box("MI_Ottone",(w/2,y+side*.049,gap+h/2+k*(h/2-4.9)),(w-10.41,.047,.16))
        for i in range(-4,5):
            height = (1.4,2.8,4.6,2.2,6.6,2.2,4.6,2.8,1.4)[i+4]
            m.box("MI_Ottone",(w/2+i*1.52,y+side*.06,gap+22),(.68,height,.14),.32,rotation=FRONT)
        # Una battuta salva il legno alla base, arretrata sui due bordi.
        m.box(METAL, (w/2, -depth/2+side*(depth/2+.03), gap+1.34),
              (w-1.28, 1.57, .14), .34, rotation=FRONT)

    # Sul taglio dell'anta, la serratura e le sue due viti restano entro
    # l'ingombro nominale. Il bordo del legno è leggermente smussato.
    m.box(METAL, (w-.225, -depth/2, 101.19), (20.55, depth-1.11, .33),
          .42, .08, 3, (0, 90, 0))
    for z in (92.6, 109.9):
        m.rod(METAL, (w-.14, -depth/2, z), (w, -depth/2, z), .35, 10)
    m.box(METAL, (w-.062, -depth/2, 103.5), (3.4, 1.65, .124),
          .28, .045, 2, (0, 90, 0))
    # Tre intarsi sopra la targa, come le finestre della plafoniera.
    for dx in (-3.3, 0, 3.3):
        m.box(METAL, (w/2+dx, -depth-.11, .803*h), (1.48, 5.52, .32), .69, .1, 3, FRONT)
    m.collision((w/2, -depth/2, gap+h/2), (w, depth, h))
    return m.finish(name, 7200)


if __name__ == "__main__":
    export_static(__file__, build)
