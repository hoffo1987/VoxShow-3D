"""Divisorio 066. Coordinate in cm con la sala a Y negativa e la regia a Y positiva."""
from math import sin, cos, pi
from regia import Rack, FINISHES, FRONT, DARK, TEAL, STEEL, RUBBER, GOLD, AMBER
from cassa_rack import surround

NUT, OAK, FIG, FELT, BRASS = "MI_Noce","MI_Legno","MI_PiumaNoce","MI_Tela","MI_Ottone"
PANE = 'MI_VetroRegia'
FINISH = {
    **FINISHES, NUT:((.124,.049,.024),.367,0.), OAK:((.210,.089,.033),.415,0.),
    FIG:((.807,.817,.825),.341,0.), FELT:((.037,.088,.092),.87,0.),
    BRASS:((.686,.356,.108),.296,.89), AMBER:((.91,.73,.52),.364,0.),
    DARK:((.026,.036,.039),.389,.57), RUBBER:((.012,.017,.02),.687,0.),
    TEAL:((.009,.076,.079),.29,.21), PANE:((.84,.951,.962),.043,0.)
}


class Partition(Rack):
    def __init__(self,sections=None):
        super().__init__()
        self.sections=sections
        self.first=0
        self.charts={}

    def mark(self,label):
        if self.sections is not None:
            self.sections[label]=range(self.first,len(self.vertices))
        self.first=len(self.vertices)

    def grain(self,start,axis,offset,scale=1.):
        for i in range(start,len(self.faces)):
            self.charts[i]=(axis,offset,scale)

    def board(self,slot,at,size,r=.22,bevel=.092,axis=0,key=0.,steps=3):
        start=len(self.faces)
        self.box(slot,at,size,r,bevel,steps,FRONT)
        self.grain(start,axis,key,1.42 if axis==2 else 1.77)

    def prism(self,slot,section,point,axis=0,key=0.,scale=1.7):
        # Lesene, canali e fermavetri hanno un profilo costante fra i due tagli.
        a,b=[[point(d,h,end) for d,h in section] for end in (-1,1)]
        x,y,z=axis,(axis+1)%3,(axis+2)%3
        area=sum(p[y]*q[z]-p[z]*q[y] for p,q in zip(a,a[1:]+a[:1]))
        if area*(b[0][x]-a[0][x])<0:
            a.reverse()
            b.reverse()
        mark=len(self.faces)
        self.loft(slot,[a,b],False)
        self.grain(mark,axis,key,scale)

    def mitre(self,slot,sign,profile,space=.022):
        # Distanza dal filo interno e giunti a 45° con fuga costante.
        for side in (-1,1):
            self.prism(slot,profile,lambda d,h,t:(t*(203.15+d-space),sign*h,
                       177+side*(69.8+d)),0,.161*side)
            self.prism(slot,profile,lambda d,h,t:(side*(203.15+d),sign*h,
                       177+t*(69.8+d-space)),2,.327*side)

    def pin(self,x,y,z,sign,turn=0,r=.314,slot=BRASS):
        self.collar(DARK,(x,y+.01*sign,z),(0,1,0),1.136*r,.794*r,.054,16)
        self.tube(slot,[(x,y+sign*d*r,z,w*r) for d,w in
                        ((-.138,.82),(.036,.973),(.113,.903),(.15,.769))],18)
        self.box(RUBBER,(x,y+sign*r*.15,z),(1.376*r,.186*r,.051*r),
                 .071*r,0,3,(90,turn,0))

    def done(self,name):
        obj=self.coat(name,FINISH,214000)
        data=obj.data
        uv=data.uv_layers.active.data
        for f in data.polygons:
            slot=data.materials[f.material_index].name
            side=max(range(3),key=lambda j:abs(f.normal[j]))
            axis,shift,scale=self.charts.get(f.index,(0,0.,1.61))
            for loop in f.loop_indices:
                p=data.vertices[data.loops[loop].vertex_index].co
                u,v=((p.y,p.z),(p.x,p.z),(p.x,p.y))[side]
                if slot in (NUT,OAK):
                    if side!=axis:
                        u,v=p[axis],p[3-side-axis]
                    u,v=u/scale+shift,v+.626*shift
                elif slot==FIG and side==1:
                    u,v=.018+abs(p.x)/2.166,.5+(p.z-.494)*.997
                elif slot==FELT:
                    u,v=u/.141,v/.141
                elif slot==BRASS:
                    u,v=u*2.7,v*2.7
                else:
                    u,v=u*4.85,v*4.85
                uv[loop].uv=u,v
        return obj


