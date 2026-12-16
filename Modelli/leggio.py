"""Piano e cerniere del leggio. Coordinate in cm rispetto al centro del piede."""

from math import cos, radians, sin

from comune import Model


PITCH = 42
C, S = cos(radians(PITCH)), sin(radians(PITCH))
AXLE_HEIGHT = 113
HINGE = (12.4, 6.18)


def local(x, y, z):
    """X a destra, Y verso il diffusore, Z normale alle pagine."""
    return x, y*C-z*S, AXLE_HEIGHT+y*S+z*C


def board_part(m):
    def board(slot, x, y, z, size, radius, roll=0):
        steps = 8 if size[0] > 28 else (5 if size[0] > 5 else 3)
        m.box(slot, local(x, y, z), size, radius, roll, steps, (PITCH, 0, 0))

    return board


def rect(center, size, tilted=True):
    hull = Model()
    if tilted:
        hull.box("MI_Metallo", local(*center), size, rotation=(PITCH, 0, 0))
    else:
        hull.box("MI_Metallo", center, size)
    return hull


def cylinder(start, end, radius):
    hull = Model()
    hull.rod("MI_Metallo", start, end, radius, 20)
    return hull


def finish(m, name, hulls, limit):
    for i, part in enumerate(hulls):
        part.finish(f"UCX_{name}_{i:02}", 96).data.materials.clear()
    return m.finish(name, limit)
