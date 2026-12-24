# The Historic City of Ahmedabad in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the Jama Masjid of 1424 in its walled court, the old city's streets round it. The prayer hall's front in
# buff sandstone faces the camera across the court: a screen of five sections, each cut by pointed
# arches with proud trim bands, set in front of a deep shaded portico with its pillars; the tall middle
# section with the great arch, an inner gallery with its balustrade and pillars on two levels, its
# rectangular frame and carved panels; the two stumps of the "shaking minarets" either side, fluted on a
# star plan in stages, with bands, a bracketed balcony and kangura cresting; the side sections each with
# a big arch in its frame; the low wings with three arches under a bracketed chajja eave. Moulded cornices
# and kangura crest every section. On the roof behind rise the domes on their drums with lotus finials,
# the middle one larger on a raised drum. Round the court run the cloisters: pillars with bracket
# capitals under flat roofs, chajjas, kangura parapets, jali screens in the outer walls; the east gate
# with its arched passage and steps, the raised south porch with its stairs at both ends. The court is
# paved in marble slabs round the ablution tank and its lamps; outside, streets of stone setts, neem
# trees in groups, people.
# Run: blender -b --factory-startup -P historic-city-of-ahmedabad.py -- historic-city-of-ahmedabad-1024.png 1024 historic-city-of-ahmedabad.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts

setup(base=False)

OY = -1.0                                                              # the tile's middle, in the plan's metres
PL = Plan(0.032, (0.0, OY))
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S
rng = random.Random(1424)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arch_pts(w, h, n=7):
    """A two-centred pointed arch's outline as (u, z): from the left foot up, over the point, down to the right foot."""
    r = 0.8 * w
    ta = math.acos((r - w / 2) / r)
    zs = h - r * math.sin(ta)
    right = [(w / 2 - r + r * math.cos(ta * k / n), zs + r * math.sin(ta * k / n)) for k in range(n + 1)]
    left = [(-u, z) for u, z in right]
    return [(-w / 2, 0.0)] + left + list(reversed(right))[1:] + [(w / 2, 0.0)]


def arch_ring(w_out, h_out, w_in, h_in):
    """The band between two pointed arches: open at the foot."""
    return arch_pts(w_out, h_out) + list(reversed(arch_pts(w_in, h_in)))


def screen(L, z0, H, arches):
    """A wall's face L wide from z0 to H with pointed arches (u, w, h) cut up into it from z0."""
    pts = [(-L / 2, z0)]
    for u, w, h in arches:
        pts += [(u + a, z0 + b) for a, b in arch_pts(w, h)]
    return pts + [(L / 2, z0), (L / 2, H), (-L / 2, H)]


MERLON = [(-0.32, 0.0), (0.32, 0.0), (0.32, 0.28), (0.2, 0.28), (0.2, 0.52), (0.09, 0.52), (0.0, 0.78), (-0.09, 0.52), (-0.2, 0.52), (-0.2, 0.28), (-0.32, 0.28)]


def kangura(x, y, nx, ny, L, z, d0, d1, step=0.85):
    """The crest of little stepped merlons along a wall's top."""
    n = max(1, int(L / step))
    for i in range(n):
        u = -L / 2 + (i + 0.5) * L / n
        K.relief('trim', x, y, nx, ny, d0, d1, [(u + a, z + b) for a, b in MERLON])


def chajja(x, y, nx, ny, L, z, out=1.4, brackets=1.6):
    """A thin sloping stone eave on brackets."""
    K.side_prism('trim', x, y, nx, ny, L, [(-0.1, z + 0.3), (-0.1, z), (out, z - 0.38), (out, z - 0.22)])
    n = max(1, int(L / brackets))
    for i in range(n):
        u = -L / 2 + (i + 0.5) * L / n
        K.side_prism('trim', x - ny * u, y + nx * u, nx, ny, 0.24, [(-0.1, z - 0.75), (0.15, z - 0.75), (out * 0.7, z - 0.3), (-0.1, z - 0.1)])


def panel(x, y, nx, ny, u, z, w, h, niche=True):
    """A carved panel: a frame standing proud, the field set back inside it, a little pointed niche in the middle."""
    for a0, b0, a1, b1 in ((-w / 2, 0.0, w / 2, 0.16), (-w / 2, h - 0.16, w / 2, h), (-w / 2, 0.16, -w / 2 + 0.16, h - 0.16), (w / 2 - 0.16, 0.16, w / 2, h - 0.16)):
        K.relief('trim', x, y, nx, ny, 0.0, 0.24, [(u + a0, z + b0), (u + a1, z + b0), (u + a1, z + b1), (u + a0, z + b1)])
    K.relief('carve', x, y, nx, ny, -0.05, 0.07, [(u - w / 2 + 0.1, z + 0.1), (u + w / 2 - 0.1, z + 0.1), (u + w / 2 - 0.1, z + h - 0.1), (u - w / 2 + 0.1, z + h - 0.1)])
    if niche:
        nw, nh = min(0.6, w * 0.45), min(1.3, h * 0.55)
        fx, fy = x - ny * u, y + nx * u
        K.opening('niche', fx, fy, z + (h - nh) / 2, nw, nh, nx, ny, 'pointed', 0.2)
        K.relief('trim', fx, fy, nx, ny, 0.0, 0.24, [(a, z + (h - nh) / 2 + b) for a, b in arch_ring(nw + 0.24, nh + 0.14, nw, nh)])


