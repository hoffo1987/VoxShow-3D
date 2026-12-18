"""Amplificatore della cassa attiva. Le spine rimangono nel vano posteriore."""

from math import cos, sin, tau
from regia import (
    STEEL, DARK, RUBBER, GOLD, PAPER, TEAL, COPPER, RED, CORD_BLACK, CORD_TEAL
)
from retro_rack import plate, ring, screw, bend, run
from prese_banco import mic_input, jack, FACE

LABEL = "MI_PiastraDiffusore"
BACK = 5.18


def sockets(m):
    # Le sedi femmina del mixer rimangono identiche. Cambia la quota del pannello.
    for x,old,fn in ((4.443,82.41,mic_input),(.442,72.32,jack)):
        start = len(m.vertices)
        if fn==mic_input:
            fn(m,x)
        else:
            fn(m,x,old,TEAL)
        for v in m.vertices[start:]:
            v.y += BACK-FACE
            v.z += 13.726-old
    x,z = -4.381,13.726
    ring(m,RUBBER,x,5.257,z,.892,.437,.195,32)
    ring(m,COPPER,x,5.498,z,.768,.397,.356,32)
    ring(m,GOLD,x,5.91,z,.582,.453,.627,32)
    ring(m,PAPER,x,5.833,z,.451,.186,.623,32)
    ring(m,GOLD,x,5.947,z,.193,.159,.319,24)
    m.rod(DARK,(x,5.172,z),(x,5.921,z),.154,16)


def link(m):
    """Jack TRS a gomito con inserto e serracavo."""
    x,z = .442,13.726
    m.tube(STEEL,[(x,y,z,r) for y,r in (
        (5.236,.298),(5.819,.298),(5.866,.504),(6.208,.534),(6.397,.598),(7.186,.598))],24)
    ring(m,TEAL,x,6.476,z,.656,.54,.49,24)
    for i in range(3):
        ring(m,DARK,x,6.875+.109*i,z,.605,.55,.047,24)
    plate(m,DARK,x,7.823,z-.233,1.667,2.139,1.592,.657,.134,4)
    plate(m,TEAL,x,8.615,z-.233,1.561,2.088,.183,.645,.041,4)
    plate(m,DARK,x,8.746,z-.233,1.489,2.049,.211,.602,.069,4)
    for d in (-.794,.249):
        screw(m,x,8.855,z+d,.164)
    m.tube(RUBBER,[(x,7.854,h,r) for h,r in (
        (12.802,.52),(11.997,.501),(11.847,.429),(11.017,.303),(10.952,.28))],24)
    for i in range(4):
        m.collar(TEAL if not i else RUBBER,(x,7.854,11.947-i*.233),
                 (0,0,1),.533-i*.043,.317,.118,20)
    cable = [(x,7.854,11.067)]
    bend(cable,(x,7.854,8.64),(2.29,7.604,5.319),(2.29,7.545,3.985),24)
    run(m,CORD_TEAL,cable,.257)


def power(m):
    x,z = -3.992,8.125
    plate(m,RUBBER,x,5.382,z,4.412,3.463,.487,.493,.137,4)
    plate(m,DARK,x,5.633,z,4.194,3.264,.185,.408,.064,4)
    for sign in (-1,1):
        screw(m,x+sign*1.766,5.727,z+sign*1.241,.173)
    def outline(y,w,h):
        return [(x+dx,y,z+dz) for dx,dz in (
            (-w,h-.452),(-w+.451,h),(w-.451,h),(w,h-.452),(w,-h),(-w,-h))]
    m.loft(RUBBER,[outline(5.674,1.561,1.145),outline(6.058,1.561,1.145),
                   outline(6.156,1.462,1.048),outline(6.156,1.338,.925),
                   outline(5.911,1.338,.925)],False,closed=True)
    m.loft(DARK,[outline(5.728,1.311,.901),outline(6.762,1.311,.901)],False)
    plate(m,RUBBER,x,7.361,z-.107,3.103,2.781,2.066,.51,.306,5)
    plate(m,DARK,x,8.295,z-.107,2.935,2.607,.25,.521,.098,4)
    for j in range(6):
        plate(m,RUBBER,x+(j-2.5)*.352,8.421,z-.121,.153,1.749,.092,.073,.035,3)
    m.tube(RUBBER,[(x,7.357,h,r) for h,r in (
        (6.974,.73),(6.452,.726),(5.34,.458),(5.29,.418))],24)
    for i in range(5):
        m.collar(RUBBER,(x,7.357,6.428-.217*i),(0,0,1),
                 .741-.051*i,.5-.044*i,.111,24)
    cord = [(x,7.357,5.413)]
    bend(cord,(x,7.357,4.81),(x,7.357,4.567),(x,7.357,3.985))
    run(m,CORD_BLACK,cord,.366)
    x = 4.316
    plate(m,RUBBER,x,5.43,z,2.763,3.552,.562,.281,.107,4)
    plate(m,DARK,x,5.667,z,2.527,3.276,.293,.204,.082,3)
    m.box(RED,(x,5.919,z),(2.199,2.887,.724),.178,.137,3,(78,0,0))
    plate(m,PAPER,x,6.424,z+.614,.141,.656,.076,.057)
    ring(m,PAPER,x,6.176,z-.661,.397,.264,.198,24)


