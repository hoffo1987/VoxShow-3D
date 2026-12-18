"""Campioni fisici del divano. Un rapporto da 56 cm e un telo intero ripiegato sul bracciolo."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from numpy import cos, exp, pi, sin

sys.path.insert(0, str(Path(__file__).parent / "Personaggi"))
from superfici import field, write


REPEAT_CM = 56.


def chenille(folder):
    """Ciniglia a pelo corto. Le file di ciuffi si inclinano seguendo il filo di legatura."""
    u, v, noise = field(2048, 2048, 4401)
    warp = 2*pi*(416*u+.077*noise(63, 24)+.041*noise(296, 132))
    weft = 2*pi*(372*v+.091*noise(22, 73)+.038*noise(81, 326))
    twill = sin(.5*warp+.5*weft)
    loops = .37*cos(warp+.54*twill)+.49*cos(weft-.58*twill)+.18*twill
    grain = noise(1872, 1920)
    slub = noise(548, 136)+.46*noise(37, 326)
    nap = .64*noise(14, 14)+.32*noise(42, 63)+.28*noise(164, 112)
    lint = np.maximum(0, noise(618, 952)-1.9)
    yarn = .133*loops+.087*grain+.083*slub+.069*nap+.058*noise(6,5)
    tone = np.clip(1+yarn, .39, 1.7)
    rgb = [c*tone**p+.048*lint for c,p in ((.462,.91),(.101,1.27),(.032,1.32))]
    height = .224*loops+.123*grain+.111*slub+.077*nap+.23*lint
    rough = .51+.12*grain+.063*loops-.084*nap
    write(folder, "Ciniglia", rgb, height, rough)


def blanket(folder):
    """La spina alterna due passi sopra e due sotto. Le liste attraversano anche i risvolti."""
    u, v, noise = field(1024, 2048, 4402)
    a = u*192+.067*noise(53,24)
    b = v*404+.053*noise(16,123)
    direction = np.where((a//12)%2 < 1, 1, -1)
    crossing = .5+.48*np.tanh(3.2*sin(.5*pi*(a*direction-b)))
    warp = cos(2*pi*a)+.28*cos(2*pi*(a*2+.24*b))
    weft = cos(2*pi*b)+.28*cos(2*pi*(b*2-.25*a))
    yarn = crossing*warp+(1-crossing)*weft
    grain = noise(955, 1884)
    fuzz = .56*noise(51, 538)+.41*noise(306, 75)+.79*grain
    colors = np.array([(.865,.735,.522), (.032,.141,.138), (.541,.113,.039),
                       (.818,.376,.071), (.16,.307,.27), (.524,.348,.188)], dtype='f')

    def stripe(t, bands):
        k = np.zeros_like(t, dtype=np.uint8)
        for center, half, hue in bands:
            k[abs(t-center) < half] = hue
        return colors[k]

    lengthwise = stripe(np.minimum(a, 192-a), [
        (2,1.5,1),(6,1,3),(18,7,1),(18,1,0),(29,1,2),(34,1,1),
        (51,3,5),(51,1.5,0),(66,1,3),(84,6,4),(84,4,1),(94,1,2)])
    crosswise = stripe(b, [
        (8,6,4),(21,1,1),(31,3,3),(81,12,1),(81,1,0),(103,2,2),(142,2,3),
        (153,4,5),(200,12,4),(200,8,1),(200,1,3),(225,2,1),(250,1,3),
        (266,4,2),(280,1,1),(289,2,1),(327,16,2),(327,1,3),
        (353,2,1),(362,1,3),(379,10,1),(379,1,0),(395,1,2),(402,1,5)])
    shade = np.clip(.93+.19*yarn+.119*fuzz+.038*noise(47,73), .38, 1.44)
    rgb = [(lengthwise[:,:,i]*crossing+crosswise[:,:,i]*(1-crossing))*shade for i in range(3)]
    height = .41*yarn+.148*fuzz+.083*sin(.5*pi*(a*direction-b))
    write(folder, "Plaid", rgb, height, .5+.12*grain-.075*yarn, wrap=False)


def generate(folder, include_blanket=False):
    # Le due esportazioni FBX possono procedere in parallelo. Pubblicare
    # i campioni comuni solo dopo la chiusura del corrispondente PNG.
    with TemporaryDirectory(dir=folder) as temp:
        dest = Path(temp)
        chenille(dest)
        if include_blanket:
            blanket(dest)
        for path in dest.glob("*.png"):
            os.replace(path, folder/path.name)
