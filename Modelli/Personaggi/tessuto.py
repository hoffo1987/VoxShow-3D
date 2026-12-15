"""Rilievo dei fili reali del ritratto, proiettati sul loro cartamodello prima della posa."""

import math
import struct
import zlib

import numpy as np

from punti import norm, yarn_paths

SIZE = 2048
# Rettangoli in pixel, origine in basso a sinistra. Fra isole diverse c'è spazio per i mip.
REGIONS = {
    "body": (16, 16, 512, 896), "back": (560, 16, 512, 896),
    "sleeve": (1104, 16, 552, 896), "side": (1688, 16, 150, 560),
    "pocket": (1688, 608, 274, 304), "cross": (16, 944, 2016, 166),
    "hem": (16, 1142, 1080, 100), "cuff": (1128, 1142, 386, 100),
    "welt": (1546, 1142, 228, 70), "vest": (16, 1274, 520, 530),
    "ivory": (16, 1836, 670, 68), "cord": (724, 1274, 1308, 586),
    "turn": (724, 1892, 1308, 120),
}
SWATCHES = {"MI_Ocra": (.32, .133, .023), "MI_Avorio": (.715, .608, .443),
            "MI_Tela": (.039, .038, .046), "MI_Risvolto": (.097, .087, .083)}


def png(path, pixels):
    """PNG RGB8 senza profili o conversioni colore. L'origine UV è in basso."""
    def block(tag, data):
        return struct.pack(">I", len(data))+tag+data+struct.pack(">I", zlib.crc32(tag+data))

    h, w, _ = pixels.shape
    rows = np.zeros((h, 1+3*w), dtype=np.uint8)
    rows[:, 1:] = pixels[::-1].reshape(h, -1)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+block(b'IHDR', struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     +block(b'IDAT', zlib.compress(rows.tobytes(), 4))+block(b'IEND', b''))


def srgb(rgb):
    return np.rint(255*np.clip(1.055*np.maximum(rgb, 0)**(1/2.4)-.055, 0, 1)).astype('u1')


def region(rib, columns):
    if rib == "cord":
        return "turn" if columns == 104 else "cord"
    if rib is True:
        return "cuff" if columns == 21 else "welt"
    if rib is False:
        return "pocket" if columns == 13 else "side"
    return rib


def blur(image, step=1):
    for axis in (0, 1):
        image = (2*image+np.roll(image, step, axis)+np.roll(image, -step, axis))*.25
    return image


def project(grid, columns, rows, rib, cyclic, width, height):
    # Le stesse curve 3D del ritratto, comprese le valli fra le trecce.
    # Per ogni punto del tessuto si vede solo il filo più esterno.
    layer = np.full((height, width), -.8, dtype="f")
    if rib == "cord":
        y, x = np.indices(layer.shape, dtype="f")
        return .055*np.cos(math.tau*(x*columns/width+.035*np.sin(.043*y+.012*x)))
    for u, v, z, radius, length in yarn_paths(grid, columns, rows, rib, cyclic):
        if rib == "cross":
            u, v = v, u
        # Campiona ogni tratto, senza unire la fine di una riga all'inizio della successiva.
        mask = np.full_like(layer, -10)
        values = [q[:, :-1] for q in (u, v, z)]
        steps = [np.diff(q, axis=1)/8 for q in (u, v, z)]
        for k in range(8):
            x, y, depth = (a+k*b for a, b in zip(values, steps))
            np.maximum.at(mask, ((y*height).astype(int) % height, (x*width).astype(int) % width), depth)
        scale = (width if rib == "cross" else height)/length[-1]
        radius = float(np.mean(radius))
        r = max(2, min(10, scale*radius))
        side = math.ceil(r)
        for dy in range(-side, side+1):
            row = np.roll(mask, dy, 0)
            for dx in range(-side, side+1):
                d = 1-(dx*dx+dy*dy)/(r*r)
                if d > 0:
                    np.maximum(layer, np.roll(row, dx, 1)+radius*math.sqrt(d), out=layer)
    return blur(blur(layer))


