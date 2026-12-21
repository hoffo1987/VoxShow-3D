"""Disposizione ISO italiana e tampografia della tastiera da montaggio.

Le coordinate dei tasti sono in cm sul piano della piastra. I due margini
dell'atlante ospitano le targhe del fondo e del pannello di connessione.
"""

from math import cos, sin, tau

UNIT = 1.905
LEFT = -9.19*UNIT
RIGHT = LEFT+15.38*UNIT
WHEEL = LEFT+14.64*UNIT
ROWS = (-4.985, -3.08, -1.175, .730, 2.635, 4.985)
SIZE = 4096, 2048
DENSITY = 110
BLACK, WHITE, GREEN, ORANGE = "#2a353d", "#eddfc4", "#12595d", "#c54d2d"
IVORY, INK, GOLD = "#fff2d6", "#202933", "#f0bf79"


def keys():
    """Centro, fila, larghezza in passi, legenda e colore della plastica."""
    def row(y, items, start=LEFT):
        x = start
        for item in items:
            if isinstance(item, str):
                w, legend, color = 1., item, WHITE
            else:
                w, legend, color = item
            yield x+w*UNIT/2, ROWS[y], y, w, legend, color
            x += UNIT*w

    yield from row(0, [(1.25, s, BLACK) for s in ("Ctrl", "marchio", "Alt")]
                   + [(6.25, "spazio", WHITE)]
                   + [(1.25, s, GREEN if s == "Fn" else BLACK)
                      for s in ("Alt Gr", "Fn", "menu", "Ctrl")])
    yield from row(1, [(1.25, "maiusc", GREEN), "<>", *"ZXCVBNM", ",;", ".:", "-_",
                       (2.75, "maiusc", GREEN)])
    yield from row(2, [(1.75, "blocco", BLACK), *"ASDFGHJKL", "òç@", "à°#", "ù§"])
    yield from row(3, [(1.5, "tab", GREEN), *"QWERTYUIOP", "èé[{", "+*]}"])
    yield LEFT+14.25*UNIT, (ROWS[2]+ROWS[3])/2, 2, 1.5, "Invio", ORANGE
    yield from row(4, ["\\|", "1!", '2"', "3£", "4$", "5%", "6&", "7/", "8(",
                       "9)", "0=", "'?", "ì^", (2, "indietro", BLACK)])
    yield from row(5, [(1, "Esc", ORANGE)])
    for group in range(3):
        yield from row(5, [(1, "F"+str(4*group+j+1), BLACK if group == 1 else WHITE)
                           for j in range(4)], LEFT+UNIT*(1.4+4.3*group))
    yield from row(5, [(1, "inizio", GREEN), (1, "suona", GREEN), (1, "registra", ORANGE)], RIGHT)
    yield from row(4, [(1, s, BLACK) for s in ("Ins", "Inizio", "Pag↑")], RIGHT)
    yield from row(3, [(1, s, BLACK) for s in ("Canc", "Fine", "Pag↓")], RIGHT)
    yield from row(1, [(1, "↑", GREEN)], RIGHT+UNIT)
    yield from row(0, [(1, s, GREEN) for s in "←↓→"], RIGHT)


def uv(x, y):
    return .5+x*DENSITY/SIZE[0], .5+y*DENSITY/SIZE[1]