def jali(x, y, nx, ny, w, h, z):
    """A pierced stone screen: the dark opening, its frame, a lattice of stone bars across it."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'rect', 0.3)
    for a0, b0, a1, b1 in ((-w / 2 - 0.2, z - 0.2, w / 2 + 0.2, z), (-w / 2 - 0.2, z + h, w / 2 + 0.2, z + h + 0.2), (-w / 2 - 0.2, z, -w / 2, z + h), (w / 2, z, w / 2 + 0.2, z + h)):
        K.relief('trim', x, y, nx, ny, 0.0, 0.3, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
    nv, nh = max(2, int(w / 0.3)), max(3, int(h / 0.3))
    for i in range(1, nv):
        u = -w / 2 + w * i / nv
        K.relief('trim', x, y, nx, ny, 0.0, 0.22, [(u - 0.05, z), (u + 0.05, z), (u + 0.05, z + h), (u - 0.05, z + h)])
    for j in range(1, nh):
        zz = z + h * j / nh
        K.relief('trim', x, y, nx, ny, 0.0, 0.22, [(-w / 2, zz - 0.05), (w / 2, zz - 0.05), (w / 2, zz + 0.05), (-w / 2, zz + 0.05)])


def pillar(x, y, z0, z1, s=0.55):
    """A square stone pillar on its base, with its bracket capital reaching out four ways."""
    K.box('stone', x - s / 2, y - s / 2, x + s / 2, y + s / 2, z0, z1)
    K.box('trim', x - s / 2 - 0.12, y - s / 2 - 0.12, x + s / 2 + 0.12, y + s / 2 + 0.12, z0, z0 + 0.4)
    K.box('trim', x - s / 2 - 0.08, y - s / 2 - 0.08, x + s / 2 + 0.08, y + s / 2 + 0.08, z1 - 0.65, z1 - 0.4)
    K.box('trim', x - s / 2 - 0.4, y - 0.14, x + s / 2 + 0.4, y + 0.14, z1 - 0.4, z1)
    K.box('trim', x - 0.14, y - s / 2 - 0.4, x + 0.14, y + s / 2 + 0.4, z1 - 0.4, z1)


def star(cx, cy, r, n, inner=0.86):
    """A star plan of n points (a fluted shaft's section), anticlockwise."""
    return [(cx + (r if k % 2 == 0 else r * inner) * math.cos(math.pi * k / n), cy + (r if k % 2 == 0 else r * inner) * math.sin(math.pi * k / n))
            for k in range(2 * n)]


# ------------------------------------------------------------------ materials
M['ahStone'] = cavity(material('ahStone', '#cfa874', 0.88, vary='#bf9967', vary_scale=1.0 / (1.2 * S), bump=0.35, bump_scale=1.0 / (0.1 * S)), 0.03, 0.7)
M['ahTrim'] = cavity(material('ahTrim', '#dcbb8c', 0.85, vary='#d0ae7f', vary_scale=1.0 / (0.8 * S), bump=0.25, bump_scale=1.0 / (0.06 * S)), 0.02, 0.75)
M['ahCarve'] = cavity(material('ahCarve', '#bf955f', 0.9, vary='#b18955', vary_scale=1.0 / (0.3 * S), bump=0.6, bump_scale=1.0 / (0.05 * S)), 0.03, 0.6)
M['ahShade'] = material('ahShade', '#6b5038', 0.92)
M['ahDark'] = material('ahDark', '#4f3a2b', 0.92)
M['ahDome'] = cavity(material('ahDome', '#d6b07c', 0.85, vary='#c9a370', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S)), 0.02, 0.75)
M['ahWater'] = material('ahWater', '#4f7a76', 0.32, vary='#486f6b', vary_scale=1.0 / (3.0 * S), bump=0.03, bump_scale=1.0 / (0.8 * S))
M['ahIron'] = material('ahIron', '#3f3a33', 0.5, metallic=0.4)
MARBLE = ('#e7e0d2', '#ddd5c6', '#ece6da')
for k, c in enumerate(MARBLE):
    M[f'ahMarble{k}'] = material(f'ahMarble{k}', c, 0.6, vary=('#dcd5c6', '#d2cabb', '#e2dccf')[k], vary_scale=1.0 / (0.7 * S), bump=0.12, bump_scale=1.0 / (0.05 * S))
SETTS = ('#b9ab90', '#ad9f85', '#c3b59a')
for k, c in enumerate(SETTS):
    M[f'ahSett{k}'] = material(f'ahSett{k}', c, 0.9, vary=('#ad9f84', '#a19379', '#b7a98e')[k], vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))


