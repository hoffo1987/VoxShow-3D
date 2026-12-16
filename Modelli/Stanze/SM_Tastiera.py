"""Tastiera compatta senza fili. Il poggiapolsi rimane sul banco."""

import sys
from math import cos, radians, sin, tau
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static


def legend(m, slot, local, x, y, glyph, height=1.255, scale=1):
    # Stampa dei tasti su griglia 3 × 5. Ogni tratto è una striscia di inchiostro
    # nello stesso spazio inclinato del copritasto, 0,25 mm sopra la superficie.
    # I punti sono numerati da sinistra a destra, a partire dall'angolo in basso.
    lines = {
        "Q": "02ec0 42", "W": "c042e", "E": "ec02 68", "R": "0ce86 72",
        "T": "ce d1", "Y": "c7e 71", "U": "c02e", "I": "d1", "O": "02ec0",
        "P": "0ce86", "A": "09db2 68", "S": "ec6820", "D": "0cdb510", "F": "0ce 68",
        "G": "ec0287", "H": "c0 e2 68", "J": "e213", "K": "c0 e62", "L": "c02",
        "Z": "ce02", "X": "c2 e0", "C": "ec02", "V": "c1e", "B": "0cdb7510 67",
        "N": "0c2e", "M": "0c7e2", "1": "9d1", "2": "ce8602", "3": "ce20 68",
        "4": "c68 e2", "5": "ec6820", "6": "ec0286", "7": "ce0", "8": "ce20c 68",
        "9": "86ce20", "0": "ce20c",
        "<": "86 963", "^": "1d 9db", ">": "68 b85", "v": "d1 315",
        "+": "68 a4", "-": "68", "/": "0e", ",": "40", ".": "14", "'": "da",
        "[": "dc01", "]": "de21", "=": "9b 35", ";": "da 40",
    }

    def point(label):
        row, col = divmod(int(label, 16), 3)
        return (col-1)*.243, (row-2)*.185

    for path in lines[glyph].split():
        for a, b in zip(path, path[1:]):
            u, v = point(a)
            p, q = point(b)
            k = .052/((p-u)**2 + (q-v)**2)**.5
            dx, dy = (p-u)*k, (q-v)*k
            start = len(m.vertices)
            for i, j in ((u-dx+dy, v-dy-dx), (p+dx+dy, q+dy-dx),
                         (p+dx-dy, q+dy+dx), (u-dx-dy, v-dy+dx)):
                m.vertices.append(Vector(local(x+i*scale, y+j*scale, height)))
            m.face(range(start, start+4), slot)