def sheet():
    from PIL import Image, ImageDraw
    from serigrafia import typeface
    im = Image.new("RGB", SIZE, BLACK)
    draw = ImageDraw.Draw(im)

    def xy(x, y):
        return round(SIZE[0]/2+x*DENSITY), round(SIZE[1]/2-y*DENSITY)

    def label(x, y, s, h, color=IVORY, face="arialbd"):
        font = typeface(face, round(h*DENSITY))
        # Il punto di riferimento è il centro del disegno, accenti inclusi.
        l, t, r, b = font.getbbox(s)
        a, c = xy(x, y)
        draw.text((a-(l+r)*.5, c-(t+b)*.5), s, font=font, fill=color)

    def block(x, y, w, h, col, radius=0):
        points = [xy(x-w/2, y+h/2), xy(x+w/2, y-h/2)]
        draw.rounded_rectangle(points, round(radius*DENSITY), fill=col)

    def path(x, y, pts, ink, width=.055):
        draw.line([xy(x+u, y+v) for u, v in pts], fill=ink,
                  width=round(width*DENSITY), joint="curve")

    def mark(x, y, ink, scale):
        for i, size in enumerate((.27, .61, .94, .52, 1.07, .71, .31)):
            block(x+(i-3)*.204*scale, y, .122*scale, size*scale, ink, .056*scale)

    def arrow(x, y, angle, ink, k=1):
        for points in (((-.38, 0), (.36, 0)), ((.12, .26), (.38, 0), (.12, -.26))):
            path(x, y, [(k*(u*cos(angle)-v*sin(angle)), k*(u*sin(angle)+v*cos(angle)))
                        for u, v in points], ink, .075*k)

    def transport(x, y, icon, ink, k):
        sign = -1 if icon in ("inizio", "indietro") else 1
        if icon in ("inizio", "fine"):
            block(x+k*sign*.35, y, k*.086, k*.67, ink)
        if icon == "registra":
            block(x, y, .63*k, .63*k, ink, .315*k)
        elif icon == "ferma":
            block(x, y, .58*k, .58*k, ink, .051*k)
        else:
            offset = -.065*k*sign if icon in ("inizio", "fine") else 0
            draw.polygon([xy(x+offset+sign*k*u, y+k*v)
                          for u, v in ((-.23, -.33), (-.23, .33), (.31, 0))], fill=ink)

    def function(x, y, num, ink):
        label(x, y-.213, "F"+str(num), .34, ink)
        y += .212
        if num <= 2:
            r = .083 if num == 1 else .126
            block(x, y, r*2, r*2, ink, r)
            for i in range(8):
                a, b = cos(i*tau/8), sin(i*tau/8)
                path(x, y, [((r+.044)*a, (r+.044)*b), ((r+.11)*a, (r+.11)*b)], ink, .03)
        elif num in (3, 4):
            path(x, y, [(-.12, -.15), (-.2, -.15), (-.2, .15), (-.12, .15)], ink, .035)
            path(x, y, [(.12, -.15), (.2, -.15), (.2, .15), (.12, .15)], ink, .035)
            block(x, y, .19, .035, ink)
            if num == 4:
                block(x, y, .035, .19, ink)
        elif num < 10:
            transport(x, y, ("inizio", "ferma", "suona", "fine", "registra")[num-5], ink, .59)
        else:
            draw.polygon([xy(x+u, y+v) for u, v in ((-.21,.064),(-.116,.064),
                          (.007,.195),(.007,-.195),(-.116,-.064),(-.21,-.064))], fill=ink)
            if num == 10:
                for s in (-1, 1):
                    path(x, y, [(.068, .081*s), (.222, -.081*s)], ink, .036)
            for i in range(num-10):
                a = .095*(i+1)
                path(x, y, [(a*cos(t*.16), a*sin(t*.16)) for t in range(-5, 6)], ink, .033)

    def key(x, y, row, units, text, base):
        w = UNIT*units
        ink = INK if base == WHITE else IVORY
        if text == "Invio":
            # L'angolo rientra di un quarto di passo per lasciare posto a «ù».
            block(x, y+UNIT/2, w, UNIT, base)
            block(x+.125*UNIT, y-UNIT/2, w-.25*UNIT, UNIT+.02, base)
            label(x+.165, y+.866, text, .424, ink)
            path(x+.18, y-.15, [(.32,.43),(.32,-.32),(-.391,-.32)], ink, .083)
            path(x+.18, y-.15, [(-.16,-.084),(-.419,-.32),(-.16,-.556)], ink, .083)
            return
        block(x, y, w, UNIT, base)
        if text == "marchio":
            mark(x, y, GOLD, .693)
        elif text == "menu":
            for j in range(3):
                block(x, y+.202*(j-1), .683, .065, ink, .03)
        elif text == "spazio":
            mark(x, y, GREEN, .62)
            for s in (-1, 1):
                block(x+1.6*s, y, 1.86, .025, "#9d7347")
        elif text == "blocco":
            label(x+.174, y, "Bloc Maiusc", .322, ink)
            block(x-1.018, y, .149, .15, GOLD, .075)
        elif text == "maiusc":
            off = 0 if units < 2 else -.931
            path(x+off, y, [(-.174,-.294),(.174,-.294),(.174,.012),(.378,.012),
                            (0,.336),(-.378,.012),(-.174,.012),(-.174,-.323)], ink, .053)
            if units > 2:
                label(x+.495, y, "Maiusc", .407, ink)
        elif text == "tab":
            for s in (-1, 1):
                arrow(x, y-.195*s, (1-s)*tau/4, ink, .634)
                block(x+.358*s, y-.195*s, .051, .304, ink)
        elif text == "indietro":
            path(x, y, [(-.703, 0),(-.373,.337),(.694,.337),(.694,-.337),
                        (-.373,-.337),(-.721,.018)], ink, .062)
            for s in (-1, 1):
                path(x+.15, y, [(-.171,-.171*s),(.171,.171*s)], ink, .057)
        elif text in ("inizio", "suona", "registra"):
            transport(x, y, text, ink, .99)
        elif text in ("←", "↓", "↑", "→"):
            arrow(x, y, "→↑←↓".index(text)*tau/4, ink, 1)
        elif text.startswith("Pag"):
            label(x-.133, y, "Pag", .339, ink)
            arrow(x+.338, y, tau/4 if text.endswith("↑") else -tau/4, ink, .57)
        elif text.startswith("F") and text[1:].isdigit():
            function(x, y, int(text[1:]), ink)
        elif text in ("Esc", "Alt Gr", "Ctrl", "Alt", "Fn", "Inizio", "Canc", "Fine", "Ins"):
            label(x, y, text, .339 if text in ("Inizio", "Canc") else .407, ink)
        elif len(text) > 1:
            side = .248 if len(text) > 2 else 0
            label(x-side, y+.272, text[1], .437, ink)
            label(x-side, y-.242, text[0], .451, ink)
            for j, char in enumerate(text[2:]):
                label(x+.29, y-.246+j*.53, char, .343, GREEN)
        else:
            label(x, y+.035, text, .622, ink)
            if text == "E":
                label(x+.388, y-.277, "€", .289, GREEN)

    for k in keys():
        key(*k)
    # Tre posti liberi sulla piastra sono riservati alle spie.
    x, y = RIGHT+1.5*UNIT, ROWS[2]
    block(x, y, 5.57, 1.56, BLACK)
    mark(x-1.853, y, GOLD, .653)
    label(x-.044, y+.198, "R E G I A", .292, IVORY)
    label(x-.044, y-.208, "V X    /    8 8", .204, GOLD)
    for i, tag in enumerate(("1", "2", "3")):
        label(x+1.128+i*.505, y-.29, tag, .205)

    # La presa e i selettori condividono una piastrina sul bordo posteriore.
    block(0, 7.813, 6.87, 1.35, BLACK)
    for offset, s in ((-2.172, "RF     USB     BT"), (0., "I           O"), (2.124, "USB-C")):
        label(offset, 8.116, s, .166)
    block(0, -7.89, 15.18, 2.42, BLACK)
    mark(-6.348, -7.871, GOLD, .959)
    label(-3.738, -7.497, "V O X S H O W", .393)
    label(-3.738, -8.245, "REGIA    /    88", .313, GOLD, "consolab")
    block(-1.68, -7.89, .026, 1.28, GOLD)
    label(.84, -7.595, "TASTIERA MECCANICA", .266)
    label(.84, -8.152, "5 V    /    500 mA    •    IT", .253, GOLD)
    for j in range(61):
        if (j*7+j*j//4) % 17 < 12:
            block(3.41+j*.055, -7.65, (.02, .033, .049)[j % 3], .68, IVORY)
    label(5.06, -8.315, "IT  052   000188", .277, IVORY, "consolab")
    return im