# ------------------------------------------------------------------ the plan
YF, YB, REC, SCR, PLZ = 8.0, 30.5, 2.6, 1.2, 0.9                     # the hall's front and back, the portico's depth, the screen's, the floor's height
SECTIONS = [(-27.0, -15.5, 7.5, 7.0, 'wing'), (-15.5, -8.8, 10.5, 9.8, 'side'), (-8.8, 8.8, 13.5, 12.7, 'centre'),
            (8.8, 15.5, 10.5, 9.8, 'side'), (15.5, 27.0, 7.5, 7.0, 'wing')]
ARCHES = {'wing': [(-3.7, 2.4, 4.4), (0.0, 2.4, 4.4), (3.7, 2.4, 4.4)], 'side': [(0.0, 4.2, 7.0)], 'centre': [(0.0, 6.4, 10.2)]}
MINARETS = ((-7.6, YF - 1.8), (7.6, YF - 1.8))
CX0, CX1, CY0 = 27.0, 33.0, -23.0                                    # the cloisters: the court's half-width, the outer walls', the front range's inner face
CYF = -29.0                                                            # the front range's outer face
GATE_Y = -31.5
PORCH = (-36.6, -11.0, -33.0, -5.0)
PZP = 1.4
TANK = (0.0, -8.0)
LAMPS = ((-15.0, -3.0), (15.0, -3.0))
TREES = [(-25.0, -36.0, 7.0), (22.0, -36.0, 7.0), (-39.0, 18.0, 7.0), (-10.0, 38.0, 8.0), (14.0, 37.5, 8.0), (40.0, 10.0, 6.5), (39.0, -20.0, 6.0),
         (-38.0, -25.0, 5.0)]


def tree_mask(x, y):
    return max((r - math.hypot(x - tx, y - ty)) / 2.5 for tx, ty, r in TREES)


def in_court(x, y):
    return abs(x) < CX0 and CY0 < y < YF - 2.4


FOOT = [(-CX1 - 0.2, CYF - 0.2, CX1 + 0.2, YF + 0.2), (-27.6, YF - 2.6, 27.6, YB + 0.3), (-4.8, GATE_Y - 2.1, 4.8, CYF),
        (PORCH[0] - 0.3, PORCH[1] - 2.4, PORCH[2], PORCH[3] + 2.4)]


def near_mosque(x, y, m):
    return any(x0 - m < x < x1 + m and y0 - m < y < y1 + m for x0, y0, x1, y1 in FOOT)


# ------------------------------------------------------------------ the ground: the court's marble joints, the streets' sett joints, dust under the trees
class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = x / S, y / S + OY
        if in_court(mx, my):
            return self.i['mj']
        if tree_mask(mx, my) > -0.4 - 0.3 * nzv:
            return self.i['dust']
        return self.i['sj']


land = Ground(base=lambda x, y: 0.0, grass=('#7d9a4a', '#88a352'), earth='#8a7254')
land.i = {'mj': land.mat(material('ahMarbleJ', '#b6ae9f', 0.9)),
          'sj': land.mat(material('ahSettJ', '#8d8170', 0.95, vary='#83786a', vary_scale=1.0 / (2.0 * S))),
          'dust': land.mat(material('ahDust', '#b39873', 0.97, vary='#a88d69', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.06 * S)))}
land.build()


# ------------------------------------------------------------------ paving: marble slabs in the court, setts in the streets, real stones cut at the rim
def subtract(r, o):
    if r[2] <= o[0] or r[0] >= o[2] or r[3] <= o[1] or r[1] >= o[3]:
        return [r]
    out = []
    if r[0] < o[0]:
        out.append((r[0], r[1], o[0], r[3]))
    if r[2] > o[2]:
        out.append((o[2], r[1], r[2], r[3]))
    xl, xh = max(r[0], o[0]), min(r[2], o[2])
    if r[1] < o[1]:
        out.append((xl, r[1], xh, o[1]))
    if r[3] > o[3]:
        out.append((xl, o[3], xh, r[3]))
    return out


def pave(region, holes, pitch, joint, z1, prefix, skip=None):
    x0, y0, x1, y1 = region
    hs = (pitch - joint) / 2
    for i in range(int(x0 / pitch) - 1, int(x1 / pitch) + 2):
        for j in range(int(y0 / pitch) - 1, int(y1 / pitch) + 2):
            cx, cy = pitch * i, pitch * j
            if skip and skip(cx, cy):
                continue
            pieces = [(max(cx - hs, x0), max(cy - hs, y0), min(cx + hs, x1), min(cy + hs, y1))]
            pieces = [p for p in pieces if p[2] - p[0] > 0.25 and p[3] - p[1] > 0.25]
            for o in holes:
                pieces = [q for p in pieces for q in subtract(p, o)]
            top = z1 + rng.uniform(-0.02, 0.02)
            role = f'{prefix}{rng.randrange(3)}'
            for a0, b0, a1, b1 in pieces:
                if a1 - a0 < 0.25 or b1 - b0 < 0.25:
                    continue
                poly = clip_to_plinth([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], margin=0.4, center=(0.0, OY), radius=RIN)
                if len(poly) >= 3:
                    K.solid(role, poly, -0.05, top)


