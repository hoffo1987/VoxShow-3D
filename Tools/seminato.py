"""Impasto del foyer, tre mappe raccordabili da 120 cm. Solo libreria standard."""
import math
import random
import struct
import zlib


def png(path, size, rgb):
    def chunk(tag, data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    scan = b"".join(b"\0"+rgb[x:x+size*3] for x in range(0,len(rgb),size*3))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,2,0,0,0))
                     + chunk(b"IDAT",zlib.compress(scan,3)) + chunk(b"IEND",b""))


def generate(folder, size=1024, span=1):
    """span misura il lato in moduli da 120 cm, mantenendo la pezzatura."""
    rng = random.Random(3601)
    count = size*size
    albedo = bytearray(count*3)
    rough = bytearray(count*3)
    height = bytearray(count)
    # Il legante è caldo e appena nuvolato. Le pietre sono levigate a filo.
    waves = [math.sin(math.tau*i/size) for i in range(size)]
    for y in range(size):
        for x in range(size):
            i = y*size+x
            n = rng.randrange(-8,9)
            noise = n+round(4*waves[(x*4+2*y)%size]+3*waves[(9*y-5*x)%size]+
                            3*waves[(x-y)%size]+2*waves[(2*x+3*y)%size])
            albedo[3*i:3*i+3] = bytes((218+noise,201+noise,174+noise))
            rough[3*i:3*i+3] = bytes([139+n])*3
            height[i] = 126 + n//4

    # Fratture sfaccettate a tre granulometrie, colorate in massa. Posa
    # periodica anche sui bordi, con la stessa scheggia nelle tre mappe.
    palette = [(252,239,209),(189,161,122),(121,91,72),(81,106,103),(158,92,62),
               (240,210,165),(239,226,194),(230,180,112),(180,154,139),(110,95,81)]
    for number, lo, hi in ((780,8,19),(4400,3,8.5),(22000,.9,3.)):
        for _ in range(number*span**2):
            x0,y0 = rng.randrange(size),rng.randrange(size)
            r = rng.uniform(lo,hi)*size/(1024*span)
            stretch = rng.uniform(.38,.93)
            a = rng.random()*math.tau
            c,s = math.cos(a),math.sin(a)
            sides = rng.randrange(4,9)
            poly = []
            for j in range(sides):
                t = (j+rng.uniform(-.24,.24))*math.tau/sides
                u,v = math.cos(t)*r*rng.uniform(.64,1.),math.sin(t)*r*stretch
                poly.append((x0+u*c-v*s,y0+u*s+v*c))
            tone = rng.choice(palette)
            polish = rng.randrange(70,129)
            h = rng.randrange(128,136)
            for y in range(math.ceil(y0-r), math.floor(y0+r)+1):
                cuts = [p+(y-q)*(u-p)/(v-q) for (p,q),(u,v) in zip(poly,poly[1:]+poly[:1])
                        if (q<=y<v or v<=y<q)]
                cuts.sort()
                for left,right in zip(cuts[::2],cuts[1::2]):
                    for x in range(math.ceil(left),math.ceil(right)):
                        i = (y%size)*size + x%size
                        n = rng.randrange(-6,4)
                        edge = min(x-left,right-x)<.85
                        albedo[3*i:3*i+3] = bytes(k+n-(11 if edge else 0) for k in tone)
                        rough[3*i:3*i+3] = bytes([polish+n+(23 if edge else 0)])*3
                        height[i] = (120 if edge else h) + n//4
    normal = bytearray(count*3)
    for i,z in enumerate(height):
        x=i%size
        dx = height[i-1 if x else i+size-1]-height[i+1 if x<size-1 else i-size+1]
        dy = height[i-size]-height[(i+size)%count]
        # Convenzione DirectX per la normale tangente in Unreal.
        normal[3*i:3*i+3] = bytes((128+dx*2,128+dy*2,round(math.sqrt(127**2-4*(dx*dx+dy*dy)))+128))
    folder.mkdir(exist_ok=True,parents=True)
    for label, pixels in (("Tinta",albedo),("Rilievo",normal),("Ruvido",rough)):
        png(folder/f"T_Graniglia_{label}.png",size,pixels)
