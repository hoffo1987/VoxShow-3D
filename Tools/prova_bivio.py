"""Controlli sulla pianta comune alla partita e alla visita, senza Unreal."""

from collections import defaultdict, deque
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import sys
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
        self.plan = plan
        self.pieces = house.build_layout(plan)
        self.assertEqual(fork.layout(plan), self.pieces)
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
        for i in range(8):
            room = self.rooms[f"stanza_{i+1}"]
            self.assertEqual(room["size"], (880, 900, 320))
            self.assertEqual(room["center"], (500 + i % 4 * 900, -1110 if i < 4 else 1110, 160))
        self.assertEqual(self.rooms["proiettore"]["size"], (600, 700, 320))
        for a, b in combinations(self.rooms.values(), 2):
            self.assertTrue(any(x1 <= y0 or y1 <= x0 for (x0, x1), (y0, y1) in zip(bounds(a), bounds(b))),
                            (a["id"], b["id"]))

    def test_cinema(self):
        booth = self.rooms["proiettore"]
        pit = self.rooms["cinema"]
        bx, by, _ = booth["center"]
        self.assertEqual(bounds(pit), [(bx-2830,bx+300), (by-1040,by+1040), (-836,0)])
        for dx, dy, z in ((-2720,0,-448), (-2350,0,-674), (-900,-945,-430),
                          (60,945,-198), (228,-297,-198)):
            self.assertTrue(inside((bx+dx,by+dy,z), pit))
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

    def test_gallery_ends(self):
        # Le imbotti di soglie.py terminano sul filo interno del muro da 20 cm.
        for room, side, w, h in (("ristoro",-1,280,260), ("proiettore",1,110,220)):
            doorway = self.doors[room]
            self.assertEqual(doorway["location"], (3710,side*460,0))
            self.assertEqual((doorway["width"],doorway["height"]), (w,h))

    def test_gallery_models(self):
        # Un nuovo modello senza blocco del preparatore o senza verifica di avvio
        # darebbe risultati diversi sulla macchina dell'autore e su una copia nuova.
        import re
        root = Path(__file__).resolve().parents[1]
        models = {p.stem for p in (root/"Modelli/Ali").glob("SM_*.py")}
        self.assertEqual(len(models),28)
        self.assertTrue({"SM_Convocazioni","SM_AngoloLettura","SM_Guardaroba","SM_Caffetteria",
                         "SM_Interfono","SM_Programma"} <= models)
        self.assertTrue({f"SM_StudioAla{j:02}" for j in range(1,9)} <= models)
        self.assertEqual(len({n for n in models if n.startswith(("SM_Cielo","SM_Volta"))}),8)
        for script in ("prepara_bivio.ps1","demo.ps1"):
            source = (root/"Tools"/script).read_text(encoding="utf-8-sig")
            named = set(re.findall(r"'(SM_\w+)'",source))
            self.assertFalse(models-named,script)
        dressing = (root/"Source/VoxShow/Private/Character/VoxWingDisplays.cpp").read_text(encoding="utf-8-sig")
        table=re.findall(r'"(SM_\w+)"',dressing.split("};",1)[0])
        self.assertEqual(set(table),models)
        self.assertEqual(len(table),len(models))

    def test_entry(self):
        entry, back = self.plan["foyer"]["entry_x"], self.plan["foyer"]["door_x"]
        self.assertEqual(bounds(self.rooms["foyer"])[0][0], entry)
        walls = [p for p in self.boxes if p["material"]=="wall"]
        for x in range(entry+46, self.plan["spawn"]["x"], 4):
            for y in (-83,0,83):
                for z in (5,95,190):
                    self.assertFalse(any(inside((x,y,z), w) for w in walls))
                    self.assertTrue(inside((x,y,z),self.rooms["foyer"]))
        self.assertTrue(any(inside((back-10,0,241),w) for w in walls))
        self.assertTrue(any(inside((entry-10,0,121),w) for w in walls))

    def test_party_arrival(self):
        # La griglia di AVoxGameMode parte davanti al sensore e va verso il bivio.
        # Tutti i nove posti devono essere liberi, incluso quello di rientro.
        starts = [p for p in self.pieces if p["type"] == "spawn"]
        self.assertEqual(len(starts), 1)
        x, y, z = starts[0]["location"]
        self.assertEqual((x, y, z), (-935, 0, 100))
        positions = [(x+row, y+side) for row in (0,90,180) for side in (0,-90,90)]
        radius, half_height = 34, 88
        for (u, v), (a, b) in combinations(positions, 2):
            self.assertGreater((u-a)**2 + (v-b)**2, (2*radius)**2)
        # Ingombri cautelativi del portone, dei due vasi, del salotto, del tavolo e del banco.
        furniture = [(-1140, 0, 20, 111), (-962, 244, 30, 30), (-499, -261, 38, 38),
                     (-677, -265, 150, 60), (-642, -171, 30, 30), (-652, 197, 98, 37)]
        obstacles = [(*box["center"][:2], box["size"][0]/2, box["size"][1]/2)
                     for box in self.boxes if bounds(box)[2][0] < z+half_height
                     and bounds(box)[2][1] > z-half_height]
        for u, v in positions:
            self.assertGreater(u-self.plan["foyer"]["door_x"], 189)
            for d in (-1, 1):
                self.assertTrue(inside((u, v, z+d*half_height), self.rooms["foyer"]))
            for a, b, dx, dy in obstacles + furniture:
                gap = max(abs(u-a)-dx, 0)**2 + max(abs(v-b)-dy, 0)**2
                self.assertGreater(gap, radius**2, ((u, v), (a, b)))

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

    def test_island_materials(self):
        import numpy as np
        import finiture_ali as finish
        for blue in (False,True):
            surface = finish.island(blue,604,314)
            tint, normal, rough = finish.maps(surface)
            self.assertEqual(tint.shape,(314,604,3))
            self.assertEqual(tint[157,302,0]>tint[157,302,1],not blue)
            self.assertGreater(float(normal[:,:,:2].std()),1)
            self.assertGreater(float(rough.std()),2)
            again = finish.maps(finish.island(blue,604,314))
            for a,b in zip((tint,normal,rough),again):
                np.testing.assert_array_equal(a,b)

    def test_oak(self):
        import numpy as np
        import finiture_ali as finish
        oak,normal,rough = finish.maps(finish.oak(512))
        boards = oak[:,:,0].reshape(16,-1)
        self.assertGreater(np.std(boards.mean(axis=1)),4.)
        self.assertLess(float(np.corrcoef(boards)[0,1]),.6)
        self.assertGreater(float(normal[:,:,0].std()),1)
        self.assertGreater(float(rough.std()),3)

    def test_display_cases(self):
        import re
        root=Path(__file__).resolve().parents[1]
        wing=root/"Source/VoxShow/Private/Character"
        props=(root/"Modelli/Ali/galleria.py").read_text(encoding="utf-8")
        exhibit_names=re.findall(r"from (\w+) import exhibit as",props)
        self.assertEqual(len(set(exhibit_names)),4)
        for label in exhibit_names:
            self.assertTrue((root/f"Modelli/Ali/{label}.py").is_file())
        demo=(root/"Tools/demo.ps1").read_text(encoding="utf-8-sig")
        check=(wing/"VoxWingCheck.cpp").read_text(encoding="utf-8")
        names=re.findall(r'\{TEXT\("([a-z0-9-]+)"\),\d,\{',check)
        self.assertEqual(len(set(names)),13)
        for key in names:
            self.assertIn('"'+key+'"',demo)

    def test_wall_felt(self):
        import numpy as np
        import finiture_ali as finish
        tint, normal, rough = finish.maps(finish.acoustic(480))
        holes = tint[:,:,0]<130
        self.assertTrue(.05<holes.mean()<.22)
        self.assertGreater(rough[holes].mean(),rough[~holes].mean()+22)
        np.testing.assert_allclose(np.linalg.norm(normal.astype(float)-128,axis=2),127,atol=1)

    def test_wing_materials(self):
        import numpy as np
        import finiture_ali as finish
        import re
        folder=Path(__file__).parent
        names={"Ristoro","Cabina","Feltro","Rovere","Frassino","Lacca","Anodizzato","Maglia","Lino"}
        for path in ("demo.ps1","prepara_bivio.ps1","genera_bivio.py"):
            script=(folder/path).read_text(encoding="utf-8-sig")
            self.assertTrue(names <= set(re.findall(r"""['"](\w+)['"]""",script)),path)
        for key in ("Frassino","Maglia","Lino","Anodizzato","Lacca"):
            tint,normal,rough=finish.maps(finish.surface(key,512))
            self.assertGreater(float(normal[:,:,:2].std()),1,key)
            self.assertGreater(float(tint.std()),3,key)
            self.assertGreater(float(rough.std()),4,key)
            self.assertTrue(np.all(rough[:,:,1]==rough[:,:,0]))

    def test_carpet_designs(self):
        import numpy as np
        import finiture_ali as finish
        carpets=[finish.island(i,368,192,j)[0] for i in (0,1) for j in (0,1)]
        for a,b in combinations(carpets,2):
            self.assertGreater(np.abs(a-b).mean(),25)

    def test_lounge_finishes(self):
        import csv
        import re
        import finiture_ristoro as finish
        tools=Path(__file__).parent
        root=tools.parent
        source=root/"Source/VoxShow/Private/Character"
        table=(source/"VoxLoungeFinishes.inl").read_text(encoding="utf-8-sig")
        models={p.stem for p in (root/"Modelli/Ristoro").glob("SM_*.py")}
        self.assertEqual(len(models),19)
        assigned=set()
        found=set()
        for line in table.splitlines():
            if not line.startswith("VOX_TINT("):
                continue
            group,slot,family,*values=next(csv.reader([line[9:-1]],skipinitialspace=True))
            self.assertEqual(len(values),9,line)
            r,g,b,u,v,rough,metal,specular,glow=(float(s.rstrip("f")) for s in values)
            self.assertTrue(min(r,g,b,glow)>=0 and min(u,v)>0,line)
            self.assertTrue(all(0<=a<=1 for a in (rough,metal,specular)),line)
            for name in group.split("|"):
                self.assertIn(name,models|{"*"})
                self.assertNotIn((name,slot),assigned)
                assigned.add((name,slot))
            found.add(family)
        self.assertEqual(found,set(finish.BUILDERS))
        for filename in ("demo.ps1","prepara_bivio.ps1","genera_ristoro.py"):
            script=(tools/filename).read_text(encoding="utf-8-sig")
            self.assertTrue(found<=set(re.findall(r"""['"](\w+)['"]""",script)),filename)

    def test_printed_paper(self):
        import numpy as np
        import finiture_ristoro as finish
        for stock in (False,True):
            ink,normal,rough=finish.maps(finish.labels(stock))
            self.assertEqual(ink.shape,(1024,1024,3))
            self.assertTrue(np.all(rough[:,:,0]==rough[:,:,1]))
            tiles=set()
            for i in range(16 if stock else 8):
                y,x=divmod(i,4)
                row,col=slice(256*y+54,256*y+202),slice(256*x+12,256*x+244)
                self.assertGreater(float(normal[row,col,0].std()),1)
                self.assertGreater(float(rough[row,col,0].std()),10)
                tiles.add(ink[row,col].tobytes())
            self.assertEqual(len(tiles),16 if stock else 8)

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
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout))