COURT_HOLES = [(TANK[0] - 3.9, TANK[1] - 3.9, TANK[0] + 3.9, TANK[1] + 3.9), (-3.8, YF - 4.6, 3.8, YF), (-2.6, CY0, 2.6, CY0 + 1.7)]
COURT_HOLES += [(mx - 2.1, my - 2.1, mx + 2.1, my + 2.1) for mx, my in MINARETS]
COURT_HOLES += [(lx - 0.75, ly - 0.75, lx + 0.75, ly + 0.75) for lx, ly in LAMPS]
pave((-CX0 + 0.05, CY0 + 0.05, CX0 - 0.05, YF - 2.45), COURT_HOLES, 2.4, 0.14, 0.1, 'marble')
pave((-RIN, OY - RIN, RIN, OY + RIN), FOOT, 1.9, 0.16, 0.12, 'sett', skip=lambda x, y: tree_mask(x, y) > -0.45)


# ------------------------------------------------------------------ the prayer hall: its podium, the screen's five sections, the portico behind
K.box('stone', -27.4, YF - 2.4, 27.4, YB, -0.2, PLZ)
K.relief('trim', 0.0, YF - 2.4, 0.0, -1.0, -0.05, 0.2, [(-27.4, -0.2), (27.4, -0.2), (27.4, 0.3), (-27.4, 0.3)])
K.relief('trim', 0.0, YF - 2.4, 0.0, -1.0, -0.05, 0.25, [(-27.4, PLZ - 0.22), (27.4, PLZ - 0.22), (27.4, PLZ + 0.02), (-27.4, PLZ + 0.02)])
for i in range(4):                                                     # the steps up to the great arch
    K.box('trim', -3.6, YF - 4.6 + 0.45 * i, 3.6, YF - 2.2, -0.1, (PLZ - 0.03) * (i + 1) / 4)

for x0, x1, H, roof, kind in SECTIONS:
    xc, L = (x0 + x1) / 2, x1 - x0
    arches = ARCHES[kind]
    K.relief('stone', xc, YF, 0.0, -1.0, 0.0, SCR, screen(L, PLZ, H, arches))
    zc = PLZ + max(h for _, _, h in arches) + 0.45
    K.box('stone', x0, YF - 0.2, x1, YF + REC, zc, roof)                # over the portico
    K.box('shade', x0, YF + REC - 0.1, x1, YF + REC, PLZ - 0.05, zc + 0.05)
    K.box('stone', x0, YF + REC, x1, YB, PLZ - 0.1, roof)               # the hall behind
    for u, w, h in arches:
        K.relief('trim', xc + u, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.28, [(a, PLZ + b) for a, b in arch_ring(w + 0.6, h + 0.34, w, h)])
        if kind == 'wing':                                             # the portico's pillars seen through the arches
            pillar(xc + u, YF + 1.35, PLZ, zc, 0.5)
        elif kind == 'side':
            for k in (-1, 1):
                pillar(xc + u + k * w / 4, YF + 1.35, PLZ, zc, 0.5)
    if kind != 'wing':                                                 # the big arch's rectangular frame and the roundels in its spandrels
        u, w, h = arches[0]
        fw, ft = w / 2 + 0.75, PLZ + h + 0.55
        for s in (-1, 1):
            K.relief('trim', xc + s * fw, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.24, [(-0.2, PLZ), (0.2, PLZ), (0.2, ft + 0.4), (-0.2, ft + 0.4)])
            ox = xc + s * (w / 2 + 0.05)
            K.relief('carve', ox, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.2, [(0.32 * math.cos(math.pi * k / 4), ft - 0.75 + 0.32 * math.sin(math.pi * k / 4)) for k in range(8)])
        K.relief('trim', xc, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.24, [(-fw - 0.2, ft), (fw + 0.2, ft), (fw + 0.2, ft + 0.4), (-fw - 0.2, ft + 0.4)])
    else:                                                              # the wing's chajja over its arches
        chajja(xc, YF - SCR, 0.0, -1.0, L - 0.4, PLZ + 4.95)
    K.relief('trim', xc, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.55, [(-L / 2, H - 1.3), (L / 2, H - 1.3), (L / 2, H - 1.0), (-L / 2, H - 1.0)])
    K.relief('trim', xc, YF, 0.0, -1.0, SCR - 0.05, SCR + 0.3, [(-L / 2, H - 1.0), (L / 2, H - 1.0), (L / 2, H - 0.88), (-L / 2, H - 0.88)])
    nb = int(L / 0.9) if kind != 'wing' else 0
    for i in range(nb):                                                # little brackets under the cornice
        u = -L / 2 + (i + 0.5) * L / nb
        K.side_prism('trim', xc + u, YF - SCR, 0.0, -1.0, 0.2, [(-0.05, H - 1.68), (0.12, H - 1.68), (0.5, H - 1.3), (-0.05, H - 1.3)])
    kangura(xc, YF, 0.0, -1.0, L, H, 0.25, 0.95)
    kangura(xc, YB, 0.0, 1.0, L, roof, -0.6, 0.0)
