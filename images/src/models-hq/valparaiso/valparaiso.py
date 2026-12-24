# Valparaíso in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres with north up and seen from the
# south-west, drawn nearer together: one of the port's steep hills crowded with houses clad in corrugated iron painted
# every colour, the iron's ribs standing out on their fronts and sides, white corner boards and fascias, windows set
# deep in white frames with their sashes, sills and hoods, doors, balconies with iron railings, corrugated roofs
# (lean-to or gabled, with eaves and ridge caps) stepping up the slope in a mix of heights; an ascensor's two cars
# (framed windows, panels, belt rail, roof, chassis and wheels) on their inclined tracks (sleepers, rails, cable and
# rollers) on a stone ramp with its parapets, from the station in the lower town to the upper station with the
# lookout and its railings; a stairway with its walls and handrails; groups of trees and shrubs between the houses;
# the lower town's old commercial buildings on the street (arcaded shopfronts between pilasters, string courses,
# framed windows, balconies, cornices and balustrades) and the Reloj Turri, its tower with quoins, framed windows,
# mouldings, framed clock faces with their rims, marks and hands, its drum, ribbed dome and lantern; the street with
# its kerbs and a green and cream trolleybus (pillars and glass, doors, windscreen, grille, lamps, wheels with hubs,
# its poles up to the overhead wires on their posts); the promenade along the quay with palms (real fronds), lamps
# and benches; the seawall with its coping and bollards; a pier on piles with railings; launches and fishing boats
# with real hulls on the harbour; people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P valparaiso.py -- valparaiso-1024.png 1024 valparaiso.blend [samples]
import itertools, math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
PL = Plan(0.033, origin=(0.0, 4.0))
S = PL.S
UID = itertools.count()
rng = random.Random(1536)


def nm(prefix):
    return f'{prefix}{next(UID)}'


# ------------------------------------------------------------------ the plan, in metres (x east, y north, the sea to the south)
SEA = -0.6                                          # the harbour's level under the turf's top
YQ, YK, YS, YF, YB = -21.5, -17.2, -10.6, -9.4, -2.5   # the quay's edge, the promenade's kerb, the far kerb, the lower town's fronts, backs
Y0, Y1 = -2.5, 38.0                                 # the hill's foot and brow
AX, SX = 6.5, 13.8                                  # the ascensor's middle, the stairway's
TA, TB = -3.0, 27.0                                 # the ascensor's track, foot and head
BUS_Y = -14.0
RIB = 0.13                                          # the corrugated iron's ribs: how far they stand out, their pitch
PITCH = 0.5


def sdbox(xm, ym, x0, y0, x1, y1, r):
    """The signed distance from a box with rounded corners (below 0 inside)."""
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    dx, dy = abs(xm - cx) - hx, abs(ym - cy) - hy
    return math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0) - r


def hill(xm, ym):
    """The hill rising steeply behind the lower town, falling back to the turf short of the rim."""
    hh = 27.0 + 3.0 * math.sin(xm / 9.0 + 0.6) + 1.2 * scenery._nz(xm * 0.07, ym * 0.07, 2.4)
    t = sst(Y0, Y1, ym + 1.5 * math.sin(xm / 7.0 + 1.1))
    return hh * t * (1.0 - sst(PL.reach - 15.0, PL.reach - 3.0, PL.r(xm, ym)))


ZA, ZB = 0.35, hill(AX, TB)


def tz(ym):
    """The track's height at ym."""
    return ZA + (ZB - ZA) * (ym - TA) / (TB - TA)


def ground_m(xm, ym):
    """The ground's height in metres: the harbour, the flat lower town, the hill; a cutting for the ascensor's ramp and
    a level shelf for its upper station and the lookout."""
    if ym < YQ - 0.3:
        return SEA
    h = hill(xm, ym)
    if TA - 3.0 < ym < TB + 1.0:
        w = (1.0 - sst(0.0, 3.0, abs(xm - AX) - 3.4)) * sst(TA - 3.0, TA - 1.0, ym)
        h += (max(0.0, tz(min(ym, TB)) - 1.1) - h) * w
    w = 1.0 - sst(0.0, 4.0, sdbox(xm, ym, AX - 12.8, TB - 2.4, AX + 5.0, TB + 6.5, 1.0))
    return h + (ZB - 0.3 - h) * w


