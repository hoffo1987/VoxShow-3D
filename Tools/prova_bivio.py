"""Controlli geometrici del prototipo 036, anche senza Unreal."""

from collections import defaultdict, deque
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zlib

import genera_bivio as fork
import genera_mappa as house
import seminato


def bounds(item):
    return [(x - s/2, x + s/2) for x, s in zip(item["center"], item["size"])]


def inside(p, box):
    return all(a < v < b for v, (a, b) in zip(p, bounds(box)))


class TestFork(unittest.TestCase):
    def setUp(self):
        plan = house.load_plan()
        previous = house.build_layout(plan)
        self.pieces = fork.layout(plan)
        self.assertEqual(house.build_layout(plan), previous)
        self.rooms = {p["id"]: p for p in self.pieces if p["type"] == "room"}
        self.doors = {p["room"]: p for p in self.pieces if p["type"] == "door"}
        self.boxes = [p for p in self.pieces if p["type"] == "box"]

    def test_connections(self):
        self.assertEqual(len(self.rooms), 14)
        self.assertEqual(len(self.doors), 13)
        links = defaultdict(set)
        for door in self.doors.values():
            a, b = door["space_a"], door["space_b"]
            self.assertFalse(door["label"])
            links[a].add(b)
            links[b].add(a)
        self.assertEqual(links["foyer"], {"corridoio_sx", "corridoio_dx"})
        for lane, start, end in (("corridoio_sx", 1, "ristoro"), ("corridoio_dx", 5, "proiettore")):
            self.assertEqual(links[lane], {"foyer", end} | {f"stanza_{start+i}" for i in range(4)})
        self.assertEqual(self.rooms["stanza_1"]["size"], (880, 900, 320))
        self.assertEqual(self.rooms["proiettore"]["size"], (600, 700, 320))
        for a, b in combinations(self.rooms.values(), 2):
            self.assertTrue(any(x1 <= y0 or y1 <= x0 for (x0, x1), (y0, y1) in zip(bounds(a), bounds(b))),
                            (a["id"], b["id"]))

    def test_cinema(self):
        booth = self.rooms["proiettore"]
        pit = self.rooms["cinema"]
        self.assertEqual(bounds(pit)[:2], bounds(booth)[:2])
        self.assertEqual(bounds(pit)[2], (-360, 0))
        self.assertEqual(pit["reverb"], "cinema")
        stairs = self.doors["cinema"]
        self.assertFalse(stairs["has_leaf"])
        self.assertEqual((stairs["space_a"], stairs["space_b"]), ("proiettore", "cinema"))
        x, y, z = stairs["location"]
        self.assertEqual(z+stairs["height"]/2, 0)
        self.assertTrue(inside((x, y+95, 72), booth))
        self.assertTrue(inside((x, y-95, -72), pit))

    def test_thresholds(self):
        windows = {p["room"]: p for p in self.pieces if p["type"] == "window"}
        self.assertEqual(len(windows), 8)
        for i in range(8):
            key = f"stanza_{i+1}"
            door = self.doors[key]
            self.assertEqual((door["width"], door["height"]), (110, 220))
            self.assertTrue(door["model"])
            x, y, _ = door["location"]
            self.assertEqual(x, 500 + i % 4 * 900)
            self.assertEqual(y, -650 if i < 4 else 650)
            self.assertEqual(door["yaw"], 270 if i < 4 else 90)
            self.assertEqual(windows[key]["location"], (x+213, y, 117))
            self.assertEqual(windows[key]["yaw"], 180 if i < 4 else 0)

    def test_entry(self):
        self.assertEqual(bounds(self.rooms["foyer"])[0][0], fork.ENTRY)
        walls = [p for p in self.boxes if p["material"]=="wall"]
        for x in range(fork.ENTRY+46, fork.SPAWN, 4):
            for y in (-83,0,83):
                for z in (5,95,190):
                    self.assertFalse(any(inside((x,y,z), w) for w in walls))
                    self.assertTrue(inside((x,y,z),self.rooms["foyer"]))
        self.assertTrue(any(inside((fork.BACK-10,0,241),w) for w in walls))
        self.assertTrue(any(inside((fork.ENTRY-10,0,121),w) for w in walls))

    def test_sight(self):
        starts = [p for p in self.pieces if p["type"] == "spawn"]
        self.assertEqual(len(starts), 1)
        self.assertEqual(starts[0]["yaw"], 0)
        x, y, _ = starts[0]["location"]
        self.assertTrue(inside((x, y, 162), self.rooms["foyer"]))
        walls = [p for p in self.boxes if p["material"] == "wall" and bounds(p)[0][0] <= 0]
        for target in (-425, -339, -133, 133, 339, 425):
            for i in range(1, 200):
                t = i/200
                eye = x*(1-t), y*(1-t) + target*t, 162
                self.assertFalse(any(inside(eye, wall) for wall in walls), (target, eye))

    def test_envelope(self):
        # Segmentazione esatta sugli estremi delle scatole. Una fuga verso
        # l'esterno è rilevabile anche se è più stretta di un centimetro.
        for z in (1, 118, 162, 221, 240, 267, 319):
            walls = [bounds(b) for b in self.boxes if b["material"] in ("wall", "glass")
                     and bounds(b)[2][0] < z < bounds(b)[2][1]]
            panels = {m: [bounds(b) for b in self.boxes if b["material"] == m]
                      for m in ("floor", "ceiling")}

            def cuts(axis):
                return sorted({v for b in self.boxes for v in bounds(b)[axis]})

            xs, ys = cuts(0), cuts(1)
            blocked = {(i, j) for ((a, b), (c, d), _) in walls
                       for i in range(xs.index(a), xs.index(b)) for j in range(ys.index(c), ys.index(d))}
            def index(values, where):
                return max(i for i, v in enumerate(values) if v <= where)
            todo = deque((index(xs, room["center"][0]), index(ys, room["center"][1]))
                         for room in self.rooms.values())
            seen = set()
            while todo:
                i, j = todo.popleft()
                if (i, j) in blocked or (i, j) in seen:
                    continue
                seen.add((i, j))
                self.assertTrue(0 <= i < len(xs)-1 and 0 <= j < len(ys)-1, (i, j, z))
                x, y = (xs[i]+xs[i+1])/2, (ys[j]+ys[j+1])/2
                for m, slabs in panels.items():
                    self.assertEqual(sum(a < x < b and c < y < d for ((a, b), (c, d), _) in slabs),
                                     1, (m, x, y, z))
                todo.extend(((i+1,j), (i-1,j), (i,j+1), (i,j-1)))


