"""Materie della sala. Trame periodiche e foglie con UV orientate dal picciolo alla punta."""
from math import tau
from pathlib import Path

import numpy as np

from finiture_ali import maps, noise, write_map


def base(n, seed):
    rng = np.random.default_rng(seed)
    x = (np.arange(n, dtype=np.float32)[None, :]+.5)/n
    return rng, x, x.T, rng.standard_normal((n,n),dtype=np.float32)


def terrazzo():
    # Lastra da 160 cm, impasto calcareo, tre tagli di graniglia e scaglie di vetro.
    n=2048
    rng,x,y,grain=base(n,3710)
    stone=noise(rng,x,y,19,17)
    grit=noise(rng,x,y,553,621)
    cream=229+3.1*stone+4.35*grit+3.6*grain
    color=np.stack((cream,cream-9,cream-24),axis=-1)
    depth=.055*grain+.076*grit
    rough=132+5*grit+4*grain+3*stone
    chips=((112,91,74),(178,115,74),(95,122,114),(174,158,132),
           (208,167,122),(242,233,211),(253,247,229),(249,238,218))
    # Le scaglie tagliate dal bordo proseguono sulla faccia opposta.
    for count,lo,hi in ((1450,7,23),(6800,3,9),(21000,1,4)):
        for _ in range(count):
            r=rng.uniform(lo,hi)
            span=int(1.34*r)+1
            q=np.arange(-span,span+1)
            cx,cy=rng.integers(0,n,2)
            ax=rng.random()*tau
            u,v=q[:,None]/r,q[None,:]/r
            a=u*np.cos(ax)+v*np.sin(ax)
            b=(v*np.cos(ax)-u*np.sin(ax))*rng.uniform(1,2.4)
            # Poligoni smussati da tre a sette lati, ognuno con una frattura diversa.
            sides=rng.integers(3,8)
            angle=np.arctan2(a,b)
            limit=np.cos(np.pi/sides)/np.cos((angle+np.pi/sides)%(tau/sides)-np.pi/sides)
            delta=(limit+.083*np.sin(2*angle+ax)+.074*np.sin(3*angle)-np.hypot(a,b))*r
            ii,jj=np.where(delta>-.36)
            ids=(cy+q[ii])%n,(cx+q[jj])%n
            fade=np.clip(delta[ii,jj]+.36,0,1)
            tint=chips[rng.integers(len(chips))]
            fleck=grain[ids]*4+6*grit[ids]+rng.uniform(-8,8)
            color[ids]+=fade[:,None]*(tint+fleck[:,None]-color[ids])
            depth[ids]-=.19*(1-fade)+.037*fade
            rough[ids]-=rng.uniform(7,38)*fade
    return color,depth,rough


def velvet():
    # Velluto a coste sottili. La direzione del pelo cambia con la pressione della seduta.
    rng,x,y,grain=base(1024,3711)
    drift=noise(rng,x,y,8,7)
    thread=noise(rng,x,y,305,23)
    wave=noise(rng,x,y,17,13)
    rib=(.5+.5*np.cos(tau*(96*x+.078*wave+.046*thread)))**3
    nap=np.tanh(.58*drift+.4*wave+.29*noise(rng,x,y,58,27))
    yarn=8*thread+11*grain
    value=229+10*nap+yarn-23*rib
    height=.121*grain+.1*thread-.29*rib
    rough=124+14*nap+9*thread+.63*yarn
    return np.stack((value+2,value,value-2*nap),axis=-1),height,rough


def wool():
    # Bouclé, con coppie di fili che si torcono in senso opposto.
    rng,x,y,grain=base(1024,3712)
    fuzz=noise(rng,x,y,257,248)
    warp=118*x+.14*noise(rng,x,y,63,38)+.031*grain
    row=157*y+.073*noise(rng,x,y,46,74)+.051*fuzz
    w=np.sin(tau*warp)
    a=np.cos(tau*(row+.27*w))
    b=np.cos(tau*(row-.28*w))
    stitch=np.maximum(a+.71*w,b-.71*w)
    nap=noise(rng,x,y,27,24)
    value=201+20*stitch+14*fuzz+14*grain+3.5*nap
    height=.33*stitch+.166*grain+.17*fuzz
    rough=137+12*stitch+16*grain+7*nap
    return np.stack((value+3,value,value-4),axis=-1),height,rough