for s in (-1, 1):                                                      # the hall's end walls, closing the portico
    xe = s * 27.0
    K.box('stone', min(xe, xe - s * 0.6), YF - 0.2, max(xe, xe - s * 0.6), YF + REC, PLZ - 0.1, 7.0)
    for y in (13.5, 19.5, 25.5):
        jali(xe, y, float(s), 0.0, 1.3, 1.9, 2.4)
    kangura(xe, (YF - SCR + YB) / 2, float(s), 0.0, YB - YF + SCR, 7.0, -0.6, 0.0)
    K.relief('trim', xe, (YF + YB) / 2, float(s), 0.0, -0.05, 0.3, [(-(YB - YF) / 2, 6.0), ((YB - YF) / 2, 6.0), ((YB - YF) / 2, 6.3), (-(YB - YF) / 2, 6.3)])

# the great arch's gallery: a floor across the portico on pillars, its balustrade, pillars again above
K.box('trim', -8.8, YF - 0.4, 8.8, YF + REC - 0.1, PLZ + 4.7, PLZ + 5.0)
K.parapet([(-3.05, YF - 0.3), (3.05, YF - 0.3)], PLZ + 5.0, h=0.9, spacing=0.75, role='trim')
for x in (-2.1, -0.7, 0.7, 2.1):
    pillar(x, YF + 0.5, PLZ, PLZ + 4.7, 0.4)
    pillar(x, YF + 0.5, PLZ + 5.0, PLZ + 10.6, 0.4)
for k in range(3):                                                     # carved panels up the strips beside the great arch
    for s in (-1, 1):
        panel(0.0, YF - SCR, 0.0, -1.0, s * 5.15, PLZ + 0.6 + 3.6 * k, 1.05, 2.9)


# ------------------------------------------------------------------ the minaret stumps: fluted stages, bands, a bracketed balcony, kangura
for k, (mx, my) in enumerate(MINARETS):
    K.box('stone', mx - 1.9, my - 1.9, mx + 1.9, my + 1.9, -0.1, 4.4)
    K.box('trim', mx - 2.05, my - 2.05, mx + 2.05, my + 2.05, -0.1, 0.5)
    K.box('trim', mx - 2.05, my - 2.05, mx + 2.05, my + 2.05, 4.2, 4.5)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
        panel(mx + nx * 1.9, my + ny * 1.9, nx, ny, 0.0, 0.9, 2.4, 3.0)
    for z0, z1, r in ((4.5, 8.0, 1.8), (8.35, 11.6, 1.7), (11.95, 14.3, 1.6)):
        K.solid('stone', star(mx, my, r, 12), z0, z1)
        lathe(f'ahMinBand{k}{int(z1)}', M['ahTrim'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.35 * S)], PL.p(mx, my, z1), segs=32)
        lathe(f'ahMinRing{k}{int(z0)}', M['ahTrim'], [((r + 0.12) * S, 0.0), ((r + 0.12) * S, 0.22 * S)], PL.p(mx, my, z0 + (z1 - z0) * 0.5), segs=32)
    lathe(f'ahMinBalcony{k}', M['ahTrim'], [(1.55 * S, 0.0), (2.0 * S, 0.25 * S), (2.4 * S, 0.5 * S), (2.4 * S, 0.75 * S), (0.0, 0.75 * S)], PL.p(mx, my, 14.3), segs=40)
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16
        K.relief('trim', mx + 2.25 * math.cos(a), my + 2.25 * math.sin(a), math.cos(a), math.sin(a), -0.12, 0.12, [(b * 1.2, 15.05 + c * 1.1) for b, c in MERLON])
    K.solid('stone', star(mx, my, 1.25, 10), 15.0, 15.9)
    lathe(f'ahMinCap{k}', M['ahTrim'], [(1.4 * S, 0.0), (1.4 * S, 0.25 * S), (0.9 * S, 0.32 * S), (0.0, 0.36 * S)], PL.p(mx, my, 15.9), segs=32)


# ------------------------------------------------------------------ the domes on the roof
def roof_at(x):
    ax = abs(x)
    return 7.0 if ax >= 15.5 else (9.8 if ax >= 8.8 else 12.7)


