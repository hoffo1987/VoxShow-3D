"""Superfici continue del legno e del tessuto, riproducibili nel processo Blender di esportazione."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from tessuto import png, srgb


def generate(folder):
    # Le frequenze intere e le derivate circolari conservano il raccordo fra le copie.
    rng = np.random.default_rng(1321)
    n = 1024
    y, x = np.indices((n, n), dtype=np.float32) * (2*np.pi/n)
    sin, cos = np.sin, np.cos

    def noise(h, w):
        # Valori smussati fra campioni periodici. Frequenze diverse lungo trama e ordito.
        field = rng.standard_normal((h, w), dtype=np.float32)
        for axis, count in enumerate((h, w)):
            f = np.arange(n, dtype=np.float32)*count/n
            k = f.astype(int)
            t = (f-k).astype(np.float32)
            t = (t*t*(3-2*t)).reshape((-1, 1) if axis == 0 else (1, -1))
            field = (1-t)*field.take(k, axis=axis) + t*field.take((k+1)%count, axis=axis)
        return field

    def save(name, value, height, warmth):
        shade = 1-value
        tint = np.stack((value, value-warmth*shade, value-1.6*warmth*shade), axis=-1)
        png(folder / (name+"_Tinta.png"), srgb(tint))
        # Normale tangente DirectX. Le coordinate dei PNG scritti da Blender partono in basso.
        u = (np.roll(height, 1, 1)-np.roll(height, -1, 1))*.5
        v = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*.5
        unit = np.stack((u, v, np.ones_like(v)), axis=-1) / np.sqrt(1+u*u+v*v)[:, :, None]
        png(folder / (name+"_Rilievo.png"), np.rint(127.5+127.5*unit).astype('u1'))

    # Rovere oliato. Gli anelli deviano sui nodi, con pori allungati e raggi midollari corti.
    warp = .046*sin(x+sin(2*y)) + .014*sin(3*x-5*y) + .008*noise(13, 4)
    for cx, cy in ((1.24, 2.03), (4.72, 4.65)):
        warp += .16*sin(y-cy)*np.exp(2.4*(cos(x-cx)-1)+10*(cos(y-cy)-1))
    v = y + warp + .002*noise(124, 9)
    phase = 32*v + 2.9*sin(7*v+x) + .84*sin(13*v)
    ring = (.5+.5*cos(phase))**6
    pores = noise(350, 50)
    grain = .04*noise(80, 5) + .024*pores + .023*noise(450, 180)
    shade = .777 + grain + .05*sin(phase) - .16*ring + .042*noise(7, 3)
    save("T_Vena", shade, -.12*ring+.028*pores+.35*grain, .24)

    # La chenille è più larga sulle creste dei fili. Su un quadrato di 24 cm si incrociano 144 fili.
    a = 144*x+.27*noise(6, 90)+.12*sin(16*y)
    b = 144*y+.27*noise(90, 6)+.12*sin(13*x)
    over = cos(.5*a)*cos(.5*b)
    weave = np.maximum(cos(a)+over, cos(b)-over)
    flecks = noise(900, 900)
    slub = .036*noise(9, 144)+.036*noise(144, 9)+.032*noise(24, 24)
    save("T_Fibra", .727+.105*weave+.084*flecks+slub, .24*weave+.12*flecks+slub, .04)