def glazing(m):
    # Le sedi lasciano 7 mm per faccia fino ai due labbri. Il vano nel massello
    # supera la lastra anche sui fianchi, dove rimangono i tasselli di centraggio.
    for sign,label in [(-1,'Sala'),(1,'Regia')]:
        m.mitre(RUBBER,sign,[(0,.701),(.86,.701),(1.31,.91),(1.55,1.26),(1.55,1.76),
                 (1.01,1.86),(.82,1.61),(.62,1.57),(.566,1.38),(.23,1.16),(.055,.923)],.004)
        m.mitre(RUBBER,sign,[(1.5,.71),(5.98,.71),(5.98,1.136),(1.5,1.136)])
        m.mark(label+'  •  guarnizione a doppia battuta')
        m.mitre(DARK,sign,[(1.56,1.15),(6.16,1.15),(6.16,6.37),(5.86,6.58),
                 (3.99,6.58),(3.84,6.49),(3.84,6.16),(3.47,6.16),(3.41,6.53),
                 (3.04,6.53),(2.81,6.37),(1.59,2.29),(1.56,2.03)])
        m.mitre(BRASS,sign,[(3.49,6.17),(3.815,6.17),(3.815,6.558),(3.768,6.619),
                  (3.55,6.619),(3.49,6.554)])
        m.mitre(RUBBER,sign,[(6.17,1.25),(6.49,1.25),(6.49,6.35),(6.17,6.35)])
        m.mark(label+'  •  pressore e intarsio a 45 gradi')
        # La testa delle viti rimane 2 mm sotto il piano di legno esterno.
        for side in (-1,1):
            for i in range(10):
                m.pin(-193.5+43*i,sign*6.58,177+side*74.78,sign,(i*73+21)*side,.247,DARK)
            for i in range(4):
                m.pin(side*208.12,sign*6.58,117+40*i,sign,(i*55+6)*side,.247,DARK)
        m.mark(label+'  •  viti del fermavetro')
        m.mitre(NUT,sign,[(6.51,1.25),(9.21,1.25),(9.21,7.53),(9.12,7.74),
                (8.89,7.83),(7.81,7.83),(7.52,7.744),(6.687,7.072),(6.51,6.837)])
        m.mitre(BRASS,sign,[(8.74,7.77),(8.876,7.77),(8.876,7.81),(8.836,7.864),
                (8.766,7.864),(8.74,7.834)])
        m.mark(label+'  •  coprifilo in noce')
    # Appoggi sul telaio interno in elastomero. La lastra si sfila verso la sala
    # tolto il fermavetro, con il canale di centraggio aperto.
    for side in (-1,1):
        m.box(RUBBER,(side*106,0,100.24),(13.7,1.79,.52),.108,.048)
        m.box(RUBBER,(side*106,0,253.76),(13.7,1.79,.52),.108,.048)
        for z in (123,231):
            m.box(RUBBER,(side*212.254,0,z),(.508,1.79,11),.116,.061)
    m.box(DARK,(0,0,99.86),(424.95,2.444,.24))
    m.box(DARK,(0,0,254.14),(424.95,2.444,.24))
    m.mark('Spessori di posa e traversi di centraggio')


