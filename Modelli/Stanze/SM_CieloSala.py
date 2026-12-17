"""Conchiglie acustiche del cinema. Centine e canale luce curvi, quote in cm."""
from math import cos, sin, tau
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

alloy, shadow, trim = "MI_Ottone", "MI_Tela", "MI_Metallo"
opal, cloth, edge = "MI_Opale", "MI_Petrolio", "MI_Noce"


def build(name):
    m = Model()

    def spot(station, surface):
        # L'asse della coppa è normale al telo anche sulle campate esterne.
        # La flangia rientra nel tessuto, la lente convessa è dietro al frangiluce.
        from mathutils import Vector
        x, y, h = surface(52, station)
        origin = Vector((x,y,h-7.2))
        along = Vector(surface(53,station)) - Vector(surface(51,station))
        across = Vector(surface(52,station+1)) - Vector(surface(52,station-1))
        up = along.cross(across).normalized()
        right = along.normalized()
        front = up.cross(right)
        def point(r,a,z):
            return origin + right*(r*cos(a)) + front*(r*sin(a)) + up*z

        def revolve(path, n, closed):
            first = len(m.faces)
            m.loft(trim, [[point(r,j*tau/n,z) for j in range(n)]
                          for r,z,_ in path], closed=closed)
            for i,(_,_,mat) in enumerate(path if closed else path[:-1]):
                for j in range(n):
                    m.surface[first+i*n+j] = mat, True
            if not closed:
                m.surface[-2] = path[0][2], True

        # Dal bordo più interno della coppa verso l'esterno. Il profilo
        # sagomato include tenuta in gomma, smusso metallico e gradini interni.
        revolve([(7.2,-1.02,opal),(9.05,-.89,opal),(9.8,-.4,opal),(9.8,1.4,opal)],32,False)
        revolve([(9.5,-1.36,alloy),(10.21,-1.77,shadow),(10.84,-2.16,trim),
                 (10.84,-2.72,shadow),(11.58,-2.91,shadow),(11.58,-3.36,trim),
                 (12.36,-3.65,shadow),(12.36,-4.04,shadow),(13.17,-4.64,alloy),
                 (13.94,-4.64,alloy),(14.43,-4.12,trim),(14.43,-3.01,shadow),
                 (15.34,-3.01,shadow),(15.34,-3.68,alloy),(18.93,-3.68,alloy),
                 (19.8,-3.24,alloy),(20.02,-2.24,trim),(20.69,-2.21,trim),
                 (21.16,-1.77,trim),(21.16,1.65,trim),(9.5,1.65,shadow)],36,True)
        for j in range(3):
            a = tau*j/3
            m.rod(trim, point(17.2,a,-4.03),point(17.2,a,-3.5),.89,9)
            m.rod(shadow, point(17.2,a,-4.12),point(17.2,a,-3.97),.43,6)

    for bay in (-209.75,209.75):
        def surface(u, y):
            k = (y/852)**2
            return bay + u - 53 + 120*k, y, -19 - 38*k - 32*(u/420+.5)**2

        def span(profile, stations, end_lift=None):
            # Lo spessore è campionato allo stesso passo sui due lati.
            # Le testate sono chiuse a strisce per seguire anche la concavità
            # di una centina senza diagonali lunghe e triangoli sovrapposti.
            rings = []
            for j,y in enumerate(stations):
                section = []
                for u,v,_ in profile:
                    x,_,h = surface(u,y)
                    dz = end_lift[j] if end_lift else 0
                    section.append((x,y,h+v+dz))
                rings.append(section)
            base = len(m.faces)
            m.loft(trim, rings)
            n = len(profile)
            for i in range(base, len(m.faces)-2):
                m.surface[i] = profile[(i-base)%n][2], True
            caps = m.faces[-2:]
            del m.faces[-2:], m.surface[-2:]
            for cap in caps:
                for j in range(n//2-1):
                    m.face((cap[j],cap[j+1],cap[-2-j],cap[-1-j]),profile[0][2])

        rails = [-846+1692*i/48 for i in range(49)]
        # Anima della conchiglia e scuretto fra i pannelli.
        grid = [-201,-199,-196,-193,-155,-112,-69,-26,17,60,103,146,
                164,183,193,196,199,202]
        upper = [(u,13-min(12,max(0,abs(u)-193)*1.3),trim) for u in grid]
        lower = [(u,-3.63+.52*max(0,abs(u)-198),shadow) for u in reversed(grid)]
        upper[-1] = (202,1.3,edge)
        lower[-1] = (-201,-2.07,edge)
        span(upper+lower,rails)

        # Canale dell'ottica lineare. Guida scura, ombra sotto i due labbri,
        # diffusore satinato convesso e frontale in noce con bordo ripiegato.
        def rail(profile):
            top = [(u,-2.16,trim) for u,_,_ in profile]
            lower = [(u,v+.63*min(1,max(0,(u-174)/8)),slot)
                     for u,v,slot in reversed(profile)]
            span(top+lower,rails)

        rail([(-199,-3.56,trim),(-198.5,-4.87,alloy),(-195.66,-5.7,alloy),
              (-194.26,-6.84,trim),(-193.17,-7.08,alloy),(-192.18,-6.61,alloy),
              (-191.97,-4.29,shadow)])
        # Panno teso sui pannelli. Risvolto morbido sui quattro lati
        # e piccolo schiacciamento sui bordi in corrispondenza delle molle.
        widths = [-191,-190.68,-189.82,-188.51,-177,-140,-98,-56,-14.5,
                  27,69,111,148,159.51,160.82,161.68,162]
        backing = [(u,-2.31,cloth) for u in widths]
        wrap = [2.41,1.26,.39,.07]+[0]*9+[.07,.39,1.26,2.41]
        face = [(u,-7.2+dh,cloth) for u,dh in reversed(list(zip(widths,wrap)))]
        for i in range(-5,5):
            lengths = [.48,.91,1.83,3.55,28,56,84.5,113,141,165.45,167.17,168.09,168.52]
            span(backing+face,[169*i+v for v in lengths],
                 [2.02,.92,.19,.04,0,0,0,0,0,.04,.19,.92,2.02])

        rail([(163,-4.5,shadow),(163.85,-7.7,trim),(164.8,-8.29,alloy),
              (166.2,-8.29,alloy),(166.95,-7.68,alloy),(167.16,-5.43,shadow),
              (168.45,-5.43,shadow),(169.25,-6.33,opal),(174.95,-6.79,opal),
              (180.47,-6.33,opal),(181.33,-5.43,opal),(182.36,-5.43,shadow),
              (182.88,-7.66,trim),(183.38,-8.17,alloy),(184.92,-8.17,alloy),
              (185.61,-7.61,alloy),(186.1,-6.52,trim),(187.05,-6.61,shadow),
              (187.57,-7.43,edge),(192.65,-7.37,edge),(193.5,-6.56,edge),
              (194.65,-6.02,shadow),(195.33,-6.13,alloy),(196.92,-5.52,alloy),
              (197.46,-4.46,alloy),(199.24,-3.64,trim)])

        # Piastrine di giunzione del listello. Il coprigiunto segue l'inclinazione
        # della centina e non interrompe la finestra del diffusore.
        for j in range(-2,3):
            y = j*338
            x,_,h = surface(190,y)
            m.box(alloy,(x,y,h-6.89),(6.16,2.13,.77),.74,.19,1,(0,8.26,0))
            for s in (-1,1):
                m.rod(shadow,(x+s*1.78,y,h-7.47-.26*s),
                      (x+s*1.78,y,h-7.13-.26*s),.49,8)

        for side in (-1,1):
            for k in (3,4):
                spot((k+.5)*169*side, surface)
            # Mandata d'aria. Alette a goccia, traversini a passo costante
            # e telaio sottile ripiegato sui bordi del vano tecnico.
            m.box(shadow,(bay,side*880,-67),(417,61,17),2,.8)
            for i in range(7):
                path = [(-1.65,-1.67),(-.98,-3.23),(-.2,-3.33),(.47,-2.78),
                        (1.18,-.21),(1.72,3.85),(.91,4.03),(-1.08,.67)]
                m.loft(trim,[[(bay+dx,side*(855+i*8+dy),-76+z)
                              for dy,z in (path if side>0 else reversed(path))]
                             for dx in (-203,203)])
            for dx in (-202,-67,67,202):
                m.box(alloy,(bay+dx,side*879,-77),(3.4,57,6.17),1.2,.45)
                for dy in (-23,23):
                    x,y = bay+dx,side*(879+dy)
                    m.rod(shadow,(x,y,-80.35),(x,y,-79.95),.71,8)
            for y in (850.2,906.7):
                m.box(trim,(bay,y*side,-77),(414,2.87,6.64),1.2,.43)
    m.collision((0,0,-38),(827,1640,22))
    return m.finish(name,63000)


if __name__ == "__main__":
    export_static(__file__,build)