def foliage():
    # Lo stesso campione segue la curvatura di entrambe le pagine di ogni foglia.
    rng,x,y,grain=base(1024,3713)
    v=1-y
    d=np.abs(x-.5)*2
    fine=noise(rng,x,y,57,51)
    t=v-d*.123-.021*np.sin(d*5.7)-.0037*fine+.013*np.sin(18*v)
    primary=np.exp(-((x-.5)/.009)**2)
    veins=(.5+.5*np.cos(tau*(t*16+.38*np.sin(t*9))))**19
    rib=.39*np.cos(tau*t*86)+.61*np.cos(tau*t*131)
    edge=np.clip((d-.81)*5.35,0,1)
    stripes=noise(rng,x,t,6,42)
    value=194+16*v+9*stripes+7*fine+4.3*grain+8*rib+22*veins+30*edge+69*primary
    tint=np.stack((value*(1+.11*stripes)+40*edge,value+10,value-13-24*edge),axis=-1)
    return tint,.75*veins+.19*rib+1.6*primary+.054*grain,129+12*fine+19*veins+11*stripes


def glaze():
    # Maiolica fatta a mano, con punti in cui l'ossido affiora nello smalto.
    rng,x,y,grain=base(1024,3714)
    glaze=noise(rng,x,y,17,83)
    tint=noise(rng,x,y,6,11)
    speck=np.maximum(0,noise(rng,x,y,266,233)-1.83)
    value=235+5.9*tint+7*glaze+2*grain-88*speck
    z=.32*glaze+.092*grain-.41*speck+.79*tint
    return np.stack((value-7,value,value-4),axis=-1),z,123+6*grain-5*glaze+17*speck


def boards():
    # Sedici tavole indipendenti in sezione tangenziale. Non si tagliano mai i bordi UV.
    rng=np.random.default_rng(37400)
    x=(np.arange(2048,dtype=np.float32)[None,:]+.5)/2048
    y=(np.arange(128,dtype=np.float32)[:,None]+.5)/128
    colors,heights,gloss=[],[],[]
    for i in range(16):
        warp=noise(rng,x,y,4,3)
        w=y+.062*warp+.008*noise(rng,x,y,12,8)
        r=(x-rng.uniform(.15,.85))*1.76
        eccentric=np.sqrt((w-rng.uniform(-.6,.6))**2+.61*r*r+.02)
        ring=(.5+.5*np.cos(tau*(12*eccentric+.07*warp)))**5
        grain=noise(rng,x,w,29,177)
        fibre=noise(rng,x,w,166,269)
        pores=np.maximum(0,-grain-.83)
        tint=14*grain+6*fibre+5*warp-15*ring+rng.normal(4,8)-13*pores
        if i%3==0:
            radius=np.hypot((x-rng.uniform(.14,.81))*9, y-rng.uniform(.17,.83))
            tint+=np.exp(-22*radius**2)*(11*np.sin(104*radius)-36)
        colors.append(np.stack((190+.68*tint,139+.79*tint,95+.83*tint),axis=-1))
        heights.append(.141*fibre+.089*grain-.35*pores-.22*ring)
        gloss.append(123+5*grain+18*pores+12*ring+6*warp)
    return tuple(np.concatenate(a) for a in (colors,heights,gloss))