class TestStone(unittest.TestCase):
    def test_surface_maps(self):
        import finiture_ingresso as finish
        import numpy as np
        labels = []
        for label, color, normal, rough in finish.maps(256):
            labels.append(label)
            for layer in (color, normal, rough):
                self.assertEqual(layer.shape, (256,256,3))
                self.assertEqual(layer.dtype,np.uint8)
                self.assertGreater(layer[:,:,0].std(),1.)
            self.assertTrue(np.array_equal(rough[:,:,0],rough[:,:,2]))
            xyz = (normal.astype(np.float32)-128)/127
            self.assertTrue((xyz[:,:,2] > 0).all())
            self.assertLess(float(np.max(np.abs(np.linalg.norm(xyz,axis=2)-1))),.008)
        self.assertEqual(labels,["Radica","Brunito","Opalina","Saia","Rosso","Onice","Verde"])

    def test_slab(self):
        import finiture_ingresso as finish
        sizes = {name: image.shape for name,image,_,_ in finish.maps(64,slab=128)}
        self.assertEqual(sizes.pop("Verde"),(128,128,3))
        self.assertEqual(set(sizes.values()),{(64,64,3)})

    def test_inlay_has_independent_stones(self):
        import finiture_ingresso as finish
        import numpy as np
        layers = [maps for name, *maps in finish.maps(192)
                  if name in {"Verde","Rosso","Onice"}]
        # La stessa grana ritinta avrebbe una correlazione quasi unitaria.
        for channel in zip(*layers):
            corr = np.corrcoef([im[:,:,0].ravel() for im in channel])
            self.assertLess(float(np.max(np.abs(corr-np.eye(3)))),.25)

    def test_surface_seed(self):
        import finiture_ingresso as finish
        def hashes():
            return [[zlib.crc32(layer.tobytes()) for layer in channels]
                    for _, *channels in finish.maps(64)]
        self.assertEqual(hashes(),hashes())

    def test_texture_set(self):
        size = 96
        with TemporaryDirectory() as output:
            path = Path(output)
            seminato.generate(path, size)
            maps = {}
            for name in ("Tinta", "Rilievo", "Ruvido"):
                image = (path / f"T_Graniglia_{name}.png").read_bytes()
                self.assertEqual(image[16:24], size.to_bytes(4, "big")*2)
                self.assertEqual(image[37:41], b"IDAT")
                data = zlib.decompress(image[41:41+int.from_bytes(image[33:37], "big")])
                stride = 3*size+1
                self.assertEqual(len(data), stride*size)
                self.assertEqual(data[::stride], bytes(size))
                maps[name] = b"".join(data[i+1:i+stride] for i in range(0, len(data), stride))
            self.assertGreater(len(set(maps["Tinta"])), 64)
            normal = maps["Rilievo"]
            self.assertLess(min(normal[::3]), 128)
            self.assertGreater(max(normal[1::3]), 128)
            self.assertGreater(min(normal[2::3]), 200)
            polish = maps["Ruvido"]
            self.assertEqual(polish[::3], polish[1::3])
            self.assertEqual(polish[::3], polish[2::3])
            self.assertGreater(max(polish)-min(polish), 50)


if __name__ == "__main__":
    unittest.main()
