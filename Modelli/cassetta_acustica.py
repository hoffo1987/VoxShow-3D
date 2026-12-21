"""Montaggio della cassetta acustica. Dimensioni di progetto in cm."""

from math import cos, sin, tau

from regia import DARK, GOLD, RUBBER, STEEL, COPPER


WOOD, BRASS, INK = "MI_Legno", "MI_Ottone", "MI_Metallo"
FELT, FABRIC, LIGHT = "MI_Tela", "MI_Parete", "MI_LED"
CORE = "MI_FibraPannello"
TWILL = "MI_BordoPannello"
THREAD = "MI_FiloPannello"
MARK = "MI_TarghettaPannello"

# Le due pose del modello allungano Z fino a 144 e 153 cm. Si divide per
# il rapporto intermedio prima di costruire le teste delle viti e i risvolti.
STRETCH = 1.485
FACE = (90,0,0)


def plate(m,slot,x,y,z,width,height,depth,r=.15,bevel=.047,n=3):
    m.box(slot,(x,y,z),(width,height,depth),r,bevel,n,FACE)


def fastener(m,x,y,z,r,phase,side=-1,alloy=BRASS):
    """Borchia tornita, gola circolare e fenditura effettiva nella testa."""
    def pt(d,u,v):
        return x+r*u,y+side*r*d,z-side*r*v/STRETCH
    def revolved(slot,profile,sides=20):
        m.loft(slot,[[pt(d,s*cos(a*tau/sides),s*sin(a*tau/sides)) for a in range(sides)]
                     for d,s in profile])
    revolved(RUBBER,[(-.051,1.),(.048,1.),(.091,.923)])
    revolved(alloy,[(.074,.909),(.142,.928),(.225,.776),(.235,.716)])
    revolved(DARK,[(.229,.633),(.256,.614)])
    for sign in (-1,1):
        m.loft(alloy,[[pt(d,sign*s*cos(a+phase),sign*s*sin(a+phase))
                       for a in (slit+(tau/2-2*slit)*j/9 for j in range(10))]
                      for d,s,slit in ((.244,.551,.102),(.335,.532,.111),(.397,.446,.14))])


def chassis(m):
    # La sponda travalica il bordo del dorso. Una doppia battuta trattiene
    # la pezza ripiegata e un labbro nero borda l'intera cassetta.
    plate(m,INK,0,1.928,50,60,100,1.109,1.489,.254,8)
    plate(m,DARK,0,1.426,49.94,59.86,99.717,.499,1.493,.155,6)
    plate(m,STEEL,0,1.166,49.883,59.789,99.591,.147,1.468,.051,6)
    plate(m,RUBBER,0,.987,49.72,59.851,99.319,.303,1.428,.129,6)
    plate(m,INK,0,.841,49.861,59.649,99.587,.284,1.441,.104,6)
    # Due guance lasciano il gioco per il risvolto della fodera.
    for sign in (-1,1):
        x = sign*29.687
        plate(m,INK,x,.418,47.064,.478,90.94,.923,.189,.126,4)
        plate(m,BRASS,x,-.057,46.807,.299,88.444,.068,.144,.024)
        for z in (4.031,46.832,89.301):
            m.rod(DARK,(sign*29.781,.512,z),(sign*29.992,.512,z),.288,12)
            m.rod(STEEL,(sign*29.934,.512,z),(sign*30,.512,z),.153,6)
    # Bordo inferiore ripiegato con luce per il ricambio d'aria.
    plate(m,INK,0,.285,.536,57.448,.933,1.081,.362,.165)
    for k in range(24):
        x = (k-11.5)*2.09
        m.box(DARK,(x,.249,.067),(1.386,.342,.065),.129,.026,3)


def rear(m):
    plate(m,RUBBER,0,2.482,46.883,58.471,91.956,.197,1.674,.071,7)
    plate(m,TWILL,0,2.597,46.883,57.655,91.334,.157,1.56,.058,7)
    for sign in (-1,1):
        # Profili piegati accoppiati a Z. I due lati della giunzione
        # si vedono di taglio una volta tolto il modulo dalla parete.
        for j,z in enumerate((13.501,80.26)):
            x = sign*17.98
            plate(m,INK,x,2.757,z,17.386,5.672,.31,.327,.105)
            plate(m,DARK,x,2.962,z,16.554,4.478,.246,.314,.078)
            plate(m,STEEL,x,3.126,z+.206,15.88,3.611,.174,.439,.052)
            for u in (-6.721,6.721):
                fastener(m,x+u,3.207,z+.205,.517,sign*.714+u*.14+j,1,STEEL)
            # Pieghe opposte della piastra. La faccia di contatto è a Y 4.
            sections = (
                ((3.186,z-1.024),(3.389,z-1.024),(3.389,z+.526),
                 (3.839,z+.315),(3.839,z+1.172),(3.679,z+1.172),
                 (3.679,z+.532),(3.186,z+.774)),
                ((3.471,z-.963),(3.637,z-.963),(3.637,z+.181),
                 (4,z+.181),(4,z+1.703),(3.852,z+1.703),
                 (3.852,z+.321),(3.471,z+.321)))
            for slot,shape in zip((INK,GOLD),sections):
                m.loft(slot,[[(xi,v,w) for v,w in shape] for xi in (x-4.611,x+4.611)],False)
        for z in (4.124,89.8):
            m.tube(RUBBER,[(sign*24.601,y,z,r) for y,r in
                            ((2.621,1.244),(2.81,1.394),(3.803,1.319),(3.997,1.093))],24)
            m.collar(INK,(sign*24.601,3.881,z),(0,1,0),1.389,1.206,.151,24)
    for sign in (-1,1):
        plate(m,DARK,sign*28.225,2.738,46.901,.641,85.716,.196,.238,.077)
        for k in range(5):
            fastener(m,sign*28.225,2.826,7.01+19.97*k,.272,k*.31*sign,1,STEEL)
    # Placchetta sul dorso. Le sporgenze non superano i tamponi.
    plate(m,INK,0,2.737,25.31,17.291,4.088,.255,.245,.089)
    plate(m,GOLD,0,2.889,25.31,16.795,3.763,.108,.174,.043)
    m.label(0,2.958,25.31,16.463,3.598,1)
    for sign in (-1,1):
        fastener(m,sign*7.523,2.998,25.31,.354,sign*.89,1,STEEL)


def core(m):
    # Materassino tagliato a misura, smussato ai bordi e avvolto da una garza.
    plate(m,CORE,0,-.469,46.734,56.595,89.319,2.717,1.699,.933,7)
    for sign in (-1,1):
        plate(m,TWILL,sign*27.892,-.421,46.734,.825,87.813,2.706,.404,.337,4)