def timber(dark):
    # Il noce ha fiammature più ampie e poro aperto. L'olmo segue il filo dei listelli.
    rng,x,y,grain=base(1024,3723+dark)
    drift=noise(rng,x,y,4,5)
    knot=noise(rng,x,y,3,7)
    w=y+.008*drift+.002*noise(rng,x,y,13,7)+(.047 if dark else .005)*knot
    vessels=noise(rng,x,w,24,227)
    waves=24*w+1.15*knot+.4*drift
    late=(.5+.5*np.cos(tau*waves))**6
    pin=noise(rng,x,w,115,485)
    pore=np.maximum(0,-pin-.81)
    gold=6*drift+3*knot+9*vessels+5*pin-16*late-14*pore
    value=234+gold+3*grain
    return (np.stack((value+2,value,value-3),axis=-1),
            .115*vessels-.28*pore-.19*late+.076*grain,125+12*vessels+15*pore+8*grain)


def metal():
    rng,x,y,grain=base(1024,3726)
    hair=noise(rng,x,y,34,901)
    draw=noise(rng,x,y,4,347)
    buff=noise(rng,x,y,14,9)
    value=233+5.25*hair+3.3*grain+6*draw+2*buff
    return np.stack((value,value,value+.7),axis=-1),.065*hair+.086*draw+.035*grain,128+9*hair+8*draw+6*buff


def fabric(kind):
    rng,x,y,grain=base(1024,3730+kind)
    fleck=noise(rng,x,y,212,182)
    scale=(76,68,32)[kind]
    u=x*scale+.057*fleck
    v=y*scale+.044*noise(rng,x,y,112,83)
    a=np.cos(tau*u)
    b=np.cos(tau*v)
    if kind==0:
        cross=np.cos(np.pi*(u+v))
        warp=(1+cross)*a+(1-cross)*b
        tone=218+11*fleck+12*grain+11*warp
        h=.24*warp+.165*grain
    elif kind==1:
        # Tela acustica dei diffusori con due fili screziati e un foro fra gli intrecci.
        opening=np.clip(.45-a-b,0,1)
        wire=np.cos(tau*2*(u-v))*np.abs(a-b)
        tone=221+8*grain+14*wire-94*opening
        h=.15*grain+.21*wire-.71*opening
    else:
        # Feltro: coppie sfalsate di fori con labbro in rilievo.
        d=np.hypot((u+.5*(np.floor(v)%2))%1-.5,v%1-.5)
        hole=np.clip((.198-d)*18,0,1)
        edge=np.exp(-((d-.246)/.045)**2)
        tone=226+7*fleck+10*grain-153*hole+10*edge
        h=.21*grain-1.42*hole+.25*edge
    return np.stack((tone,tone,tone-1),axis=-1),h,128+12*grain-10*h


def stone(kind):
    rng,x,y,grain=base(1024,3740+kind)
    drift=noise(rng,x,y,6,6)
    u=x+.064*drift+.015*noise(rng,x,y,15,12)
    v=y+.047*noise(rng,x,y,8,7)
    stratum=noise(rng,u,v,8,14)
    cloud=noise(rng,x,y,18,16)
    branch=noise(rng,x,y,87,104)
    edge=np.abs(stratum+.35*cloud+.087*branch)
    vein=np.exp(-33*edge**2)+1.4*np.exp(-290*edge**2)
    haze=3*drift+4*stratum+4*cloud+2*branch+3*grain
    tone=np.array(((214,198,174),(51,83,81),(176,78,48))[kind],np.float32)
    value=tone+haze[...,None]+vein[...,None]*(np.array((10,12,15)) if not kind else np.array((15,18,17)))
    return value,.029*grain+.046*cloud-.035*vein,126+5*grain+8*vein+4*branch