def posts(m):
    for side in (-1,1):
        x=218.5*side
        m.box(RUBBER,(x,0,.4),(11.71,21.46,.8),.91,.121,5)
        for h,z,slot,width in [(4.88,3.24,DARK,12.),(.608,5.984,BRASS,11.98),
                                      (.34,6.458,RUBBER,11.77),(1.6,319.2,DARK,11.92)]:
            m.box(slot,(x,0,z),(width,22.17,h),1.31,.1,5)
        i=len(m.faces)
        m.box(NUT,(x,0,162.503),(11.97,21.97,311.75),1.27,.188,6)
        m.grain(i,2,.19*side,1.753)
        m.mark('Piedritto '+str(side)+'  •  isolatore, zoccolo e massello')
        # I due montanti ricevono un diffusore sul lato sala e un intarsio sul dorso.
        for sign in (-1,1):
            m.board(OAK,(x,sign*11.305,162.531),(8.87,311.08,.693),.441,.104,2,.413*side)
            for s in (-1,1):
                m.board(DARK,(x+s*3.59,sign*11.667,162.54),(.29,310.11,.093),.111,.039)
                m.board(BRASS,(x+s*3.59,sign*11.724,162.54),(.159,310.08,.031),.067,.011)
                m.pin(x+s*3.37,sign*11.085,3.24,sign,33*s,.345)
            if sign>0:
                m.board(TEAL,(x,11.669,161.),(2.49,287.,.192),1.192,.076)
                m.board(BRASS,(x,11.749,161.),(.31,281.,.121),.14,.043)
        m.mark('Lesene '+str(side)+'  •  intarsi e terminali')


def diffuser(m,x,z,length,sign,vertical):
    # Estruso 22,2 × 12 mm. Alette, sedi di aggancio e lente opale sono corpi diversi.
    def point(a,h,end):
        t=end*length*.5
        d=sign*(11.639+h)
        return (x+a,d,z+t) if vertical else (x+t,d,z+a)
    axis=2 if vertical else 0
    m.prism(DARK,[(-.839,0),(.839,0),(.839,.966),(1.11,.966),(1.11,1.073),
                  (1.061,1.108),(.685,1.108),(.685,.749),(.615,.704),(.615,.623),
                  (.685,.588),(.685,.131),(-.685,.131),(-.685,.588),(-.615,.623),
                  (-.615,.704),(-.685,.749),(-.685,1.108),(-1.06,1.108),
                  (-1.11,1.074),(-1.11,.966),(-.839,.966)],point,axis)
    m.prism(AMBER,[(-.601,.735),(.601,.735),(.662,.801),(.662,1.086),
                   (.581,1.173),(.331,1.192),(0,1.2),(-.331,1.192),(-.581,1.173),
                   (-.662,1.086),(-.662,.801)],point,axis)
    m.prism(STEEL,[(-.499,.138),(.499,.138),(.499,.207),(-.499,.207)],point,axis)
    for end in (-1,1):
        a,b,c=point(0,.554,end*(1+.98/length))
        m.board(DARK,(a,b,c),(2.22,.984,1.11) if vertical else (.984,2.22,1.11),.165,.051)
        m.pin(a,b+sign*.555,c,sign,13+end*28,.181,STEEL)