DOMES = [(x, y) for x in (-21.0, -12.2, 0.0, 12.2, 21.0) for y in (11.9, 19.5, 27.0)]
for n, (x, y) in enumerate(DOMES):
    big = x == 0.0 and y == 19.5
    r = 3.7 if big else (2.9 if x == 0.0 else (2.6 if abs(x) < 15.0 else 3.0))
    drum = 2.4 if big else 1.5
    rise = r
    z = roof_at(x)
    lathe(f'ahDrum{n}', M['ahDome'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, drum * S), ((r + 0.45) * S, drum * S), ((r + 0.45) * S, (drum + 0.28) * S),
                                     (r * S, (drum + 0.28) * S)], PL.p(x, y, z), segs=40)
    if big:
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            K.opening('dark', x + (r + 0.3) * math.cos(a), y + (r + 0.3) * math.sin(a), z + 0.7, 0.9, 1.6, math.cos(a), math.sin(a), 'pointed', 0.3)
    prof = [(1.0, 0.0), (0.99, 0.25), (0.92, 0.5), (0.74, 0.75), (0.45, 0.92), (0.15, 0.99), (0.0, 1.0)]
    zd = z + drum + 0.28
    lathe(f'ahDome{n}', M['ahDome'], [(a * r * S, b * rise * S) for a, b in prof], PL.p(x, y, zd), segs=40, smooth=True)
    for i in range(14):                                                # the lotus petals round its foot
        a = 2 * math.pi * i / 14
        K.blob('petal', x + r * 0.97 * math.cos(a), y + r * 0.97 * math.sin(a), zd + 0.12, 0.34, 1.3)
    lathe(f'ahFinial{n}', M['ahTrim'], [(0.35 * S, 0.0), (0.55 * S, 0.25 * S), (0.32 * S, 0.55 * S), (0.12 * S, 0.7 * S), (0.17 * S, 1.0 * S), (0.0, 1.6 * S)],
          PL.p(x, y, zd + rise - 0.06), segs=12, smooth=True)


# ------------------------------------------------------------------ the cloisters round the court
def cloister_run(x0, y0, x1, y1, inward, outward):
    """A range of the cloister: its plinth, the outer wall with jali screens, rows of pillars, the flat
    roof, a chajja over the court side, parapets with kangura on both edges."""
    K.box('stone', x0, y0, x1, y1, -0.2, 0.5)
    ix, iy = inward
    ox, oy = outward
    along_x = abs(ix) < 0.5
    L = (x1 - x0) if along_x else (y1 - y0)
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    edge_in = (mid[0] + ix * (abs(x1 - x0) / 2 if not along_x else 0.0), mid[1] + iy * (abs(y1 - y0) / 2 if along_x else 0.0))
    edge_out = (mid[0] + ox * (abs(x1 - x0) / 2 if not along_x else 0.0), mid[1] + oy * (abs(y1 - y0) / 2 if along_x else 0.0))
    K.relief('trim', edge_in[0], edge_in[1], ix, iy, -0.05, 0.18, [(-L / 2, 0.2), (L / 2, 0.2), (L / 2, 0.5), (-L / 2, 0.5)])
    wx0 = edge_out[0] - ox * 0.6 if not along_x else x0
    wy0 = edge_out[1] - oy * 0.6 if along_x else y0
    wx1 = edge_out[0] if not along_x else x1
    wy1 = edge_out[1] if along_x else y1
    K.box('stone', wx0, wy0, wx1, wy1, 0.5, 4.3)
    n = int(L / 2.6)
    for i in range(n + 1):
        t = -L / 2 + 0.4 + (L - 0.8) * i / n
        for depth in (0.35, 3.1):
            px = edge_in[0] - ix * depth + (t if along_x else 0.0)
            py = edge_in[1] - iy * depth + (0.0 if along_x else t)
            pillar(px, py, 0.5, 4.2)
    K.box('stone', x0, y0, x1, y1, 4.2, 4.75)
    chajja(edge_in[0], edge_in[1], ix, iy, L, 4.62, out=1.1)
    K.relief('stone', edge_out[0], edge_out[1], ox, oy, -0.45, 0.0, [(-L / 2, 4.7), (L / 2, 4.7), (L / 2, 5.4), (-L / 2, 5.4)])
    kangura(edge_out[0], edge_out[1], ox, oy, L, 5.4, -0.4, -0.05)
    K.relief('stone', edge_in[0], edge_in[1], ix, iy, -0.35, 0.0, [(-L / 2, 4.7), (L / 2, 4.7), (L / 2, 5.05), (-L / 2, 5.05)])
    kangura(edge_in[0], edge_in[1], ix, iy, L, 5.05, -0.3, -0.05)
    return edge_out, L


for s in (-1, 1):                                                      # the side ranges
    (ex, ey), L = cloister_run(min(s * CX0, s * CX1), CY0, max(s * CX0, s * CX1), YF, (-float(s), 0.0), (float(s), 0.0))
    for y in [CY0 + 2.5 + 4.1 * i for i in range(7)]:
        if s < 0 and PORCH[1] - 1.0 < y < PORCH[3] + 1.0:
            continue
        jali(ex, y, float(s), 0.0, 1.2, 1.8, 1.4)