def keyboard(m, dark, steel, brass):
    # Scocca a cuneo, fianchi in alluminio. Il bordo basso guarda il doppiatore.
    tilt = 4
    c, s = cos(radians(tilt)), sin(radians(tilt))

    def local(x, y, z):
        return (x, y*c-z*s, 1.13+y*s+z*c)

    m.box(dark, local(0, 0, 0), (36.8, 13.4, 1.12), 1.2, .28, 5, (tilt, 0, 0))
    m.box("MI_Tela", local(0, 0, .54), (35.23, 12.35, .079), .74, steps=5, rotation=(tilt, 0, 0))
    for side in (-1, 1):
        m.box(steel, local(side*18.1, 0, 0), (.65, 12.2, 1.15), .29, .1, 1, (tilt, 0, 0))
        m.box("MI_Tela", (side*13.4, -5.31, .12), (4.4, 1.3, .24), .47, .09, 4)
        m.box(dark, (side*13.4, 5, .57), (4.4, 1.3, .84), .45, .16, 5)
        m.box("MI_Tela", (side*13.4, 5, .11), (4.23, 1.15, .22), .45, .07, 4)
        m.box(brass, local(side*18.1, 0, .57), (.18, 11.6, .052), .075, rotation=(tilt, 0, 0))
    # I tasti si allargano alla base e hanno una vera fuga tra le file.
    rows = (
        [1.4, 1.25, 1.25, 6, 1.25, 1.25, 1.1, 1, 1, 1],
        [2.4] + [1]*10 + [2.1, 1, 1.5],
        [1.8] + [1]*11 + [2.2, 1, 1],
        [1.5] + [1]*12 + [1.5, 1, 1],
        [1]*13 + [2, 1, 1],
    )
    labels = (
        {0:"CTRL", 1:"FN", 2:"ALT", 4:"ALT", 5:"FN", 6:"CTRL"},
        {0:"MAIUSC", 8:",", 9:".", 10:"/", 11:"MAIUSC", 13:"MUTO"},
        {0:"BLOC", 10:";", 11:"'", 12:"INVIO", 13:"INS", 14:"DEL"},
        {0:"TAB", 11:"[", 12:"]", 13:"=", 14:"PG+", 15:"PG-"},
        {0:"ESC", 14:"INIZ", 15:"FINE"},
    )
    for row, widths in enumerate(rows):
        letters = ("", " ZXCVBNM", " ASDFGHJKL", " QWERTYUIOP", " 1234567890")[row]
        x = -sum(widths)*.98
        y = (row-2)*1.98-.7
        for key, width in enumerate(widths):
            w = width*.98
            printed = key < len(letters) and letters[key] != " "
            slot = "MI_Avorio" if printed else "MI_Petrolio"
            if row == 2 and width == 2.2 or row == 0 and width == 6:
                slot = brass
            if row == 0 and key >= 7:
                slot = steel
            # Spigoli morbidi e profilo rastremato dei copritasti.
            rings = []
            for d, h in ((.07, .51), (.085, .68), (.21, 1.16), (.25, 1.21), (.31, 1.23)):
                ring = []
                for corner, (i, j) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                    for step in range(4):
                        a = (corner+step/3)*tau/4
                        ring.append(local(x+w+i*(w-d-.18)+.18*cos(a), y+j*(.81-d)+.18*sin(a), h))
                rings.append(ring)
            m.loft(slot, rings)
            if printed:
                legend(m, dark, local, x+w-.13, y+.08, letters[key])
                if letters[key] in ("F", "J"):
                    m.box(dark, local(x+w, y-.49, 1.255), (.52, .086, .073), rotation=(tilt, 0, 0))
            elif row == 0 and key >= 7:
                legend(m, dark, local, x+w, y, "<v>"[key-7])
            elif row == 1 and key == 12:
                legend(m, "MI_Avorio", local, x+w, y, "^")
            elif row == 4 and key in (11, 12):
                legend(m, "MI_Avorio", local, x+w, y, "-+"[key-11])
            elif key in labels[row]:
                word = labels[row][key]
                scale = min(1., (2*w-.76)/(.79*len(word)))
                for j, char in enumerate(word):
                    legend(m, dark if slot == brass else "MI_Avorio", local,
                           x+w+(j-(len(word)-1)*.5)*.79*scale, y, char, scale=scale)
            elif row == 4 and key == 13:
                # Scorciatoie di montaggio e tasti di ritorno.
                length = 1.18
                m.box("MI_Avorio", local(x+w, y, 1.25), (length, .13, .065), rotation=(tilt, 0, 0))
                for sign in (-1, 1):
                    m.rod("MI_Avorio", local(x+w-.58, y, 1.26), local(x+w-.19, y+sign*.31, 1.26), .064, 5)
            x += 2*w
    for i in range(12):
        x = (i-5.5)*2.12-4
        m.box(brass if i == 0 else dark, local(x, 5.1, .77),
              (1.84, 1.26, .6), .18, .07, 3, (tilt, 0, 0))
        label = "F"+str(i+1)
        for j, char in enumerate(label):
            legend(m, dark if i == 0 else "MI_Avorio", local,
                   x+(j-(len(label)-1)*.5)*.43, 5.1, char, 1.097, .51)
    for i in range(3):
        m.box("MI_Opale" if i == 0 else steel, local(11+i*1.6, 5.15, .58), (1, .24, .12),
              rotation=(tilt, 0, 0))
    # Jog a filo dell'ultima fila per cercare un punto della registrazione.
    # Ghiera zigrinata e incavo per il dito restano nel profilo del tasto.
    axis = (0,-s,c)
    m.collar(brass,local(16,5.08,.674),axis,.89,.76,.211,36)
    m.rod(dark,local(16,5.08,.58),local(16,5.08,1.062),.712,36)
    for i in range(16):
        a = i*tau/16
        x,y = 16+.71*cos(a),5.08+.71*sin(a)
        m.rod(steel,local(x,y,.779),local(x,y,1.028),.039,6)
    m.collar(steel,local(16.34,5.01,1.066),axis,.215,.151,.076,16)
    for sign in (-1,1):
        x = 9.36+sign*.21
        m.loft("MI_Avorio", [[local(x-sign*.14,5.15-sign*.27,h),local(x+sign*.18,5.15,h),
                              local(x-sign*.14,5.15+sign*.27,h)] for h in (.552,.632)],False)
    # Fondo apribile, viti di assemblaggio e indicatore per l'associazione.
    m.box(steel, local(0, 2.98, -.554), (14.32, 4.1, .08),
          .74, steps=6, rotation=(tilt, 0, 0))
    m.box(dark, local(0, 2.98, -.58), (14.06, 3.84, .09),
          .63, steps=6, rotation=(tilt, 0, 0))
    for side in (-1, 1):
        for y in (-3, 0, 3):
            x = side*16.5
            m.rod(steel, local(x, y, -.53), local(x, y, -.639), .222, 14)
            m.rod("MI_Tela", local(x, y, -.63), local(x, y, -.65), .097, 6)
    m.rod(brass, local(9, 3, -.53), local(9, 3, -.661), .58, 24)
    m.rod("MI_Tela", local(9, 3, -.65), local(9, 3, -.69), .41, 24)
    for j in range(4):
        m.box(steel, local(0, 3.41+j*.238, -.627), (2.32, .114, .049),
              rotation=(tilt, 0, 0))


def build(name):
    m = Model()
    keyboard(m, "MI_Metallo", "MI_Alluminio", "MI_Ottone")
    m.collision((0, 0, 1.3), (36.82, 13.12, 2.6))
    return m.finish(name, 24000)


if __name__ == "__main__":
    export_static(__file__, build)
