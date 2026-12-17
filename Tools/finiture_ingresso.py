"""Finiture del 036. Generazione periodica in coordinate UV, senza foto esterne.

Richiede NumPy nel Python di sistema. La normale è in spazio tangente DirectX.
Tutte le grandezze fisiche di campionamento sono espresse in metri.
"""
import math
from pathlib import Path

import numpy as np
from seminato import png


def surfaces(size=1024, slab=None):
    rng = np.random.default_rng(3602)
    u = np.arange(size,dtype=np.float32)[None,:]/size
    v = u.T
    tau = math.tau

    def grain(nx,ny):
        """Rumore continuo raccordato anche nella derivata al bordo della piastrella."""
        g = rng.standard_normal((ny,nx),dtype=np.float32)
        def weights(t):
            index = t.astype(np.int32)
            f = t-index.astype(np.float32)
            return index, f*f*(3-2*f)
        x,s = weights(u*nx)
        y,t = weights(v*ny)
        a,b = (x+1)%nx,(y+1)%ny
        return (1-t)*(g[y,x]*(1-s)+g[y,a]*s)+t*(g[b,x]*(1-s)+g[b,a]*s)

    def fibre():
        return rng.standard_normal((v.shape[0],u.shape[1]),dtype=np.float32)

    def tint(color, tone, warmth=0.):
        return np.stack([c*tone+w*warmth for c,w in zip(color,(1.,.28,-.48))],-1)

    # Una tavola da 110 x 45 cm. Le fibre seguono il taglio longitudinale.
    # Anelli tardivi più scuri, onde attorno ai nodi e pori ellittici.
    bend = .012*grain(3,3)+.003*grain(8,9)+.00092*grain(11,47)
    burl = np.zeros_like(bend)
    for x,y,a,b in ((.22,.71,.31,.139),(.74,.37,.19,.078),(.54,.09,.08,.026)):
        p,q = ((u-x+.5)%1-.5)/a,((v-y+.5)%1-.5)/b
        r = p*p+q*q
        bend -= .66*b*q*np.exp(-r)
        burl += np.exp(-14*r)*(.8+.2*np.sin(29*r))
    ring = tau*(32*(v+bend)+.33*grain(2,8)+.22*grain(3,16))
    late = (.5+.5*np.sin(ring))**6
    pores = np.maximum(0,grain(181,480)-1.11)
    grainline = np.sin(tau*167*(v+bend)+grain(6,54))
    value = (1+.051*grain(4,11)+.038*grain(11,87)+.037*grainline-.17*late
             -.117*pores-.24*burl+.014*fibre())
    yield "Radica",tint((218,194,163),value,10*grain(4,13)), .19*grainline-.44*late-1.42*pores, 127+12*late+25*pores+5*fibre()

    # Rigature da spazzolatura fine intervallate da lievi passaggi di lucidatura.
    brush = .8*grain(10,472)+.36*grain(18,246)+.48*grain(2,384)
    patina = grain(9,8)*.68+grain(41,36)*.32
    scratches = np.maximum(0,grain(34,512)-1.84)
    value = 1+.046*brush+.025*patina-.13*scratches+.011*fibre()
    yield "Brunito",tint((235,228,210),value,3*patina), .33*brush-.57*scratches, 125+23*brush+9*patina+27*scratches

    # Opalina colorata nella massa. Ogni lastra usa tutta l'altezza UV,
    # mentre l'ondulazione più grande appartiene alla sezione della mesh.
    bloom = grain(4,3)*.035+grain(11,9)*.026+grain(42,35)*.013
    wire = np.sin(tau*63*u+.26*grain(9,3))
    frost = grain(222,221)
    tone = .88+.10*np.cos(tau*(v-.37))+bloom+.027*wire+.018*frost
    yield "Opalina",tint((208,239,244),tone,8*bloom), .12*frost+.054*fibre()+.41*wire, 130+13*frost+21*bloom-11*wire

    # Tessitura a spina, passo di 1,25 mm su una pezza da 16 cm.
    # L'ordito si alza e si abbassa al passaggio della trama.
    x,y = 128*u,128*v
    warp = (.5+.5*np.cos(tau*x))**.61
    weft = (.5+.5*np.cos(tau*y))**.61
    zig = np.abs((x+4)%8-4)
    over = (.5+.5*np.cos((zig+y)*tau/4))
    lint = .17*grain(198,180)+.12*fibre()
    tuft = warp*over+weft*(1-over)+lint
    weave = .91+.16*tuft+.043*grain(4,21)+.026*grain(30,19)
    yield "Saia",tint((230,222,215),weave), 1.15*tuft, 135-19*tuft+5*fibre()

    # Tre tagli di pietra indipendenti. La venatura è periodica anche quando
    # attraversa il bordo della mappa. La levigatura lascia il rilievo minimo.
    def clouds():
        return (grain(4,4)+.48*grain(9,8)+.22*grain(17,21)+
                .11*grain(39,44)+.058*grain(83,97)+.025*grain(185,221))

    def seam(layer, width):
        return np.exp(-np.square(layer/width))

    # Rosso di Verona. Noduli chiari nella matrice più scura, sottili
    # discontinuità trasverse e una lucidatura più satinata del verde.
    rock = clouds()
    sediment = .061*rock+.011*grain(19,22)+.003*grain(53,61)
    bedding = np.sin(tau*(u+4*v+sediment))
    line = np.sin(tau*(2*u-3*v+.8*sediment+.034*grain(10,9)))
    hair = seam(line,.048)*np.clip(.49+.38*rock,0,1)
    nodule = np.tanh(grain(29,48)+.37*grain(80,113)+.14*grain(160,207))
    iron = .56*rock+.58*nodule+.24*bedding+.12*grain(97,101)
    cream = (.32*seam(bedding,.12)+.15*seam(bedding,.38))*np.clip(1.-.55*rock,.13,1)+.57*hair
    red = tint((187,86,57),1+.098*iron+.025*fibre(),-4*iron)
    red += cream[...,None]*np.array([34,48,38],np.float32)
    yield "Rosso",red,.24*nodule+.24*cream+.046*fibre(),128+10*iron-24*cream+6*fibre()

    # Onice miele tagliato nel senso del nastro. Le coste sono strette
    # e parallele, con spessore variabile. Nei filetti la pietra è avorio.
    fog = clouds()
    band = tau*(v*5+.10*grain(3,5)+.058*fog+.012*grain(18,27))
    edge = seam(np.cos(band),.14)
    milk = .56*np.sin(band)+.27*np.cos(2.07*np.sin(band)+band)+.34*fog
    calcite = tint((227,211,183),.965+.084*milk+.068*edge+.012*fibre(),-6*milk)
    yield "Onice",calcite,.21*edge+.12*milk+.032*fibre(),126-15*edge+12*milk+4*fibre()

    # Un taglio unico di 672 × 312 cm copre l'intero campo. Il reticolo
    # nasce dai contorni delle inclusioni, senza fasce parallele equidistanti.
    # Il centro delle UV del pavimento cade all'origine, anche sui raccordi.
    side = slab or size
    u = np.arange(side,dtype=np.float32)[None,:]/side
    v = u.T
    cloud = grain(12,6)+.48*grain(23,11)+.21*grain(48,22)+.09*grain(102,51)
    bed = grain(32,16)+.56*grain(78,36)+.31*grain(162,74)
    fault = .20*cloud+.041*bed+.01*grain(219,102)
    split = grain(8,5)+fault+.021*grain(75,34)
    line = grain(19,8)-.57*fault+.045*grain(43,27)
    habit = np.clip(.46+.44*grain(9,4)+.19*bed,0,1)
    quartz = ((.71*seam(split,.029)+.22*seam(split,.095))*(.28+habit)
              +.56*seam(line,.03)*(1-habit))
    glint = np.clip((grain(795,365)-1.34)*1.3,0,1)
    dark = np.clip((grain(359,178)-1.12)*1.23,0,1)
    tone = 1+.067*cloud+.054*bed+.034*grain(428,209)+.029*fibre()-.32*dark
    mineral = quartz*.79+glint*.81
    rgb = tint((55,88,89),tone,3*bed)+mineral[...,None]*np.array([81,64,51],np.float32)
    yield "Verde",rgb, .13*bed+.62*glint-.22*quartz-.37*dark+.08*fibre(), 128+12*cloud+9*bed-28*mineral+6*fibre()


def maps(size=1024,slab=None):
    def byte(arr):
        return np.clip(np.rint(arr),0,255).astype(np.uint8)
    for label, color, height, rough in surfaces(size,slab):
        x = (np.roll(height,1,1)-np.roll(height,-1,1))*.31
        y = (np.roll(height,1,0)-np.roll(height,-1,0))*.31
        normal = np.stack((x,y,np.ones_like(x)),axis=-1)
        normal *= 127/np.linalg.norm(normal,axis=-1,keepdims=True)
        yield label,byte(color),byte(128+normal),byte(np.repeat(rough[:,:,None],3,axis=2))


def generate(folder,size=1024):
    folder.mkdir(exist_ok=True,parents=True)
    for name,color,normal,rough in maps(size,slab=2*size):
        side = 2*size if name=="Verde" else size
        for suffix,pixels in (("Tinta",color),("Rilievo",normal),("Ruvido",rough)):
            if pixels.shape!=(side,side,3):
                raise ValueError(f"{name} {suffix}: dimensioni errate")
            png(folder/f"T_Foyer{name}_{suffix}.png",side,pixels.tobytes())


if __name__=="__main__":
    generate(Path(__file__).resolve().parents[1]/"Saved"/"Modelli")