def enamel(kind):
    rng,x,y,grain=base(1024,3750+kind)
    waves=noise(rng,x,y,34,26)
    dust=noise(rng,x,y,186,172)
    # Lacca cotta, vetro soffiato con piccole inclusioni, vetro incamiciato a latte.
    if kind==1:
        bubble=np.maximum(0,noise(rng,x,y,271,286)-1.77)
        flute=noise(rng,x,y,54,4)
        value=243+4.4*flute+3*waves-16*bubble
        h=.088*flute+.061*waves+.24*bubble
    elif kind==2:
        value=248+2.9*waves+1.8*grain+2.35*dust
        h=.041*dust+.028*grain
    else:
        value=243+2.7*waves+3*dust+2.55*grain
        h=.072*dust+.041*grain
    return np.stack((value,value,value-1),axis=-1),h,127+4*dust+4*waves+2*grain


def pastry(kind):
    # Unità in cm regolate per ogni impasto nel gioco.
    rng,x,y,grain=base(1024,3760+kind)
    large=noise(rng,x,y,9,7)
    pores=noise(rng,x,y,143,172)
    speck=noise(rng,x,y,292,202)
    if kind==0:
        # Strati irregolari di burro, crepe e doratura della pasta.
        fold=noise(rng,x,y+.019*large,28,95)
        cracks=np.maximum(0,-fold-.71)+np.maximum(0,-speck-1.3)
        value=230+15*large+9*fold+8*grain+5*pores-43*cracks
        return (np.stack((value+12,value-.48*cracks*55,value-13-24*cracks),axis=-1),
                .23*grain+.3*fold-.91*cracks,128+15*fold+13*grain+17*cracks)
    if kind==1:
        # Buccia di agrumi e fragole.
        pip=np.maximum(.0,pores-.57)
        value=236+9*large+7*speck-17*pip
        return np.stack((value,value-1,value-4),axis=-1),-.56*pip+.19*speck+.09*grain,127+21*pip+8*speck
    if kind==2:
        # Panna montata e zucchero.
        value=243+7*large+4*grain+4*speck
        return np.stack((value,value-1,value-4),axis=-1),.107*speck+.081*grain+.21*pores,129+7*large+11*grain
    value=232+6*large+3*pores+3*grain
    h=noise(rng,x,y,26,23)
    return np.stack((value+3,value,value),axis=-1),.134*h+.071*pores+.024*grain,128+4*large+6*speck


