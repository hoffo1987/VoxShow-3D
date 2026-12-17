"""Sospensione a due anelli con diffusori incassati, tiranti e pressacavi. Quote in cm."""
import sys
from math import cos, sin, tau, atan2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comune import Model, export_static

nickel, graphite, black = "MI_Ottone", "MI_Metallo", "MI_Tela"
opal, walnut = "MI_Opale", "MI_Noce"


def build(name):
    m = Model()
    veneer = []

    def housing(radius, z, count):
        # Un'unica estrusione chiusa. Da ciascun punto parte una fascia
        # del materiale indicato. I due fermavetri rientrano sotto l'opale.
        outer = [
            (12.1,14.4,graphite), (13.55,13.7,graphite), (14,12.7,graphite),
            (14,11.9,nickel), (14.63,11.65,nickel), (14.72,10.64,nickel),
            (14.22,10.37,graphite), (14.22,9.78,walnut), (14.68,9.41,walnut),
            (14.68,8.24,walnut), (14.48,7.77,black), (14.36,7.09,black),
            (14.51,6.53,walnut), (14.68,6.34,walnut),
            (14.68,4.7,walnut), (14.23,4.26,black), (13.89,4.1,black),
            (13.89,3.55,graphite), (14.5,3.32,graphite), (14.7,2.7,graphite),
            (14.38,-2.14,nickel), (14,-2.85,nickel), (13.57,-3.02,nickel),
            (11.32,-3.02,black), (10.91,-2.63,black), (10.91,-1.62,black),
            (10.21,-1.62,opal), (10.01,-2.63,opal), (9.28,-3.39,opal),
            # Due lenti anulari satinate su un singolo telaio. Nel canale
            # mediano il profilo metallico arretrato resta in ombra.
            (7.4,-4.36,opal), (5.45,-4.6,opal), (3.29,-4.32,opal),
            (1.84,-3.72,opal), (1.36,-2.91,opal), (1.19,-1.34,black),
            (.85,-1.34,graphite), (.85,-2.7,nickel), (.59,-3.03,nickel),
            (0,-3.12,nickel)]
        # Invertendo la sezione interna, anche il materiale scala di un tratto.
        path = outer + [(-d, h, outer[i-1][2] if i else graphite)
                        for i, (d,h,_) in reversed(list(enumerate(outer[:-1])))]
        path += [(-10.6,14.4,opal), (-9.8,15.51,opal), (9.8,15.51,opal),
                 (10.6,14.4,graphite)]
        # Il profilo parte dall'alto e scende sul lato esterno.
        base = len(m.faces)
        m.loft(graphite, [[((radius+d)*cos(j*tau/count), (radius+d)*sin(j*tau/count), z+h)
                           for j in reversed(range(count))] for d,h,_ in path], closed=True)
        for i, (_,_,slot) in enumerate(path):
            for j in range(count):
                f = base + i*count+j
                m.surface[f] = (slot, True)
                if slot == walnut:
                    veneer.append((f, radius, z))

    def suspension(x, y, z, feed):
        # Gli attacchi sono sfalsati dalle fughe dei pannelli e dal canale
        # luminoso. Quota della seconda centina in SM_CieloSala, scala UE .79.
        px, py = .746*x, .746*y
        k = (.79*py/852)**2
        u = 115 + .79*px - 209.75 + 53 - 120*k
        top = (-19 - 38*k - 32*(u/420+.5)**2 - 7.2)/.79

        def turned(slot, cx, cy, h, path, n=14):
            m.tube(slot, [(cx,cy,h+t,r) for t,r in path], n)

        turned(graphite, px, py, top, [(-8.1,4.25),(-7.3,5.25),(-3.7,5.4),
                                       (-3.38,7.53),(-2.66,8.2),(4,8.2)], 20)
        turned(nickel, px, py, top, [(-9.24,2.68),(-8.9,4.67),(-7.6,4.7)], 16)
        turned(black, px, py, top, [(-11.1,2.07),(-9.75,2.47),(-9,2.47)])
        turned(graphite, x, y, z, [(13.4,5.1),(16.12,5.1),(16.76,4.4),(17.4,3.36)],16)
        turned(nickel, x, y, z, [(17.1,3.23),(18,3.45),(19.8,3.42),(20.3,2.48)])
        # Tre brugole sulla piastra, fuori dalla sede del pressacavo.
        for j in range(3):
            a = atan2(y,x) + tau*(j/3-1/4)
            bx, by = px+6.46*cos(a), py+6.46*sin(a)
            turned(nickel,bx,by,top,[(-3.92,.61),(-3.78,.78),(-3.33,.78)],10)
            m.rod(black,(bx,by,top-4.01),(bx,by,top-3.86),.34,6)
        # Morsetto e bussola alle due estremità del cavo teso.
        a = (px,py,top-9.83)
        b = (x,y,z+19.21)
        def along(t, r):
            return (*(c+t*(d-c) for c,d in zip(a,b)),r)
        m.tube(graphite,[along(0,1.52),along(.059,1.48),along(.074,.63),
                         along(.897,.63),along(.908,1.61),along(1,1.68)],10)
        m.tube(nickel,[along(.894,1.43),along(.903,1.87),along(.938,1.87)],12)
        m.tube(black,[along(.938,1.84),along(.954,1.84)],12)
        m.tube(nickel,[along(.954,1.89),along(.962,2.13),along(.982,2.13)],6,smooth=False)
        m.tube(nickel,[along(.048,1.72),along(.061,1.72),along(.07,1.16)],12)
        if feed:
            # L'alimentazione segue la tangente al cerchio, distinta dalla fune.
            nx, ny = -y/(x*x+y*y)**.5, x/(x*x+y*y)**.5
            px, py = px+10*nx, py+10*ny
            x, y = x+10*nx, y+10*ny
            turned(black,px,py,top,[(-7,1.85),(-3.5,3.2),(4,3.2)])
            turned(graphite,x,y,z,[(13,3.2),(17,3.28),(20,1.8)])
            def wire(t):
                w = t*t*(3-2*t)
                bow = 6*sin(t*tau/2)
                return (px+(x-px)*w+nx*bow, py+(y-py)*w+ny*bow,
                        (top-5)*(1-t)+(z+18)*t,1.13)
            m.tube(black,[wire(i/16) for i in range(17)],10)

    for ri,(radius,z,n) in enumerate(((243,-119,160),(164,-141,128))):
        housing(radius, z, n)
        for j in range(8):
            a = tau*(j+(.32 if not ri else .89))/8
            u, v = cos(a), sin(a)
            x, y = radius*u, radius*v
            # Coprifuga sul legno in corrispondenza dei fermi d'ispezione.
            for s in (-1,1):
                q = radius + s*14.63
                m.box(graphite,(q*u,q*v,z+6.84),(1.24,1.74,9.3),.4,.21,1,
                      (0,0,a*360/tau))
            if j%2 == 0:
                suspension(x, y, z, j==0)
            # I settori curvi sono sostituibili dal basso. Una coppia di
            # staffette trattiene i fermavetri interni al fianco in noce.
            # Il piccolo distacco fra vetro e lamina evita riflessi sovrapposti.
            for s in (-1,1):
                rim = [(11.24,-3.06),(11.46,-3.64),(12.31,-3.97),
                       (13.71,-3.97),(14.51,-3.55),(15.11,-2.76),
                       (15.22,1.35),(14.46,1.35),(14.24,-1.78),
                       (13.42,-2.77),(11.36,-2.77)]
                rings = []
                for off in (-2.62,-2.19,2.19,2.62):
                    lift = .28 if abs(off)>2.5 else 0
                    # Il raccordo ai bordi lascia spazio alla testa della vite.
                    rings.append([((radius+s*d)*u-v*off,(radius+s*d)*v+u*off,z+h+lift)
                                  for d,h in (rim[::-1] if s>0 else rim)])
                m.loft(graphite,rings)
                q = radius+s*12.67
                m.rod(nickel,(q*u,q*v,z-3.82),(q*u,q*v,z-4.19),.95,12)
                m.rod(black,(q*u,q*v,z-4.11),(q*u,q*v,z-4.28),.48,6)
    m.collision((0,0,-122),(434,434,34))
    obj = m.finish(name,72000)
    # Sviluppo cilindrico dell'impiallacciatura. La vena segue l'anello
    # senza cambiare direzione sul passaggio fra assi della proiezione piana.
    data = obj.data
    uv = data.uv_layers[0].data
    for f, radius, z in veneer:
        start = None
        for i in data.polygons[f].loop_indices:
            p = data.vertices[data.loops[i].vertex_index].co
            a = atan2(p.y,p.x)
            if start is None:
                start = a
            a += tau*round((start-a)/tau)
            uv[i].uv = (a*round(tau*radius/100)/tau, p.z-z/100)
    return obj


if __name__ == "__main__":
    export_static(__file__,build)