def maps(folder, tiles):
    rng = np.random.default_rng(3121)
    color = np.zeros((SIZE, SIZE, 3), dtype="u1")
    normal = np.empty_like(color)
    normal[:] = (128, 128, 255)
    for i, tint in enumerate(SWATCHES.values()):
        color[1930:2048, 128*i:128*i+128] = srgb(np.array(tint))
    for label, args in tiles.items():
        x, y, width, height = REGIONS[label]
        h = project(*args, width, height)
        velvet = label in ("turn", "cord")
        cream = label in ("vest", "ivory")
        tint = ((.105, .096, .105) if label == "turn" else (.056, .055, .061) if velvet else
                (.715, .608, .443) if cream else (.46, .218, .046))
        wide = blur(blur(blur(h, 2), 4), 8)
        lint = rng.normal(0, 1, h.shape).astype("f")
        # Ombre di contatto nelle anse, con una variazione di tintura più ampia sugli incroci.
        dye = np.clip(.92+.62*(h-wide)+.13*(wide-h.mean())+.056*lint, .43, 1.24)
        relief = h + .33*wide + lint*(.006 if velvet else .014)
        dy, dx = np.gradient(relief*(5 if velvet else 6))
        # Normale tangente DirectX. La prima riga del PNG è la più alta in UV.
        n = np.dstack((-dx, dy, np.ones_like(dx)))
        for image, src in ((color, srgb(dye[:, :, None]*tint)),
                           (normal, np.rint(127.5+127.5*n/norm(n)[:, :, None]).astype("u1"))):
            image[y-14:y+height+14, x-14:x+width+14] = np.pad(src, ((14, 14), (14, 14), (0, 0)), mode="edge")
    assert set(tiles) == set(REGIONS)
    png(folder/"T_03_Tinta.png", color)
    png(folder/"T_03_Rilievo.png", normal)


def dress(mesh, panels, folder):
    """UV0 lungo i ferri. Davanti, dietro e maniche hanno tre disegni di treccia distinti."""
    coords = np.array([v.co[:] for v in mesh.vertices])*100
    lookup = {frozenset(f.vertices): f.index for f in mesh.polygons if f.loop_total == 4}
    chart, tiles = {}, {}
    for indices, columns, rows, rib, cyclic in panels:
        grid = coords[indices]
        label = region(rib, columns)
        tiles.setdefault(label, (grid, columns, rows, rib, cyclic))
        x, y, width, height = REGIONS[label]
        target = ("MI_Avorio" if label in ("vest", "ivory") else "MI_Risvolto" if label == "turn"
                  else "MI_Tela" if label == "cord" else "MI_Ocra")
        arc = np.r_[0, np.cumsum(norm(np.diff(grid, axis=0)).mean(axis=1))]
        arc /= arc[-1]
        count = len(indices[0])-int(not cyclic)
        for j in range(len(indices)-1):
            for i in range(count):
                quad = {}
                for row, col in ((j, i), (j, i+1), (j+1, i+1), (j+1, i)):
                    u, v = col/count, arc[row]
                    if label == "cross":
                        u, v = v, u
                    if label == "cord":
                        u *= columns/111
                    quad[indices[row][col % len(indices[0])]] = (x+width*u, y+height*v)
                face = lookup.get(frozenset(quad))
                if face is not None and mesh.materials[mesh.polygons[face].material_index].name == target:
                    chart[face] = quad
    uv = np.empty((len(mesh.loops), 2), dtype="f")
    # Denti, suole e altri usi del colore avorio restano a tinta unita.
    cache = {}
    for face in mesh.polygons:
        if face.index in chart:
            value = [chart[face.index][v] for v in face.vertices]
        else:
            key = face.material_index, face.loop_total
            if key not in cache:
                slot = mesh.materials[key[0]].name
                x = 64+128*(list(SWATCHES).index(slot) if slot in SWATCHES else 0)
                cache[key] = [(x+24*math.cos(math.tau*i/key[1]), 1984+24*math.sin(math.tau*i/key[1]))
                              for i in range(key[1])]
            value = cache[key]
        uv[face.loop_start:face.loop_start+face.loop_total] = value
    assert np.isfinite(uv).all() and uv.min() > 0 and uv.max() < SIZE
    layer = mesh.uv_layers.new(name="VoxShow", do_init=False)
    layer.uv.foreach_set("vector", (uv/SIZE).ravel())
    mesh.update()
    maps(folder, tiles)