def labels(stock):
    """Etichette tipografiche. Il fregio, il tappo e il fermaglio restano parti in rilievo."""
    import os
    from PIL import Image, ImageDraw, ImageFont
    fonts=Path(os.environ.get("WINDIR", "C:/Windows"))/"Fonts"
    cream=(248,230,183)
    ink=(31,42,41)
    gold=(228,166,81)
    blue=(34,74,93)
    teal=(16,91,79)
    red=(165,48,29)
    currant=(107,31,45)
    brown=(92,48,33)
    orange=(207,89,29)
    soft=(
        ("ARANCIA","Aranciata","ROSSA",orange,cream),
        ("RIVIERA","Cedrata","EXTRA",teal,cream),
        ("DAL 1962","Chinotto","CLASSICO",brown,cream),
        ("BIBITE","SPUMA","BIONDA",cream,red),
        ("FONTE","Gassosa","FRIZZANTE",blue,cream),
        ("SUCCO","Amarena","DEL COLLE",currant,cream),
        ("LA COSTA","Limone","DI SICILIA",cream,teal),
        ("ACQUA","Onda","NATURALE",cream,blue))
    shelf=(
        ("SIFONE","Seltz","PREMIUM",blue,cream),
        ("RISERVA","Amaro","DEL BORGO",cream,brown),
        ("SCIROPPO","Granatina","ROSSA",currant,cream),
        ("SCIROPPO","Menta","VERDE",cream,teal),
        ("FONTE","Gassosa","FRIZZANTE",blue,cream),
        ("DORATO","Aperitivo","CLASSICO",cream,red),
        ("LA COSTA","Cedrata","EXTRA",teal,cream),
        ("SIFONE","SODA","SECCA",cream,blue),
        ("ALLE ERBE","Elisir","RISERVA",brown,cream),
        ("MANDORLA","Orzata","DOLCE",cream,currant),
        ("DAL 1962","Chinotto","CLASSICO",orange,cream),
        ("CASA","Biscotti","AL BURRO",cream,brown),
        ("MISCELA","Alba","MORBIDA",cream,red),
        ("MISCELA","Notte","FORTE",teal,cream),
        ("MISCELA","Oro","ARABICA",brown,cream),
        ("MISCELA","Serena","DECA",cream,teal))
    entries=shelf if stock else soft+soft
    page=Image.new("RGB",(1024,1024))
    foil=Image.new("L",page.size)
    for i,(tag,title,note,bg,fg) in enumerate(entries):
        tile=Image.new("RGB",(256,256),bg)
        mask=Image.new("L",tile.size)
        draw=ImageDraw.Draw(tile)
        stamp=ImageDraw.Draw(mask)
        accent=gold if bg!=cream else fg
        for pad,width in ((10,5),(21,2)):
            draw.line((0,pad,255,pad),accent,width)
            draw.line((0,255-pad,255,255-pad),accent,width)
            stamp.line((0,pad,255,pad),232,width)
            stamp.line((0,255-pad,255,255-pad),232,width)
        def line(words,y,rate,typeface,fill,emboss=0):
            for size in range(rate,10,-1):
                font=ImageFont.truetype(str(fonts/(typeface+".ttf")),size)
                if font.getlength(words)<213:
                    break
            bounds=font.getbbox(words)
            at=(128-(bounds[0]+bounds[2])//2,y-(bounds[1]+bounds[3])//2)
            draw.text(at,words,font=font,fill=fill)
            if emboss:
                stamp.text(at,words,font=font,fill=emboss)
        line("C A F F È   D I   S C E N A",44,16,"arialbd",fg)
        line(tag,82,21,"framd",accent,154)
        line(title,131,62,"georgiab" if title.isupper() else "georgiaz",fg,220)
        line("  ".join(note),183,18,"arialbd",fg)
        line("N. "+str(1+(i if stock else i%len(soft))).zfill(2),214,21,"georgia",accent,203)
        origin=(256*(i%4),256*(i//4))
        page.paste(tile,origin)
        foil.paste(mask,origin)
    rng,x,y,grain=base(1024,3743+stock)
    pulp=noise(rng,x,y,187,264)
    gild=np.asarray(foil,dtype=np.float32)/255
    return (np.asarray(page,dtype=np.float32)+(3*grain+4*pulp)[...,None],
            .07*pulp+.053*grain+.5*gild,133+6*pulp+6*grain-97*gild)


BUILDERS={
    "Velluto":velvet, "Lana":wool, "Botanica":foliage, "Maiolica":glaze, "Breccia":terrazzo,
    "Listoni":boards, "Noce":lambda: timber(True), "Olmo":lambda: timber(False),
    "Satinato":metal, "Canapa":lambda: fabric(0), "Griglia":lambda: fabric(1),
    "Panno":lambda: fabric(2), "Alabastro":lambda: stone(0), "Serpentino":lambda: stone(1),
    "Corallo":lambda: stone(2), "Lacca":lambda: enamel(0), "Vetreria":lambda: enamel(1),
    "Opalino":lambda: enamel(2), "Sfoglia":lambda: pastry(0), "Frutta":lambda: pastry(1),
    "Chantilly":lambda: pastry(2), "Glassa":lambda: pastry(3),
    "Bibite":lambda: labels(False), "Dispensa":lambda: labels(True),
}


def generate(folder):
    folder.mkdir(exist_ok=True,parents=True)
    for name,builder in BUILDERS.items():
        for typ,pixels in zip(("Tinta","Rilievo","Ruvido"),maps(builder())):
            if pixels.shape[2]!=3 or pixels.std()<=1:
                raise ValueError(f"{name} {typ}")
            write_map(folder/f"T_Ristoro{name}_{typ}.png",pixels)


if __name__=="__main__":
    generate(Path(__file__).resolve().parents[1]/"Saved"/"Modelli")