def plinth(m):
    m.box(RUBBER,(0,0,.482),(424.99,13.13,.964),.5,.108)
    m.box(DARK,(0,0,3.623),(425.,15.66,5.318),.46,.117)
    m.board(NUT,(0,0,51.58),(425,90.59,14.61),.38,.165,0,.085)
    for sign in (-1,1):
        m.board(BRASS,(0,sign*7.851,4.36),(424.91,.371,.095),.139,.028)
        m.board(DARK,(0,sign*7.611,51.58),(424.956,90.457,.674),.21,.074)
        for z,h in ((8.81,4.98),(92.925,7.828)):
            m.board(NUT,(0,sign*9.367,z),(424.78,h,2.84),.269,.153,0,z*.014)
            m.board(BRASS,(0,sign*10.79,z+.19),(424.35,.372,.113),.147,.044)
        m.board(RUBBER,(0,sign*9.032,87.789),(424.65,1.321,2.21),.34,.113)
    m.mark('Basamento  •  scuretto e doppia fascia')
    # Le due ali del piano continuano davanti ai montanti e sopra la linea dei pannelli.
    m.board(NUT,(0,0,97.42),(424.95,1.067,15.596),.29,.138,0,.224)
    m.board(DARK,(0,0,98.862),(424.95,1.736,2.434),.182,.087)
    for sign in (-1,1):
        m.prism(NUT,[(7.852,96.924),(11.914,96.924),(12.462,97.134),(12.89,97.595),
                 (13.,98.024),(13.,98.423),(12.917,98.546),(12.732,98.59),
                 (12.732,99.178),(12.922,99.218),(13.,99.323),(13.,100.178),
                 (12.935,100.469),(12.777,100.721),(12.493,100.923),(12.2,101.),
                 (8.262,101.),(7.958,100.856),(7.852,100.671)],
                 lambda y,h,t:(t*212.468,sign*y,h),0,.211*sign)
        m.board(DARK,(0,sign*12.761,98.88),(424.922,.573,.118),.106,.037)
        m.board(BRASS,(0,sign*12.848,98.88),(424.721,.321,.117),.119,.043)
        m.box(OAK,(0,sign*11.826,101.003),(424.43,.302,.054),.124,.016,3)
        # Battuta morbida sotto il piano.
        m.board(DARK,(0,sign*10.863,95.924),(424.57,1.485,.345),.318,.116)
        # Risvolti della fascia davanti alle lesene. Sul lato sala si fermano
        # contro i cappucci del canale verticale, al dorso davanti all'intarsio.
        for side in (-1,1):
            segments=[(212.48,217.371),(219.629,224.61)] if sign<0 else [(212.48,224.61)]
            for a,b in segments:
                mid=(a+b)*.5*side
                m.board(NUT,(mid,sign*11.367,98.962),(b-a,.1+3.86,.944),.084,.057,2,.157*side)
                m.board(NUT,(mid,sign*12.415,98.962),(b-a,4.031,1.15),.195,.132,2,.157*side)
                m.board(BRASS,(mid,sign*12.973,98.88),(b-a-.045,.315,.054),.066,.022)
            m.box(DARK,(224.545*side,0,98.962),(.127,22.435,3.994))
            m.box(NUT,(225.302*side,0,98.962),(1.396,25.98,4.031),.627,.237,6)
            m.box(BRASS,(225.95*side,0,98.88),(.1,24.51,.318),.042,.029,3)
    m.mark('Appoggio  •  toro fresato e boccola in ottone')
    for side in (-1,1):
        x=side*105.88
        m.board(NUT,(x,-8.768,49.345),(210.931,75.284,1.709),.937,.228,0,.183*side)
        m.board(FIG,(x,-9.991,49.345),(209.76,74.113,.756),.869,.175,0,.13)
        m.mark('Fronte '+str(side)+'  •  noce aperto a libro')
        for s in (-1,1):
            z=49.345+s*33.718
            m.board(DARK,(x,-10.387,z),(203.431,.448,.095),.191,.029)
            m.board(BRASS,(x,-10.439,z),(203.231,.224,.066),.106,.023)
        # Intarsio a doghe di lunghezza variabile seguendo un singolo arco di cerchio.
        for k in range(10):
            h=60.16-36.5*(1-cos(k*.15))
            a=side*(200.91-k*2.35)
            m.board(NUT,(a,-10.423,49.345),(1.53,h,.301),.731,.108,2,.214*k)
            if k in (3,8):
                m.board(BRASS,(a,-10.593,49.345),(.112,h-1.6,.059),.052,.019)
        m.mark('Fronte '+str(side)+'  •  cannellatura e filetti')
    for i in range(6):
        x=(i-2.5)*70.67
        m.board(RUBBER,(x,8.243,49.3),(70.158,75.011,.686),1.172,.235)
        m.board(FELT,(x,9.491,49.3),(69.815,74.612,1.919),1.58,.816,steps=6)
        def local(u,v,h):
            return x-u,h,49.3+v
        surround(m,NUT,local,[(68.57,73.43,1.58,10.31),(68.523,73.377,1.55,10.466),
                 (68.419,73.276,1.501,10.542),(68.31,73.17,1.448,10.551),
                 (68.17,73.031,1.378,10.495),(68.116,72.981,1.351,10.31)],6,True)
        m.mark(f'Regia  •  cassetta tessile {i+1:02}')