GW = 4.5
cloister_run(-CX1, CYF, -GW, CY0, (0.0, 1.0), (0.0, -1.0))              # the front range, either side of the gate
cloister_run(GW, CYF, CX1, CY0, (0.0, 1.0), (0.0, -1.0))
for x in [-CX1 + 3.5 + 4.3 * i for i in range(16)]:
    if abs(x) > 6.0 and abs(x) < CX1 - 1.0:
        jali(x, CYF, 0.0, -1.0, 1.2, 1.8, 1.4)
for s in (-1, 1):                                                      # the front range's end walls at the corners
    ym, ln = (CYF + 0.6 + CY0) / 2, CY0 - CYF - 0.6                   # clear of the front wall's corner, so no two faces lie in one plane
    K.box('stone', min(s * CX1, s * (CX1 - 0.6)), CYF + 0.6, max(s * CX1, s * (CX1 - 0.6)), CY0, 0.5, 4.3)
    K.relief('stone', s * CX1, ym, float(s), 0.0, -0.45, 0.0, [(-ln / 2, 4.7), (ln / 2, 4.7), (ln / 2, 5.4), (-ln / 2, 5.4)])
    kangura(s * CX1, ym, float(s), 0.0, ln, 5.4, -0.4, -0.05)
    jali(s * CX1, (CYF + CY0) / 2, float(s), 0.0, 1.2, 1.8, 1.4)


# ------------------------------------------------------------------ the east gate: its passage through, the arch, steps both sides
for s in (-1, 1):
    K.box('stone', min(s * 1.9, s * GW), GATE_Y, max(s * 1.9, s * GW), CY0, -0.1, 8.0)
K.box('stone', -1.9, GATE_Y, 1.9, CY0, 5.9, 8.0)
K.box('trim', -1.9, GATE_Y, 1.9, CY0, -0.1, 0.6)
K.relief('stone', 0.0, GATE_Y, 0.0, -1.0, 0.0, 0.5, screen(2 * GW, 0.0, 8.0, [(0.0, 3.8, 5.9)]))
K.relief('trim', 0.0, GATE_Y, 0.0, -1.0, 0.45, 0.75, arch_ring(4.4, 6.25, 3.8, 5.9))
for s in (-1, 1):
    K.relief('trim', s * 2.75, GATE_Y, 0.0, -1.0, 0.45, 0.7, [(-0.2, 0.0), (0.2, 0.0), (0.2, 6.9), (-0.2, 6.9)])
    panel(0.0, GATE_Y - 0.5, 0.0, -1.0, s * 3.75, 1.0, 1.05, 3.6)
K.relief('trim', 0.0, GATE_Y, 0.0, -1.0, 0.45, 0.7, [(-2.95, 6.5), (2.95, 6.5), (2.95, 6.9), (-2.95, 6.9)])
chajja(0.0, GATE_Y - 0.5, 0.0, -1.0, 2 * GW + 0.4, 7.25, out=1.2)
kangura(0.0, GATE_Y, 0.0, -1.0, 2 * GW, 8.0, 0.0, 0.5)
for i in range(3):
    K.box('trim', -2.3, GATE_Y - 2.0 + 0.5 * i, 2.3, GATE_Y + 0.2, -0.1, 0.57 * (i + 1) / 3)
    K.box('trim', -2.3, CY0 - 0.2, 2.3, CY0 + 1.5 - 0.5 * i, -0.1, 0.57 * (i + 1) / 3)


# ------------------------------------------------------------------ the raised south porch on the left range, its stairs at both ends
px0, py0, px1, py1 = PORCH
K.box('stone', px0, py0, px1, py1, -0.1, PZP)
K.relief('trim', px0, (py0 + py1) / 2, -1.0, 0.0, -0.05, 0.2, [(-(py1 - py0) / 2, PZP - 0.25), ((py1 - py0) / 2, PZP - 0.25), ((py1 - py0) / 2, PZP), (-(py1 - py0) / 2, PZP)])
for i in range(5):
    K.box('trim', px0 + 0.3, py0 - 2.2 + 0.44 * i, px1, py0 + 0.1, -0.1, (PZP - 0.03) * (i + 1) / 5)
    K.box('trim', px0 + 0.3, py1 - 0.1, px1, py1 + 2.2 - 0.44 * i, -0.1, (PZP - 0.03) * (i + 1) / 5)
for k in range(4):
    pillar(px0 + 0.45, py0 + 0.45 + (py1 - py0 - 0.9) * k / 3, PZP, PZP + 3.6, 0.5)
K.box('stone', px0 - 0.2, py0 - 0.2, px1, py1 + 0.2, PZP + 3.6, PZP + 4.05)
chajja(px0 - 0.2, (py0 + py1) / 2, -1.0, 0.0, py1 - py0 + 0.4, PZP + 3.95, out=1.0)
K.relief('stone', px0 - 0.2, (py0 + py1) / 2, -1.0, 0.0, -0.4, 0.0, [(-(py1 - py0) / 2 - 0.2, PZP + 4.05), ((py1 - py0) / 2 + 0.2, PZP + 4.05),
                                                                   ((py1 - py0) / 2 + 0.2, PZP + 4.55), (-(py1 - py0) / 2 - 0.2, PZP + 4.55)])