class Site:
    """The harbour's water, the promenade's flags, the street, the lower town's pavement and the bare earth by the
    ascensor and the stairway."""
    order = 0

    def __init__(self, land_):
        self.sea = land_.mat(M['water'])
        self.flags = land_.mat(ashlar('vpFlags', '#c2baa9', '#9a9384', '#b8b09f', 1.2, 1.2, S))
        self.asphalt = land_.mat(material('vpAsphalt', '#5c5e60', 0.85, vary='#545659', vary_scale=1.0 / (3.0 * S), bump=0.15, bump_scale=1.0 / (0.2 * S)))
        self.walk = land_.mat(ashlar('vpWalk', '#cdc5b3', '#a59d8d', '#c3bba9', 0.6, 0.6, S))
        self.earth = land_.mat(material('vpEarth', '#a08c66', 0.92, vary='#917d58', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        xm, ym = x / S + PL.ox, y / S + PL.oy
        if ym < YQ - 0.25:
            return self.sea
        if math.hypot(x, y) > scenery.RIM_IN or PL.r(xm, ym) > PL.reach - 3.2 + 0.8 * scenery._nz(x * 3.0, y * 3.0, 1.3):
            return None                                               # grass at the rim: the street and the walks stop short of it
        if ym < YK:
            return self.flags
        if ym < YS:
            return self.asphalt
        if ym < YB + 0.6 + 0.4 * scenery._nz(x * 3.0, y * 3.0, 4.4):
            return self.walk
        if (abs(xm - AX) < 4.6 + 0.8 * nzv and ym < TB) or (abs(xm - SX) < 1.9 + 0.8 * nzv and ym < Y1):
            return self.earth
        return None

    def clear(self, x, y, r):
        return True

    def dress(self):
        """Nothing to lay: the water, flags, street and earth are their colours."""


land = Land(base=lambda x, y: ground_m(x / S + PL.ox, y / S + PL.oy) * S, grass=('#7d9446', '#88a04e'))
land.add(Site(land))
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ materials
def mat(name, base, rough=0.6, vary_k=0.92, scale=2.0, bump=0.0, metallic=0.0):
    return material('vp' + name, base, rough, vary=scenery._shade(base, vary_k), vary_scale=1.0 / (scale * S), bump=bump,
                    bump_scale=1.0 / (0.15 * S), metallic=metallic)


WALL_C = ('#e8b92a', '#2f6fc0', '#e0558c', '#3fa25c', '#ee7d20', '#7d4fb0', '#dc5a40', '#2fb0a8', '#f2e2b4', '#94c03a')
ROOF_C = ('#8e9399', '#a2593b', '#6f8f96', '#7d8a5c', '#b3aa9c')
PLASTER_C = ('#ead39a', '#e0a646', '#86b1cf', '#e3876a', '#9dc488')
ROLES = {f'wall{k}': mat(f'Wall{k}', c) for k, c in enumerate(WALL_C)}
ROLES.update({f'roof{k}': mat(f'Roof{k}', c, 0.42, 0.88, 1.5, metallic=0.35) for k, c in enumerate(ROOF_C)})
ROLES.update({f'plaster{k}': mat(f'Plaster{k}', c, 0.75, 0.95, bump=0.05) for k, c in enumerate(PLASTER_C)})
ROLES.update({
    'trim': mat('Trim', '#f3efe6', 0.6, 0.96), 'glass': mat('Glass', '#34414c', 0.3, 0.88), 'dark': material('vpDark', '#26231f', 0.85),
    'door': mat('Door', '#5b3d26', 0.65, 0.88, 0.3), 'conc': cavity(mat('Conc', '#bdb8ad', 0.85, 0.94, 1.0, bump=0.15), 0.015, 0.55),
    'stone': cavity(ashlar('vpStone', '#a49c8d', '#7c7569', '#989081', 0.9, 0.45, S), 0.02, 0.5),
    'iron': mat('Iron', '#2f3133', 0.5, 0.9, metallic=0.5), 'rail': mat('Rail', '#6a6c6f', 0.35, 0.92, metallic=0.8),
    'sleeper': mat('Sleeper', '#6b4a30', 0.85, 0.85, 0.3), 'plasterT': mat('PlasterT', '#efe4c8', 0.7, 0.95), 'recess': mat('Recess', '#dccfae', 0.75),
    'tin': cavity(banded(mat('Tin', '#8a8f94', 0.45, 0.92, metallic=0.3), 'X', 40.0, strength=0.25), 0.015, 0.6),
    'lead': mat('Lead', '#59626a', 0.45, 0.9, metallic=0.3), 'carYellow': mat('CarYellow', '#e3b234', 0.5), 'carBlue': mat('CarBlue', '#3a86b0', 0.5),
    'carRoof': mat('CarRoof', '#5f6366', 0.5), 'busGreen': mat('BusGreen', '#3d7a4e', 0.4), 'busCream': mat('BusCream', '#efe6cf', 0.45),
    'chrome': mat('Chrome', '#c3c6c9', 0.25, 0.95, metallic=0.9), 'lampGlass': mat('LampGlass', '#f6ecc8', 0.3, 0.96),
    'frond': mat('Frond', '#4d7d34', 0.75, 0.85, 0.5), 'frond2': mat('Frond2', '#5e8e3c', 0.75, 0.85, 0.5), 'palmBase': mat('PalmBase', '#7a5a38', 0.85),
    'hullBlue': mat('HullBlue', '#2f6fb0', 0.45), 'hullWhite': mat('HullWhite', '#f0ece2', 0.45), 'hullYellow': mat('HullYellow', '#e0b23a', 0.45),
    'hullTeal': mat('HullTeal', '#2f8a7a', 0.45), 'deck': mat('Deck', '#a87d52', 0.7, 0.85, 0.3), 'cabin': mat('Cabin', '#f4f1ea', 0.5),
    'canopy': mat('Canopy', '#e8e1cf', 0.7), 'bench': mat('Bench', '#8a5f3a', 0.7, 0.85, 0.3)})
IRON, DIAL, LEAD, TRUNK, TYRE = ROLES['iron'], mat('Dial', '#f6f3ea', 0.4, 0.98), ROLES['lead'], M['trunk'], mat('Tyre', '#202122', 0.8)


# ------------------------------------------------------------------ helpers: frames, set-in windows, corrugated walls and roofs
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def octagon(cx, cy, r):
    return [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def frame(role, x, y, nx, ny, u0, z0, u1, z1, t, d1):
    """A rectangular frame t wide standing d1 proud of a wall: four bars round (u0, z0)-(u1, z1)."""
    for a, b, c, d in ((u0 - t, z0 - t, u1 + t, z0), (u0 - t, z1, u1 + t, z1 + t), (u0 - t, z0, u0, z1), (u1, z0, u1 + t, z1)):
        K.relief(role, x, y, nx, ny, -0.1, d1, quad(a, b, c, d))


def arch(role, x, y, z, nx, ny, wo, ho, wi, hi, d1, shape='round'):
    K.relief(role, x, y, nx, ny, -0.15, d1, [(u, z + v) for u, v in K.arch_band(wo, ho, wi, hi, shape)])


def setwin(x, y, nx, ny, z, w, h, off, door=False):
    """A window (or a door) set deep in its white frame on a wall whose face (or whose ribs) stand `off` out: the
    frame standing well proud, the glass far back inside it, the sash bars between, the sill and a little hood."""
    t = 0.17
    frame('trim', x, y, nx, ny, -w / 2, z, w / 2, z + h, t, off + 0.26)
    K.relief('door' if door else 'glass', x, y, nx, ny, -0.1, off + 0.04, quad(-w / 2, z, w / 2, z + h))
    if door:
        K.relief('door', x, y, nx, ny, -0.1, off + 0.1, quad(-w / 2 + 0.12, z + 0.25, w / 2 - 0.12, z + h * 0.45))
        K.relief('door', x, y, nx, ny, -0.1, off + 0.1, quad(-w / 2 + 0.12, z + h * 0.55, w / 2 - 0.12, z + h - 0.15))
    else:
        K.relief('trim', x, y, nx, ny, -0.1, off + 0.13, quad(-0.04, z, 0.04, z + h))
        K.relief('trim', x, y, nx, ny, -0.1, off + 0.13, quad(-w / 2, z + 0.6 * h - 0.04, w / 2, z + 0.6 * h + 0.04))
        K.relief('trim', x, y, nx, ny, -0.1, off + 0.42, quad(-w / 2 - t - 0.1, z - t - 0.12, w / 2 + t + 0.1, z - t + 0.03))
    K.relief('trim', x, y, nx, ny, -0.1, off + 0.36, quad(-w / 2 - t - 0.12, z + h + t, w / 2 + t + 0.12, z + h + t + 0.16))


def ribs(a, b, out):
    """Points along a wall from a to b, its corrugations standing out along `out`."""
    (ax, ay), (bx, by) = a, b
    n = max(1, int(round(math.hypot(bx - ax, by - ay) / PITCH)))
    pts = []
    for j in range(n):
        for f, o in ((0.0, 0.0), (0.18, RIB), (0.52, RIB), (0.7, 0.0)):
            t = (j + f) / n
            pts.append((ax + (bx - ax) * t + out[0] * o, ay + (by - ay) * t + out[1] * o))
    return pts


def clad(role, x0, y0, x1, y1, z0, z1):
    """A block clad in corrugated iron on its front (south) and west side, the ribs standing out in real depth."""
    K.solid(role, ribs((x0, y1), (x0, y0), (-1.0, 0.0)) + ribs((x0, y0), (x1, y0), (0.0, -1.0)) + [(x1, y0), (x1, y1)], z0, z1)
    e = RIB + 0.08
    for bx0, by0, bx1, by1 in ((x0 - e, y0 - e, x0 + 0.24, y0 + 0.24), (x1 - 0.24, y0 - e, x1 + 0.04, y0 + 0.24), (x0 - e, y1 - 0.24, x0 + 0.24, y1)):
        K.box('trim', bx0, by0, bx1, by1, z0, z1)                                       # the corner boards
    K.box('trim', x0 - e, y0 - e, x1 + 0.04, y0 + 0.2, z1 - 0.28, z1)                    # the fascias
    K.box('trim', x0 - e, y0, x0 + 0.2, y1, z1 - 0.28, z1)


def panel(role, e0, e1, v, thick=0.09, rib=0.1, pitch=0.42):
    """A corrugated roof sheet, its eave from e0 to e1 (x, y, z in metres), running up v to its top edge; its ribs run
    down the slope and stand out of it, and show their profile at the eave."""
    ex, ey, ez = e1[0] - e0[0], e1[1] - e0[1], e1[2] - e0[2]
    nx_, ny_, nz_ = ey * v[2] - ez * v[1], ez * v[0] - ex * v[2], ex * v[1] - ey * v[0]
    nl = math.sqrt(nx_ * nx_ + ny_ * ny_ + nz_ * nz_) * (1.0 if nz_ > 0.0 else -1.0)
    nx_, ny_, nz_ = nx_ / nl, ny_ / nl, nz_ / nl
    n = max(1, int(round(math.sqrt(ex * ex + ey * ey + ez * ez) / pitch)))
    prof = [(0.0, -thick), (1.0, -thick)]
    for j in range(n - 1, -1, -1):
        prof += [((j + f) / n, o) for f, o in ((1.0, 0.0), (0.82, rib), (0.48, rib), (0.3, 0.0))]
    prof.append((0.0, 0.0))
    bm = K.bm(role)
    rings = [[bm.verts.new(PL.p(e0[0] + ex * t + nx_ * o + k * v[0], e0[1] + ey * t + ny_ * o + k * v[1], e0[2] + ez * t + nz_ * o + k * v[2]))
              for t, o in prof] for k in (0, 1)]
    add_prism(bm, rings[0], rings[1])


def roof(kind, role, wall, x0, y0, x1, y1, zt, ov=0.45):
    """A corrugated roof with its eaves on a block: 'shed' (a lean-to rising up the hill), 'gableX' (its ridge along
    the hill) or 'gableY' (its gable to the sea, a round window in it)."""
    e = ov + RIB
    if kind == 'shed':
        rise = 0.9
        sl = rise / (y1 - y0)
        panel(role, (x0 - e, y0 - e, zt - e * sl), (x1 + ov, y0 - e, zt - e * sl), (0.0, y1 - y0 + e + ov, rise + (e + ov) * sl))
        K.prism_x(wall, x0, x1, [(y0, zt), (y1, zt), (y1, zt + rise)])
    elif kind == 'gableX':
        rise, ym, hd = 1.3, (y0 + y1) / 2, (y1 - y0) / 2
        sl = rise / hd
        panel(role, (x0 - e, y0 - e, zt - e * sl), (x1 + ov, y0 - e, zt - e * sl), (0.0, hd + e, rise + e * sl))
        panel(role, (x1 + ov, y1 + ov, zt - ov * sl), (x0 - e, y1 + ov, zt - ov * sl), (0.0, -hd - ov, rise + ov * sl))
        K.prism_x(wall, x0, x1, [(y0, zt), (y1, zt), (ym, zt + rise)])
        K.prism_x(role, x0 - e, x1 + ov, [(ym - 0.24, zt + rise - 0.02), (ym + 0.24, zt + rise - 0.02), (ym, zt + rise + 0.17)])
    else:
        rise, xm, hw = 1.5, (x0 + x1) / 2, (x1 - x0) / 2
        sl = rise / hw
        panel(role, (x0 - e, y1 + ov, zt - e * sl), (x0 - e, y0 - e, zt - e * sl), (hw + e, 0.0, rise + e * sl))
        panel(role, (x1 + ov, y0 - e, zt - ov * sl), (x1 + ov, y1 + ov, zt - ov * sl), (-hw - ov, 0.0, rise + ov * sl))
        K.prism_y(wall, y0, y1, [(x0, zt), (x1, zt), (xm, zt + rise)])
        K.prism_y(role, y0 - e, y1 + ov, [(xm - 0.24, zt + rise - 0.02), (xm + 0.24, zt + rise - 0.02), (xm, zt + rise + 0.17)])
        K.relief('trim', xm, y0, 0.0, -1.0, -0.1, 0.24, [(0.42 * math.cos(k * math.pi / 8), zt + 0.62 + 0.42 * math.sin(k * math.pi / 8)) for k in range(16)])
        K.relief('glass', xm, y0, 0.0, -1.0, -0.1, 0.27, [(0.26 * math.cos(k * math.pi / 8), zt + 0.62 + 0.26 * math.sin(k * math.pi / 8)) for k in range(16)])


# ------------------------------------------------------------------ the houses on the hill
def house(x0, y0, x1, y1, storeys, west):
    """A house clad in corrugated iron on its concrete footing, stepping down the slope: its windows set in white
    frames, a door, maybe a balcony, its roof."""
    k = rng.randrange(len(WALL_C))
    wall = f'wall{k}'
    fr = [ground_m(x, y0) for x in (x0, (x0 + x1) / 2, x1)]
    zf = min(fr + [ground_m(x0, y1), ground_m(x1, y1)]) - 0.6
    zp = max(fr) + 0.35
    zt = zp + storeys * 2.7 + 0.3
    K.box('conc', x0 - 0.18, y0 - 0.18, x1 + 0.12, y1, zf, zp)
    clad(wall, x0, y0, x1, y1, zp, zt)
    w = x1 - x0
    n = max(1, int((w - 0.6) / 1.75))
    bal = rng.randrange(1, storeys) if storeys > 1 and rng.random() < 0.45 else 0
    for s in range(storeys):
        zf_ = zp + 2.7 * s
        for i in range(n):
            xc = x0 + w * (i + 0.5) / n
            if s == 0 and i == n // 2:
                setwin(xc, y0, 0.0, -1.0, zp + 0.05, 0.95, 2.1, RIB, door=True)
                K.box('conc', xc - 0.8, y0 - 1.0, xc + 0.8, y0, zf, zp + 0.02)
            elif s == bal:
                setwin(xc, y0, 0.0, -1.0, zf_ + 0.3, 0.9, 2.0, RIB)
            else:
                setwin(xc, y0, 0.0, -1.0, zf_ + 0.9, 0.9, 1.3, RIB)
        if s == bal and bal:
            K.balcony((x0 + x1) / 2, y0 - RIB, zf_ + 0.22, w - 1.0, 0.0, -1.0, depth=0.95, slab='trim', rail='iron')
        if west:
            m = max(1, int((y1 - y0 - 1.0) / 2.2))
            for j in range(m):
                yc = y0 + (y1 - y0) * (j + 0.5) / m
                if zf_ + 0.9 > ground_m(x0, yc + 0.6) + 0.4:
                    setwin(x0, yc, -1.0, 0.0, zf_ + 0.9, 0.9, 1.3, RIB)
    roof(rng.choice(('shed', 'shed', 'gableX', 'gableY')), f'roof{rng.randrange(len(ROOF_C))}', wall, x0, y0, x1, y1, zt)
    return (x0, y0, x1, y1)


HOUSES = []
KEEP_OUT = [(AX - 5.2, YB, AX + 5.2, TB + 7.5), (SX - 2.3, YB, SX + 2.3, Y1 + 9.0), (AX - 13.6, TB - 5.0, AX + 6.0, TB + 7.6)]
for yc, top in ((4.2, 3), (9.4, 3), (14.6, 3), (19.8, 3), (25.0, 2), (30.2, 2), (35.4, 2)):
    x, last = -PL.reach, -1e9
    while x < PL.reach:
        w, d = rng.uniform(4.4, 6.6), rng.uniform(4.4, 5.2)
        y0 = yc - d / 2 + rng.uniform(-0.7, 0.7)
        corners = [(x, y0), (x + w, y0), (x, y0 + d), (x + w, y0 + d)]
        ok = all(PL.r(cx, cy) < PL.reach - 6.0 for cx, cy in corners)
        ok = ok and not any(a - 0.5 < x + w and x < c + 0.5 and b < y0 + d and y0 < e for a, b, c, e in KEEP_OUT)
        if ok and rng.random() < 0.95:
            HOUSES.append(house(x, y0, x + w, y0 + d, rng.randint(2, top), x - last > 1.0))
            last = x + w
        x += w + rng.uniform(0.25, 1.0)


# ------------------------------------------------------------------ the ascensor: its ramp, tracks, cars and stations
K.prism_x('stone', AX - 3.2, AX + 3.2, [(TA, -0.8), (TB, ZB - 3.0), (TB, ZB - 0.05), (TA, ZA - 0.05)])
for x in (AX - 3.35, AX + 2.95):                                                       # the ramp's parapets
    K.prism_x('conc', x, x + 0.4, [(TA + 1.0, tz(TA + 1.0) - 0.1), (TB, ZB - 0.1), (TB, ZB + 0.45), (TA + 1.0, tz(TA + 1.0) + 0.45)])
for tx in (AX - 1.45, AX + 1.45):
    y = TA + 0.4
    while y < TB - 0.3:
        K.prism_x('sleeper', tx - 0.85, tx + 0.85, [(y - 0.15, tz(y - 0.15) - 0.05), (y + 0.15, tz(y + 0.15) - 0.05), (y + 0.15, tz(y + 0.15) + 0.13),
                                                  (y - 0.15, tz(y - 0.15) + 0.13)])
        if int((y - TA) / 0.75) % 4 == 0:
            K.prism_x('iron', tx - 0.12, tx + 0.12, [(y - 0.12, tz(y - 0.12) + 0.13), (y + 0.12, tz(y + 0.12) + 0.13), (y + 0.12, tz(y + 0.12) + 0.24),
                                                    (y - 0.12, tz(y - 0.12) + 0.24)])
        y += 0.75
    for rx in (tx - 0.55, tx + 0.55):
        K.prism_x('rail', rx - 0.07, rx + 0.07, [(TA, ZA + 0.13), (TB, ZB + 0.13), (TB, ZB + 0.3), (TA, ZA + 0.3)])
    K.prism_x('iron', tx - 0.04, tx + 0.04, [(TA, ZA + 0.24), (TB, ZB + 0.24), (TB, ZB + 0.3), (TA, ZA + 0.3)])    # the cable


def side_quad(role, x, nx, yc, ya, yb, dz0, dz1, d1):
    """A shape on a car's side (its face at x, normal (nx, 0)), running parallel to the track from ya to yb."""
    K.relief(role, x, yc, nx, 0.0, -0.05, d1, [((ya - yc) * nx, tz(ya) + dz0), ((yb - yc) * nx, tz(yb) + dz0), ((yb - yc) * nx, tz(yb) + dz1),
                                             ((ya - yc) * nx, tz(ya) + dz1)])


def car(tx, yc, role):
    """An ascensor car: its chassis and wheels on the rails, its body standing level along the slope, framed windows
    over panels and a belt rail, its downhill end with windows and a lamp, its roof with eaves."""
    ln, hc, hw = 4.6, 2.5, 1.05
    ya, yb = yc - ln / 2, yc + ln / 2
    K.prism_x('iron', tx - 0.8, tx + 0.8, [(ya + 0.2, tz(ya + 0.2) + 0.62), (yb - 0.2, tz(yb - 0.2) + 0.62), (yb - 0.2, tz(yb - 0.2) + 0.84),
                                          (ya + 0.2, tz(ya + 0.2) + 0.84)])
    for yy in (ya + 0.8, yb - 0.8):
        for rx in (tx - 0.55, tx + 0.55):
            cylinder(nm('vpCarWheel'), IRON, 0.24 * S, 0.14 * S, (0.0, 0.0, 0.0), segs=14,
                     matrix=Matrix.Translation(PL.p(rx - 0.07, yy, tz(yy) + 0.54)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    K.prism_x(role, tx - hw, tx + hw, [(ya, tz(ya) + 0.84), (yb, tz(yb) + 0.84), (yb, tz(yb) + 0.84 + hc), (ya, tz(ya) + 0.84 + hc)])
    xs = tx - hw
    side_quad('trim', xs, -1.0, yc, ya, yb, 1.55, 1.68, 0.1)                            # the belt rail
    for j in range(3):
        w0 = ya + 0.3 + 1.37 * j
        w1 = w0 + 1.15
        side_quad('glass', xs, -1.0, yc, w0, w1, 1.8, 2.85, 0.03)
        for a, b, c, d in ((w0 - 0.1, w1 + 0.1, 1.7, 1.8), (w0 - 0.1, w1 + 0.1, 2.85, 2.95), (w0 - 0.1, w0, 1.8, 2.85), (w1, w1 + 0.1, 1.8, 2.85)):
            side_quad('trim', xs, -1.0, yc, a, b, c, d, 0.17)
        side_quad(role, xs, -1.0, yc, w0 + 0.05, w1 - 0.05, 0.35, 1.35, 0.07)          # the panels under it
    zl = tz(ya) + 0.84
    for u in (-0.5, 0.5):
        frame('trim', tx + u, ya, 0.0, -1.0, -0.33, zl + 1.0, 0.33, zl + 2.0, 0.1, 0.17)
        K.relief('glass', tx + u, ya, 0.0, -1.0, -0.05, 0.03, quad(-0.33, zl + 1.0, 0.33, zl + 2.0))
    K.relief('trim', tx, ya, 0.0, -1.0, -0.05, 0.1, quad(-hw, zl + 0.85, hw, zl + 0.97))
    K.blob('lampGlass', tx, ya - 0.08, zl + 2.25, 0.14)
    K.prism_x('carRoof', tx - hw - 0.2, tx + hw + 0.2, [(ya - 0.3, tz(ya - 0.3) + 0.84 + hc), (yb + 0.3, tz(yb + 0.3) + 0.84 + hc),
                                                       (yb + 0.3, tz(yb + 0.3) + 1.04 + hc), (ya - 0.3, tz(ya - 0.3) + 1.04 + hc)])
    K.prism_x('carRoof', tx - 0.75, tx + 0.75, [(ya, tz(ya) + 1.04 + hc), (yb, tz(yb) + 1.04 + hc), (yb, tz(yb) + 1.2 + hc), (ya, tz(ya) + 1.2 + hc)])


car(AX - 1.45, TA + 0.7 * (TB - TA), 'carYellow')
car(AX + 1.45, TA + 0.44 * (TB - TA), 'carBlue')


# ------------------------------------------------------------------ the lower town: the old commercial buildings, the lower station, the Turri
def balustrade(ol, z, west):
    """A balustrade along a roof's edge on the front (and the west side): its base, balusters, rail and pedestals."""
    inner = offset_outline(ol, -0.3)
    K.band('trim', inner, z, z + 0.25, 0.3)
    K.band('trim', inner, z + 0.8, z + 1.0, 0.3)
    (x0, y0), (x1, y1) = ol[0], ol[2]
    runs = [((x0, y0 + 0.15), (x1, y0 + 0.15))] + ([((x0 + 0.15, y0), (x0 + 0.15, y1))] if west else [])
    for (ax, ay), (bx, by) in runs:
        n = int(math.hypot(bx - ax, by - ay) / 0.4)
        for i in range(1, n):
            px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            K.box('trim', px - 0.08, py - 0.08, px + 0.08, py + 0.08, z + 0.25, z + 0.8)
    for px, py in ol:
        K.box('trim', px - 0.3, py - 0.3, px + 0.3, py + 0.3, z, z + 1.15)


def town_block(x0, x1, storeys, role, west):
    """One of the lower town's old commercial buildings: its arcade of shopfronts between pilasters, string courses,
    windows set in frames with hoods, balcony doors, its cornice and balustrade, a low tin roof behind."""
    y0, y1 = YF, YB
    top = 4.4 + 3.4 * (storeys - 1) + 0.9
    ol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(role, x0, y0, x1, y1, -0.5, top)
    K.plinth('stone', ol, h=0.6, out=0.2)
    n = max(2, int((x1 - x0) / 3.0))
    bw = (x1 - x0) / n
    for i in range(n + 1):
        K.relief('trim', x0 + bw * i, y0, 0.0, -1.0, -0.1, 0.32, quad(-0.32, 0.6, 0.32, 4.15))
    for i in range(n):
        xc = x0 + bw * (i + 0.5)
        arch('trim', xc, y0, 0.6, 0.0, -1.0, bw - 0.9, 3.25, bw - 1.5, 2.95, 0.28)
        K.opening('glass' if i % 2 else 'dark', xc, y0, 0.6, bw - 1.5, 2.95, 0.0, -1.0, 'round', 0.08)
        for f in range(1, storeys):
            zf = 4.4 + 3.4 * (f - 1)
            if f == 1:
                K.balcony(xc, y0, zf + 0.15, bw - 0.9, 0.0, -1.0, depth=0.8, slab='trim', rail='iron')
                setwin(xc, y0, 0.0, -1.0, zf + 0.25, 1.15, 2.3, 0.0)
            else:
                setwin(xc, y0, 0.0, -1.0, zf + 0.85, 1.05, 1.8, 0.0)
    if west:
        for f in range(1, storeys):
            for yc in (y0 + 1.8, y0 + 5.0):
                setwin(x0, yc, -1.0, 0.0, 4.4 + 3.4 * (f - 1) + 0.85, 1.05, 1.8, 0.0)
    for f in range(1, storeys):
        K.string_course('trim', ol, 4.4 + 3.4 * (f - 1), out=0.22, h=0.32)
    K.cornice('trim', ol, top, out=0.85, h=0.9)
    balustrade(ol, top, west)
    K.hip('tin', x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, top - 0.1, 1.5, over=0.0)


for x0, x1, storeys, k, west in ((-36.0, -29.2, 2, 2, True), (-17.0, -9.4, 3, 3, False), (-8.9, 1.6, 2, 4, False), (16.4, 24.8, 3, 1, True),
                                 (25.3, 33.8, 2, 0, False)):
    town_block(x0, x1, storeys, f'plaster{k}', west)

# the Turri building and its clock tower
town_block(-28.8, -17.4, 3, 'plasterT', False)
TCX, TW, T0Y, T1Y = -23.0, 2.3, YF - 0.8, YF + 3.8
TCY = (T0Y + T1Y) / 2
TOL = [(TCX - TW, T0Y), (TCX + TW, T0Y), (TCX + TW, T1Y), (TCX - TW, T1Y)]
K.box('plasterT', TCX - TW, T0Y, TCX + TW, T1Y, -0.5, 21.0)
K.plinth('stone', TOL, h=0.7, out=0.25)
for z in (4.4, 7.8, 11.2, 14.6, 16.4):
    K.string_course('trim', TOL, z, out=0.25, h=0.34)
for u in (-TW + 0.3, TW - 0.3):                                                          # the quoins up its corners
    for zq in range(1, 17):
        wq = 0.62 if zq % 2 else 0.42
        K.relief('trim', TCX, T0Y, 0.0, -1.0, -0.1, 0.2, quad(u - wq / 2, zq - 0.45, u + wq / 2, zq + 0.4))
arch('trim', TCX, T0Y, 0.7, 0.0, -1.0, 2.6, 3.8, 1.9, 3.4, 0.35)
K.opening('door', TCX, T0Y, 0.7, 1.9, 3.4, 0.0, -1.0, 'round', 0.12)
for z in (5.0, 8.4, 11.8):
    arch('trim', TCX, T0Y, z, 0.0, -1.0, 1.7, 2.6, 1.05, 2.25, 0.34)
    K.opening('glass', TCX, T0Y, z, 1.05, 2.25, 0.0, -1.0, 'round', 0.08)
    K.relief('trim', TCX, T0Y, 0.0, -1.0, -0.1, 0.45, quad(-0.95, z - 0.3, 0.95, z))
K.relief('trim', TCX, T0Y, 0.0, -1.0, -0.1, 0.3, [(0.55 * math.cos(k * math.pi / 8), 15.6 + 0.55 * math.sin(k * math.pi / 8)) for k in range(16)])
K.relief('glass', TCX, T0Y, 0.0, -1.0, -0.1, 0.33, [(0.33 * math.cos(k * math.pi / 8), 15.6 + 0.33 * math.sin(k * math.pi / 8)) for k in range(16)])
for nx, ny, bx, by in ((0.0, -1.0, TCX, T0Y), (-1.0, 0.0, TCX - TW, TCY)):            # the clock faces in their frames
    tx_, ty_ = -ny, nx
    frame('trim', bx, by, nx, ny, -1.65, 16.95, 1.65, 20.25, 0.25, 0.36)
    K.relief('recess', bx, by, nx, ny, -0.1, 0.05, quad(-1.65, 16.95, 1.65, 20.25))
    for su in (-1.33, 1.33):
        for zc in (17.27, 19.93):
            K.blob('trim', bx + tx_ * su + nx * 0.08, by + ty_ * su + ny * 0.08, zc, 0.2, 1.0)
    m = Matrix.Translation(PL.p(bx, by, 18.6)) @ Matrix.Rotation(math.atan2(ny, nx), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(nm('vpDial'), DIAL, 1.3 * S, 0.3 * S, (0.0, 0.0, 0.0), segs=40, matrix=m)
    annulus(nm('vpDialRim'), IRON, 1.45 * S, 1.22 * S, 0.0, 0.42 * S, segs=40, matrix=m)
    for k in range(12):
        a = k * math.pi / 6
        K.blob('iron', bx + nx * 0.32 + tx_ * 1.05 * math.sin(a), by + ny * 0.32 + ty_ * 1.05 * math.sin(a), 18.6 + 1.05 * math.cos(a), 0.08, 1.0)
    hc = (bx + nx * 0.36, by + ny * 0.36)
    bar(nm('vpHand'), IRON, PL.p(hc[0], hc[1], 18.6), PL.p(hc[0] + tx_ * 0.35, hc[1] + ty_ * 0.35, 19.3), 0.11 * S)
    bar(nm('vpHand'), IRON, PL.p(hc[0], hc[1], 18.6), PL.p(hc[0] - tx_ * 0.95, hc[1] - ty_ * 0.95, 18.95), 0.08 * S)
K.cornice('trim', TOL, 21.0, out=0.7, h=0.8)
for px, py in TOL:                                                                       # the urns on its corners
    K.box('trim', px - 0.28, py - 0.28, px + 0.28, py + 0.28, 21.0, 21.7)
    K.blob('trim', px, py, 22.0, 0.3, 0.8)
K.solid('plasterT', octagon(TCX, TCY, 2.0), 21.0, 22.3)
K.band('trim', octagon(TCX, TCY, 2.0), 22.0, 22.3, 0.2)
for j in (4, 5):
    a = j * math.pi / 4
    ap = 2.0 * math.cos(math.pi / 8)
    arch('trim', TCX + ap * math.cos(a), TCY + ap * math.sin(a), 21.15, math.cos(a), math.sin(a), 0.75, 0.95, 0.45, 0.8, 0.2)
    K.opening('dark', TCX + ap * math.cos(a), TCY + ap * math.sin(a), 21.15, 0.45, 0.8, math.cos(a), math.sin(a), 'round', 0.08)
DOME = ((2.15, 0.0), (2.1, 0.5), (1.85, 1.3), (1.35, 2.1), (0.75, 2.6), (0.4, 2.75))
lathe('vpTurriDome', LEAD, [(r * S, z * S) for r, z in DOME], PL.p(TCX, TCY, 22.3), segs=32, smooth=True)
for k in range(8):
    a = k * math.pi / 4
    for (r0, z0), (r1, z1) in zip(DOME, DOME[1:]):
        bar(nm('vpDomeRib'), LEAD, PL.p(TCX + (r0 + 0.05) * math.cos(a), TCY + (r0 + 0.05) * math.sin(a), 22.3 + z0),
            PL.p(TCX + (r1 + 0.05) * math.cos(a), TCY + (r1 + 0.05) * math.sin(a), 22.3 + z1), 0.16 * S)
cylinder('vpLantern', ROLES['plasterT'], 0.5 * S, 1.1 * S, PL.p(TCX, TCY, 24.95), segs=16)
for a in (math.pi, 1.5 * math.pi):
    K.relief('dark', TCX + 0.5 * math.cos(a), TCY + 0.5 * math.sin(a), math.cos(a), math.sin(a), -0.1, 0.06, quad(-0.14, 25.2, 0.14, 25.85))
lathe('vpLanternCap', LEAD, [(r * S, z * S) for r, z in ((0.7, 0.0), (0.62, 0.15), (0.18, 0.85), (0.05, 1.0))], PL.p(TCX, TCY, 26.05), segs=16)
K.blob('chrome', TCX, TCY, 27.2, 0.17)
K.box('iron', TCX - 0.04, TCY - 0.04, TCX + 0.04, TCY + 0.04, 27.0, 28.3)

# the ascensor's lower station: its arched way in, framed windows, cornice and gable to the street
LX0, LX1 = AX - 4.4, AX + 4.4
LOL = [(LX0, YF), (LX1, YF), (LX1, YB + 0.8), (LX0, YB + 0.8)]
K.box('plaster1', LX0, YF, LX1, YB + 0.8, -0.5, 6.4)
K.plinth('stone', LOL, h=0.6, out=0.2)
for u in (-4.0, 4.0):
    K.relief('trim', AX + u, YF, 0.0, -1.0, -0.1, 0.32, quad(-0.4, 0.6, 0.4, 6.0))
arch('trim', AX, YF, 0.6, 0.0, -1.0, 3.6, 4.0, 2.8, 3.6, 0.4)
K.opening('dark', AX, YF, 0.6, 2.8, 3.6, 0.0, -1.0, 'round', 0.1)
for u in (-2.6, 2.6):
    setwin(AX + u, YF, 0.0, -1.0, 1.6, 0.9, 1.7, 0.0)
K.string_course('trim', LOL, 4.85, out=0.22, h=0.3)
K.cornice('trim', LOL, 6.4, out=0.7, h=0.8)
K.prism_y('plaster1', YF, YB + 0.8, [(LX0, 6.3), (LX1, 6.3), (AX, 8.4)])
K.prism_y('trim', YF - 0.45, YF + 0.2, [(LX0 - 0.5, 6.25), (LX0 + 0.1, 6.25), (AX, 8.45), (LX1 - 0.1, 6.25), (LX1 + 0.5, 6.25), (AX, 8.95)])
K.relief('trim', AX, YF, 0.0, -1.0, -0.1, 0.32, [(0.6 * math.cos(k * math.pi / 8), 7.0 + 0.6 * math.sin(k * math.pi / 8)) for k in range(16)])
K.relief('glass', AX, YF, 0.0, -1.0, -0.1, 0.36, [(0.38 * math.cos(k * math.pi / 8), 7.0 + 0.38 * math.sin(k * math.pi / 8)) for k in range(16)])
panel('roof0', (LX0 - 0.6, YB + 1.3, 6.1), (LX0 - 0.6, YF - 0.5, 6.1), (4.4 + 0.6, 0.0, 2.6))
panel('roof0', (LX1 + 0.6, YF - 0.5, 6.1), (LX1 + 0.6, YB + 1.3, 6.1), (-4.4 - 0.6, 0.0, 2.6))
K.prism_y('roof0', YF - 0.5, YB + 1.3, [(AX - 0.32, 8.6), (AX + 0.32, 8.6), (AX, 8.95)])                 # its ridge cap

# the upper station and the lookout
US0, US1, UY0, UY1 = AX - 4.6, AX + 4.6, TB - 0.4, TB + 6.2
K.box('stone', US0 - 0.2, UY0 - 0.2, US1 + 0.2, UY1, ZB - 1.4, ZB - 0.1)
clad('wall8', US0, UY0, US1, UY1, ZB - 0.1, ZB + 4.6)
frame('trim', AX, UY0, 0.0, -1.0, -3.2, ZB + 0.05, 3.2, ZB + 3.9, 0.3, RIB + 0.25)
K.relief('dark', AX, UY0, 0.0, -1.0, -0.1, RIB + 0.03, quad(-3.2, ZB + 0.05, 3.2, ZB + 3.9))
frame('trim', AX, UY0, 0.0, -1.0, -2.4, ZB + 4.2, 2.4, ZB + 4.35, 0.08, RIB + 0.2)
for yc in (UY0 + 2.0, UY0 + 4.6):
    setwin(US0, yc, -1.0, 0.0, ZB + 1.0, 0.9, 1.4, RIB)
roof('shed', 'roof1', 'wall8', US0, UY0, US1, UY1, ZB + 4.6)
MX0, MX1, MY0, MY1 = AX - 12.6, US0, TB - 4.5, TB + 5.6
K.box('stone', MX0, MY0, MX1, MY1, ZB - 5.0, ZB + 0.05)
K.box('conc', MX0 - 0.12, MY0 - 0.12, MX1, MY1, ZB + 0.05, ZB + 0.27)
for (ax, ay), (bx, by) in (((MX0 + 0.15, MY0 + 0.15), (MX1, MY0 + 0.15)), ((MX0 + 0.15, MY0 + 0.15), (MX0 + 0.15, MY1))):
    ln = math.hypot(bx - ax, by - ay)
    for i in range(int(ln / 0.2) + 1):
        px, py = ax + (bx - ax) * i * 0.2 / ln, ay + (by - ay) * i * 0.2 / ln
        hgt = 1.05 if i % 5 == 0 else 0.95
        K.box('iron', px - (0.05 if i % 5 == 0 else 0.025), py - 0.03, px + (0.05 if i % 5 == 0 else 0.025), py + 0.03, ZB + 0.27, ZB + 0.27 + hgt)
    for zr in (1.0, 0.45):
        K.box('iron', min(ax, bx) - 0.05, min(ay, by) - 0.05, max(ax, bx) + 0.05, max(ay, by) + 0.05, ZB + 0.27 + zr, ZB + 0.27 + zr + 0.08)


def bench(x, y, z, facing):
    """A bench: its seat and back on iron legs, facing `facing` (0 the sea, to -y)."""
    c, s_ = math.cos(facing), math.sin(facing)
    K.turned_box('bench', x, y, 1.8, 0.45, z + 0.42, z + 0.5, facing)
    K.turned_box('bench', x - s_ * 0.24, y + c * 0.24, 1.8, 0.07, z + 0.55, z + 0.95, facing)
    for u in (-0.75, 0.75):
        K.turned_box('iron', x + c * u, y + s_ * u, 0.08, 0.5, z, z + 0.45, facing)


def lamp(x, y, z, h):
    """A street lamp: its iron post on a base and its lantern under a cap."""
    cylinder(nm('vpLampBase'), IRON, 0.15 * S, 0.6 * S, PL.p(x, y, z), segs=10)
    cylinder(nm('vpLampPost'), IRON, 0.07 * S, h * S, PL.p(x, y, z), segs=8)
    K.box('lampGlass', x - 0.16, y - 0.16, x + 0.16, y + 0.16, z + h, z + h + 0.45)
    K.box('iron', x - 0.24, y - 0.24, x + 0.24, y + 0.24, z + h + 0.45, z + h + 0.56)
    K.blob('iron', x, y, z + h + 0.65, 0.1)


for x in (MX0 + 2.5, MX0 + 5.5):
    bench(x, MY0 + 1.6, ZB + 0.27, 0.0)
lamp(MX0 + 4.0, MY0 + 1.0, ZB + 0.27, 3.4)

# the stairway beside the ascensor: its steps, walls and handrails
STEPS, zs, y = [], 0.0, YB - 0.4
while y < Y1 and PL.r(SX, y + 0.4) < PL.reach - 8.0:
    if ground_m(SX, y + 0.2) + 0.12 < zs - 0.05:
        break                                                                            # over the crest: the stairway ends
    zs = max(zs, ground_m(SX, y + 0.2) + 0.12)
    K.box('conc', SX - 1.0, y, SX + 1.0, y + 0.42, zs - 1.3, zs)
    STEPS.append((y + 0.2, zs))
    y += 0.4
for x in (SX - 1.25, SX + 1.0):
    K.prism_x('plaster0', x, x + 0.25, [(yy, zz + 0.85) for yy, zz in STEPS] + [(yy, zz - 1.5) for yy, zz in reversed(STEPS)])
    tube(nm('vpHandrail'), IRON, [PL.p(x + 0.125, yy, zz + 1.15) for yy, zz in STEPS[::6]], 0.05 * S)
    for yy, zz in STEPS[::6]:
        K.box('iron', x + 0.09, yy - 0.03, x + 0.16, yy + 0.03, zz + 0.85, zz + 1.15)


# ------------------------------------------------------------------ the street: kerbs, the overhead wires, the trolleybus
def chord(y, margin):
    """Half the base's width at y, `margin` metres inside its edge."""
    return math.sqrt(max(0.0, (PL.reach - margin) ** 2 - (y - PL.oy) ** 2))


for yk in (YK, YS):
    hx = chord(yk, 4.0)
    K.box('conc', -hx, yk - 0.15, hx, yk + 0.15, -0.2, 0.18)
POLES = [-28.0, -14.0, 0.0, 14.0, 28.0]
for x in POLES:
    for yp in (YK + 0.5, YS - 0.5):
        cylinder(nm('vpWirePole'), IRON, 0.13 * S, 7.0 * S, PL.p(x, yp, 0.0), segs=10)
        cylinder(nm('vpWirePoleBase'), IRON, 0.22 * S, 0.8 * S, PL.p(x, yp, 0.0), segs=10)
        K.blob('iron', x, yp, 7.05, 0.18)
    K.box('iron', x - 0.03, YK + 0.5, x + 0.03, YS - 0.5, 6.62, 6.68)
    for dy in (-0.35, 0.35):
        K.box('iron', x - 0.025, BUS_Y + dy - 0.025, x + 0.025, BUS_Y + dy + 0.025, 6.3, 6.65)
for dy in (-0.35, 0.35):
    K.box('iron', POLES[0], BUS_Y + dy - 0.04, POLES[-1], BUS_Y + dy + 0.04, 6.26, 6.34)

BX0, BX1 = -15.5, -5.0                                                                 # the trolleybus, its front to the west
K.prism_y('busGreen', BUS_Y - 1.25, BUS_Y + 1.25, [(BX0 + 0.2, 0.45), (BX1, 0.45), (BX1, 1.65), (BX0, 1.65), (BX0, 0.7)])
K.prism_y('busCream', BUS_Y - 1.12, BUS_Y + 1.12, [(BX0, 1.65), (BX1, 1.65), (BX1, 2.95), (BX1 - 0.35, 3.2), (BX0 + 0.5, 3.2), (BX0 + 0.15, 2.95)])
K.prism_x('busCream', BX0 + 0.5, BX1 - 0.35, [(BUS_Y - 1.12, 3.18), (BUS_Y + 1.12, 3.18), (BUS_Y + 0.75, 3.4), (BUS_Y - 0.75, 3.4)])
K.box('glass', BX0 + 0.35, BUS_Y - 1.16, BX1 - 0.3, BUS_Y - 1.05, 1.78, 2.8)
for k in range(8):                                                                       # its window pillars
    x = BX0 + 0.35 + (BX1 - BX0 - 0.65) * k / 7
    K.box('busCream', x - 0.09, BUS_Y - 1.26, x + 0.09, BUS_Y - 1.1, 1.65, 2.95)
K.box('busCream', BX0 + 0.2, BUS_Y - 1.26, BX1, BUS_Y - 1.1, 2.8, 2.98)
K.box('chrome', BX0, BUS_Y - 1.3, BX1 + 0.02, BUS_Y + 1.3, 1.6, 1.72)
for dx0, dx1 in ((0.9, 1.9), (5.0, 6.0)):                                               # its doors
    K.box('glass', BX0 + dx0, BUS_Y - 1.3, BX0 + dx1, BUS_Y - 1.2, 0.55, 2.8)
    for a, b in ((dx0 - 0.06, dx0 + 0.04), ((dx0 + dx1) / 2 - 0.04, (dx0 + dx1) / 2 + 0.04), (dx1 - 0.04, dx1 + 0.06)):
        K.box('chrome', BX0 + a, BUS_Y - 1.34, BX0 + b, BUS_Y - 1.22, 0.55, 2.82)
K.prism_y('glass', BUS_Y - 1.0, BUS_Y + 1.0, [(BX0 - 0.04, 1.78), (BX0 + 0.06, 1.78), (BX0 + 0.2, 2.9), (BX0 + 0.1, 2.9)])
K.prism_y('busCream', BUS_Y - 0.06, BUS_Y + 0.06, [(BX0 - 0.08, 1.75), (BX0 + 0.04, 1.75), (BX0 + 0.19, 2.95), (BX0 + 0.07, 2.95)])
K.prism_y('dark', BUS_Y - 0.75, BUS_Y + 0.75, [(BX0 + 0.22, 2.98), (BX0 + 0.34, 2.98), (BX0 + 0.42, 3.17), (BX0 + 0.3, 3.17)])
K.box('chrome', BX0 - 0.2, BUS_Y - 1.2, BX0 + 0.05, BUS_Y + 1.2, 0.48, 0.66)
for zg in (0.85, 1.0, 1.15, 1.3):
    K.box('chrome', BX0 - 0.05, BUS_Y - 0.5, BX0 + 0.02, BUS_Y + 0.5, zg, zg + 0.06)
for dy in (-0.85, 0.85):
    K.blob('lampGlass', BX0 - 0.04, BUS_Y + dy, 1.0, 0.17, 1.0)
for wx in (BX0 + 1.75, BX1 - 2.4):
    K.relief('dark', wx, BUS_Y - 1.25, 0.0, -1.0, -0.05, 0.015, [(0.7 * math.cos(k * math.pi / 10), 0.45 + 0.7 * math.sin(k * math.pi / 10)) for k in range(11)])
    for yw in (BUS_Y - 1.28, BUS_Y + 0.96):
        cylinder(nm('vpTyre'), TYRE, 0.52 * S, 0.32 * S, (0.0, 0.0, 0.0), segs=20,
                 matrix=Matrix.Translation(PL.p(wx, yw, 0.52)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    cylinder(nm('vpHub'), ROLES['chrome'], 0.26 * S, 0.06 * S, (0.0, 0.0, 0.0), segs=16,
             matrix=Matrix.Translation(PL.p(wx, BUS_Y - 1.33, 0.52)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
for dy in (-0.35, 0.35):                                                                 # its poles up to the wires
    K.box('iron', BX1 - 3.3, BUS_Y + dy - 0.15, BX1 - 2.7, BUS_Y + dy + 0.15, 3.38, 3.6)
    bar(nm('vpTrolleyPole'), IRON, PL.p(BX1 - 3.0, BUS_Y + dy, 3.55), PL.p(BX1 + 2.6, BUS_Y + dy, 6.26), 0.09 * S)
    K.blob('iron', BX1 + 2.6, BUS_Y + dy, 6.24, 0.1)


# ------------------------------------------------------------------ the promenade, the seawall and the pier
def palm(x, y, h, seed):
    """A Canary palm: its trunk ringed with the scars of old leaves, the knob of leaf bases and a crown of arching
    fronds, each a midrib with its leaflets fanning out and drooping, their tips ragged."""
    pr = random.Random(seed)
    z0 = ground_m(x, y)
    n = int(h / 0.32)
    lathe(nm('vpPalmTrunk'), TRUNK, [((0.42 - 0.08 * i / n + (0.05 if i % 2 else 0.0)) * S, h * i / n * S) for i in range(n + 1)],
          PL.p(x, y, z0 - 0.2), segs=10)
    top = z0 + h
    K.blob('palmBase', x, y, top + 0.15, 0.6, 0.9)
    nf = 18
    for j in range(nf):
        a = 2 * math.pi * j / nf + pr.uniform(-0.12, 0.12)
        up = j % 2 == 0
        ln, rise, droop = pr.uniform(3.0, 3.8), (0.75 if up else 0.3), (0.95 if up else 0.8)
        ca, sa = math.cos(a), math.sin(a)
        bm = K.bm('frond' if j % 3 else 'frond2')
        mid, left, right = [], [], []
        for i in range(11):
            t = i / 10
            cx, cy, cz = x + ca * ln * t, y + sa * ln * t, top + 0.2 + ln * (rise * t - droop * t * t)
            wl = 0.6 * math.sin(math.pi * min(t, 0.97)) ** 0.8 * (1.0 if i % 2 else 0.6)
            mid.append(bm.verts.new(PL.p(cx, cy, cz)))
            left.append(bm.verts.new(PL.p(cx - sa * wl + ca * 0.12, cy + ca * wl + sa * 0.12, cz - 0.3 * wl)))
            right.append(bm.verts.new(PL.p(cx + sa * wl + ca * 0.12, cy - ca * wl + sa * 0.12, cz - 0.3 * wl)))
        for i in range(10):
            bm.faces.new((mid[i], mid[i + 1], left[i + 1], left[i]))
            bm.faces.new((mid[i], right[i], right[i + 1], mid[i + 1]))


hx = chord(YQ, 2.6)
K.box('stone', -hx, YQ - 0.6, hx, YQ + 0.3, SEA - 0.8, 0.0)
K.box('conc', -hx, YQ - 0.8, hx, YQ + 0.1, 0.0, 0.3)
for k in range(10):
    x = -31.5 + 7.0 * k
    if not -8.8 < x < -3.2 and abs(x) < chord(YQ, 3.0):
        cylinder(nm('vpBollard'), IRON, 0.2 * S, 0.55 * S, PL.p(x, YQ - 0.35, 0.3), segs=12)
        K.blob('iron', x, YQ - 0.35, 0.88, 0.24, 0.7)
for k in range(8):
    x = -30.0 + 8.0 * k
    if abs(x) < chord(-19.6, 4.0) and not BX0 - 1.0 < x < BX1 + 1.5:
        palm(x, -19.6, rng.uniform(7.0, 8.6), 70 + k)
        lamp(x + 4.0, -18.0, 0.0, 3.8)
        bench(x + 2.0, -20.6, 0.0, 0.0)
K.box('conc', -8.2, -33.0, -3.8, YQ - 0.8, -0.05, 0.3)                                 # the pier
K.box('conc', -8.35, -33.15, -3.65, YQ - 0.8, -0.3, -0.05)
y = -32.6
while y < YQ - 1.0:
    for x in (-7.9, -4.1):
        cylinder(nm('vpPile'), ROLES['conc'], 0.24 * S, (0.2 - SEA) * S, PL.p(x, y, SEA - 0.5), segs=10)
    y += 2.6
for x in (-8.1, -3.9):
    for i in range(16):
        yp = -32.9 + (YQ - 1.0 + 32.9) * i / 15
        K.box('iron', x - 0.04, yp - 0.04, x + 0.04, yp + 0.04, 0.3, 1.3)
    for zr in (1.25, 0.75):
        K.box('iron', x - 0.04, -32.9, x + 0.04, YQ - 1.0, zr, zr + 0.07)
lamp(-6.0, -32.4, 0.3, 3.6)


# ------------------------------------------------------------------ the boats, with their hulls lofted through their stations
def hull(role, x, y, a, ln, bw, hh):
    """A hull: a transom stern, the sheer rising to a fine bow, round bilges and a keel; white topsides over the
    painted hull."""
    c, s_ = math.cos(a), math.sin(a)
    lower, upper = [], []
    for i in range(13):
        t = i / 12
        u = (t - 0.5) * ln
        b = max(0.05, bw / 2 * (1.0 - max(0.0, (t - 0.42) / 0.58) ** 1.7) * (0.84 + 0.16 * min(1.0, t / 0.3)))
        top, keel, cut = hh + 0.38 * t * t, -0.6 * hh * (1.0 - t ** 3) - 0.05, 0.55 * hh + 0.12 * t
        bc = b * 0.96
        lower.append([(-bc, cut), (-0.6 * b, keel + 0.12), (0.0, keel), (0.6 * b, keel + 0.12), (bc, cut)])
        bi = b - 0.12 if b > 0.3 else 0.6 * b                                             # the bulwarks round the sunk deck
        upper.append([(-b, top), (-bc, cut), (bc, cut), (b, top), (bi, top), (bi, hh - 0.15), (-bi, hh - 0.15), (-bi, top)])
        for ring in (lower[-1], upper[-1]):
            ring[:] = [(u, v, z) for v, z in ring]
    for rings, r in ((lower, 'hullWhite' if role != 'hullWhite' else 'hullBlue'), (upper, role)):
        bm = K.bm(r)
        vs = [[bm.verts.new(PL.p(x + c * u - s_ * v, y + s_ * u + c * v, SEA + z)) for u, v, z in ring] for ring in rings]
        for r0, r1 in zip(vs, vs[1:]):
            for j in range(len(r0)):
                k = (j + 1) % len(r0)
                bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
        bm.faces.new(vs[0][::-1])
        bm.faces.new(vs[-1])
    deck = [(x + c * (t - 0.5) * ln - s_ * sg * 0.88 * bw / 2 * (1.0 - max(0.0, (t - 0.42) / 0.58) ** 1.7),
             y + s_ * (t - 0.5) * ln + c * sg * 0.88 * bw / 2 * (1.0 - max(0.0, (t - 0.42) / 0.58) ** 1.7))
            for sg, ts in ((-1.0, (0.02, 0.2, 0.4, 0.6, 0.75)), (1.0, (0.75, 0.6, 0.4, 0.2, 0.02))) for t in ts]
    K.solid('deck', deck, SEA + hh - 0.2, SEA + hh - 0.12)


def boat(role, kind, x, y, a, ln, bw):
    """A boat: its hull and, by kind, a launch's cabin with windows, a tour boat's canopy on posts, or a fishing boat's
    wheelhouse and mast."""
    hull(role, x, y, a, ln, bw, 0.8)
    c, s_ = math.cos(a), math.sin(a)
    z0 = SEA + 0.68
    if kind == 'launch':
        lc, wc, cx, cy = ln * 0.36, bw * 0.62, x + c * ln * 0.06, y + s_ * ln * 0.06
        K.turned_box('cabin', cx, cy, lc, wc, z0, z0 + 1.25, a)
        for sg in (-1.0, 1.0):
            nx, ny = -s_ * sg, c * sg
            px, py = cx + nx * wc / 2, cy + ny * wc / 2
            K.relief('glass', px, py, nx, ny, -0.05, 0.04, quad(-lc / 2 + 0.25, z0 + 0.6, lc / 2 - 0.25, z0 + 1.05))
            for u in (-lc / 6, lc / 6):
                K.relief('cabin', px, py, nx, ny, -0.05, 0.09, quad(u - 0.06, z0 + 0.6, u + 0.06, z0 + 1.05))
        K.turned_box('cabin', cx, cy, lc + 0.4, wc + 0.3, z0 + 1.25, z0 + 1.4, a)
    elif kind == 'tour':
        cx, cy = x - c * ln * 0.12, y - s_ * ln * 0.12
        for u in (-ln * 0.28, ln * 0.28):
            for v in (-bw * 0.36, bw * 0.36):
                K.turned_box('iron', cx + c * u - s_ * v, cy + s_ * u + c * v, 0.08, 0.08, z0, z0 + 1.9, a)
        K.turned_box('canopy', cx, cy, ln * 0.66, bw * 0.9, z0 + 1.9, z0 + 2.02, a)
        K.turned_box('canopy', cx, cy, ln * 0.6, bw * 0.4, z0 + 2.02, z0 + 2.14, a)
        for v in (-bw * 0.25, bw * 0.25):
            K.turned_box('bench', cx - s_ * v, cy + c * v, ln * 0.5, 0.35, z0, z0 + 0.45, a)
    else:
        cx, cy = x - c * ln * 0.2, y - s_ * ln * 0.2
        K.turned_box('cabin', cx, cy, ln * 0.24, bw * 0.55, z0, z0 + 1.6, a)
        K.turned_box('roof0', cx, cy, ln * 0.28, bw * 0.62, z0 + 1.6, z0 + 1.72, a)
        for sg in (-1.0, 1.0):
            nx, ny = -s_ * sg, c * sg
            K.relief('glass', cx + nx * bw * 0.275, cy + ny * bw * 0.275, nx, ny, -0.05, 0.04, quad(-ln * 0.09, z0 + 1.0, ln * 0.09, z0 + 1.4))
        mx, my = x + c * ln * 0.12, y + s_ * ln * 0.12
        bar(nm('vpMast'), IRON, PL.p(mx, my, z0), PL.p(mx, my, z0 + 3.4), 0.09 * S)
        bar(nm('vpBoom'), IRON, PL.p(mx, my, z0 + 2.2), PL.p(mx + c * ln * 0.3, my + s_ * ln * 0.3, z0 + 1.3), 0.06 * S)


for role, kind, x, y, a, ln, bw in (('hullBlue', 'tour', -10.0, -28.5, -math.pi / 2, 9.0, 2.8), ('hullWhite', 'launch', -2.0, -29.0, -1.49, 8.0, 2.6),
                                   ('hullYellow', 'fish', 12.0, -29.5, 0.35, 7.0, 2.4), ('hullTeal', 'launch', 21.0, -26.5, 2.6, 7.5, 2.5),
                                   ('hullBlue', 'fish', -21.5, -27.5, 1.2, 6.0, 2.2)):
    boat(role, kind, x, y, a, ln, bw)
K.build(ROLES, 'vp')
K = Kit(PL)                                                                             # a fresh kit for the hill's palms


# ------------------------------------------------------------------ groups of trees and shrubs on the hill, grass, people
STRUCT = HOUSES + [(AX - 4.6, YB, AX + 4.6, TB + 0.5), (MX0, MY0, US1, UY1), (SX - 1.6, YB, SX + 1.6, Y1)]


def avoid(x, y, r):
    xm, ym, rr = x / S + PL.ox, y / S + PL.oy, r / S + 0.6
    return ym < YB + 2.0 + rr or any(a - rr < xm < c + rr and b - rr < ym < d + rr for a, b, c, d in STRUCT)


def on_hill(x, y):
    return min((y / S + PL.oy - YB - 2.0) / 8.0, 1.0)


wood(land, on_hill, kind='broadleaf', size=0.042, density=1.4, cap=170, seed=17, edge=0.25, gaps=0.3, colours=('#4a7a32', '#57883a', '#3f6c2c'), avoid=avoid)
wood(land, on_hill, kind='broadleaf', size=0.022, density=0.9, cap=120, seed=29, edge=0.4, gaps=0.5, colours=('#5d8a3c', '#6a9442', '#4f7a34'), avoid=avoid)
grass_drifts(land, on_hill, size=0.026, density=1.4, cap=320, seed=23, avoid=avoid)
for k, (x, y) in enumerate(((MX0 - 1.5, MY0 + 2.0), (US1 + 1.6, UY0 + 1.0))):
    palm(x, y, 6.5, 90 + k)
K.build({'frond': ROLES['frond'], 'frond2': ROLES['frond2'], 'palmBase': ROLES['palmBase']}, 'vpHill')
SPOTS = [(x, -19.0 + rng.uniform(-1.2, 1.0)) for x in (-27.0, -24.5, -19.0, -15.5, -11.0, -2.0, 3.5, 8.0, 12.5, 16.0, 21.5, 25.0)]
SPOTS += [(x, -10.1) for x in (-33.0, -25.0, -20.5, -12.0, -4.0, 4.0, 11.0, 19.5, 28.0)] + [(-6.0, -26.0), (-5.6, -30.0)]
PEOPLE = [(x, y, 0.3 if y < YQ else 0.0) for x, y in SPOTS] + [(MX0 + x, MY0 + 2.6 + y, ZB + 0.27) for x, y in ((1.5, 0.0), (3.0, 0.6), (4.2, -0.3), (6.0, 0.4))]
PEOPLE += [(SX, yy, zz) for yy, zz in STEPS[12::22]]
K.people(PEOPLE, PL.people_scale(1.5), seed=1536)

render('valparaiso')