def header(m):
    m.board(DARK,(0,0,255.122),(424.96,1.714,2.434),.207,.058)
    m.board(NUT,(0,0,287.21),(425.,62.332,15.711),.525,.211,0,.24)
    m.box(RUBBER,(0,0,319.2),(425.,17.43,1.6),.517,.121)
    m.mark('Architrave  •  anima e disaccoppiamento')
    for sign,label in [(-1,'Regia'),(1,'Sala')]:
        m.board(DARK,(0,sign*8.224,286.81),(424.961,61.421,.924),.526,.13)
        m.board(NUT,(0,sign*10.121,260.62),(424.956,11.31,3.04),.551,.182,0,.022)
        m.board(NUT,(0,sign*10.121,309.89),(424.956,15.384,3.04),.552,.182,0,.4721)
        m.board(DARK,(0,sign*11.643,311.67),(424.687,.651,.121),.221,.049)
        m.board(BRASS,(0,sign*11.712,311.67),(424.512,.245,.096),.106,.037)
        for side in (-1,1):
            m.board(OAK,(side*145.,sign*11.647,308.7),(134.293,.196,.137),.09,.042)
        m.mark(label+'  •  fasce')
        diffuser(m,0,260.,414.,sign,False)
        if sign<0:
            for side in (-1,1):
                diffuser(m,side*218.5,160.,271.,sign,True)
        m.mark(label+'  •  canali luminosi con tappi')
        for side in (-1,1):
            m.board(FELT,(146.26*side,sign*9.382,284.241),(131.796,35.157,1.41),.489,.158)
            for i in range(32):
                x=(83.138+i*4.06)*side
                m.board(NUT if i%7 else OAK,(x,sign*10.865,284.241),
                        (3.238,34.621,1.642),.222,.144,2,(i*.1681+side*.11)%1,steps=2)
            m.mark(label+'  •  campo scanalato '+str(side))
        m.board(NUT,(0,sign*9.461,284.24),(160.817,35.411,1.621),.811,.238)
        m.board(TEAL,(0,sign*10.796,284.24),(159.97,34.737,1.36),1.01,.227)
        def local(a,b,h):
            return -sign*a,sign*h,284.24+b
        surround(m,BRASS,local,[(156.4,31.54,1.376,11.417),(156.372,31.512,1.36,11.532),
            (156.249,31.389,1.299,11.583),(155.67,30.81,1.01,11.583),
            (155.546,30.686,.948,11.529),(155.512,30.652,.932,11.413)],7,True)
        for side in (-1,1):
            for t in (-1,1):
                m.pin(75.749*side,sign*11.476,284.24+13.128*t,sign,24*side+11*t,.457)
            for i,h in enumerate((2.3,4.24,8.56,13.512,6.21,9.359,3.747)):
                m.board(BRASS,((57.84+1.714*i)*side,sign*11.557,284.24),
                        (.837,h,.231),.4,.109)
        m.mark(label+'  •  cartiglio, intarsio e viti')