kangura(px0 - 0.2, (py0 + py1) / 2, -1.0, 0.0, py1 - py0 + 0.4, PZP + 4.55, -0.35, -0.05)
K.opening('dark', -CX1, (py0 + py1) / 2, PZP, 1.7, 2.9, -1.0, 0.0, 'pointed', 0.3)
K.relief('trim', -CX1, (py0 + py1) / 2, -1.0, 0.0, 0.0, 0.3, [(a, PZP + b) for a, b in arch_ring(2.25, 3.2, 1.7, 2.9)])


# ------------------------------------------------------------------ the court: the ablution tank, the lamps
tx, ty = TANK
for a0, b0, a1, b1 in ((-3.5, -3.5, 3.5, -2.9), (-3.5, 2.9, 3.5, 3.5), (-3.5, -2.9, -2.9, 2.9), (2.9, -2.9, 3.5, 2.9)):
    K.box('trim', tx + a0, ty + b0, tx + a1, ty + b1, -0.1, 0.6)
K.band('trim', rect(tx - 3.5, ty - 3.5, tx + 3.5, ty + 3.5), -0.1, 0.25, 0.15)
K.box('water', tx - 2.9, ty - 2.9, tx + 2.9, ty + 2.9, -0.3, 0.32)
for lx, ly in LAMPS:
    K.box('trim', lx - 0.6, ly - 0.6, lx + 0.6, ly + 0.6, -0.1, 0.35)
    K.box('stone', lx - 0.45, ly - 0.45, lx + 0.45, ly + 0.45, 0.3, 1.5)
    K.box('trim', lx - 0.55, ly - 0.55, lx + 0.55, ly + 0.55, 1.45, 1.65)
    K.box('iron', lx - 0.09, ly - 0.09, lx + 0.09, ly + 0.09, 1.6, 6.4)
    K.box('iron', lx - 0.32, ly - 0.32, lx + 0.32, ly + 0.32, 6.3, 6.4)
    K.box('trim', lx - 0.26, ly - 0.26, lx + 0.26, ly + 0.26, 6.4, 7.0)
    K.box('iron', lx - 0.36, ly - 0.36, lx + 0.36, ly + 0.36, 7.0, 7.12)
    K.blob('iron', lx, ly, 7.25, 0.16, 1.2)


# ------------------------------------------------------------------ neem trees in groups in the streets, tussocks at their feet
def in_tile(fn):
    return lambda x, y: fn(x / S, y / S + OY)


def avoid(x, y, r):
    return near_mosque(x / S, y / S + OY, 1.0 + r / S)


wood(land, in_tile(tree_mask), kind='broadleaf', size=0.07, density=1.3, cap=110, seed=31, avoid=avoid, gaps=0.2, edge=0.2,
     colours=('#4f7a35', '#5a853b', '#476d30'))
grass_drifts(land, in_tile(lambda x, y: 0.3 if tree_mask(x, y) > -0.2 else -1.0), size=0.02, density=0.5, cap=80, seed=37, avoid=avoid,
             colours=('#7d8f45', '#8a9650', '#6f843d'))


# ------------------------------------------------------------------ people: at prayer and walking in the court, on the hall's floor, at the gate, in the streets
SPOTS = [(-10.0, -15.0, 0.1), (-4.5, -13.0, 0.1), (6.0, -16.0, 0.1), (12.0, -9.0, 0.1), (-18.0, -8.0, 0.1), (17.0, -14.0, 0.1), (-6.0, 0.0, 0.1),
         (3.5, 1.5, 0.1), (-21.0, -19.0, 0.1), (20.0, -2.0, 0.1), (-12.0, YF - 1.8, PLZ), (11.0, YF - 1.8, PLZ), (-22.0, YF - 1.8, PLZ),
         (-3.0, GATE_Y - 3.5, 0.12), (2.5, GATE_Y - 5.0, 0.12), (-15.0, -38.0, 0.12), (13.0, -37.5, 0.12), (-40.0, -18.0, 0.12), (38.0, -9.0, 0.12),
         (-41.0, 4.0, 0.12), (-35.6, -7.5, PZP), (-29.0, -14.0, 0.5), (29.5, -4.0, 0.5)]
K.people(SPOTS, PL.people_scale(1.5), seed=1424)

K.build({'stone': M['ahStone'], 'trim': M['ahTrim'], 'carve': M['ahCarve'], 'shade': M['ahShade'], 'dark': M['ahDark'], 'niche': M['ahShade'],
         'petal': M['ahDome'], 'water': M['ahWater'], 'iron': M['ahIron'],
         'marble0': M['ahMarble0'], 'marble1': M['ahMarble1'], 'marble2': M['ahMarble2'], 'sett0': M['ahSett0'], 'sett1': M['ahSett1'], 'sett2': M['ahSett2']},
        name='ah')
render('historic-city-of-ahmedabad')