def glands(m):
    # I cavi entrano nel plinto isolato, all'interno dell'ingombro dei piedini.
    plate(m,DARK,0,6.413,3.074,14.379,1.899,3.352,.434,.188,5)
    plate(m,TEAL,0,8.093,3.074,14.146,1.708,.172,.364,.051,5)
    for x in (-6.274,6.274):
        screw(m,x,8.19,3.074,.243)
    for x,y,r in ((-3.992,7.357,.366),(2.29,7.545,.257)):
        for slot,h,a,b in ((GOLD,4.051,1.665,1.26),(RUBBER,4.163,1.492,1.04)):
            m.collar(slot,(x,y,h),(0,0,1),r*a,r*b,.198,28)


def adjustment(m,x,a):
    z = 18.855
    ring(m,RUBBER,x,5.312,z,1.497,.733,.326,32)
    ring(m,STEEL,x,5.494,z,1.372,.448,.081,32)
    m.tube(DARK,[(x,y,z,r) for y,r in ((5.433,1.311),(5.789,1.311),
        (5.981,1.138),(7.067,1.03),(7.171,.952))],36)
    for i in range(24):
        t = i*tau/24
        m.rod(DARK,(x+1.141*cos(t),5.961,z+1.141*sin(t)),
              (x+1.006*cos(t),7.073,z+1.006*sin(t)),.081,8)
    m.tube(GOLD if x<0 else STEEL,[(x,y,z,r) for y,r in (
        (7.109,.913),(7.255,.923),(7.304,.814))],40)
    m.rod(DARK,(x+.171*sin(a),7.313,z+.171*cos(a)),
          (x+.751*sin(a),7.313,z+.751*cos(a)),.067,8)


def amplifier(m):
    plate(m,RUBBER,0,4.903,16.055,15.567,28.021,.319,.746,.113,6)
    plate(m,LABEL,0,5.068,16.055,15.323,27.792,.224,.651,.058,6)
    for side in (-1,1):
        for h in (5.109,12.472,19.623,29.064):
            screw(m,side*7.031,5.187,h,.247)
        adjustment(m,side*3.553,.283*side-.143)
        x = side*3.553
        plate(m,RUBBER,x,5.311,22.189,2.189,.852,.291,.143,.06,3)
        plate(m,DARK,x,5.471,22.189,1.928,.692,.181,.126,.041,3)
        plate(m,PAPER,x+side*.424,5.629,22.189,.802,.526,.301,.073,.054,3)
        for u in (-.171,0,.171):
            plate(m,STEEL,x+side*.424+u,5.79,22.189,.074,.431,.071,.036,.023)
    # Il dissipatore si restringe in punta, con due feritoie alle estremità.
    plate(m,DARK,0,5.366,26.327,11.41,4.123,.429,.293,.075,4)
    for i in range(-9,10):
        x = i*.578
        m.box(DARK,(x,6.697,26.327),(.232,2.589,3.838),.097,.073,3)
        plate(m,STEEL,x,7.978,26.327,.153,3.604,.065,.063,.029)
    for side in (-1,1):
        for j in range(8):
            plate(m,RUBBER,side*6.582,5.204,24.592+j*.493,1.009,.231,.074,.101,.027,3)
    sockets(m)
    power(m)
    link(m)
    glands(m)
