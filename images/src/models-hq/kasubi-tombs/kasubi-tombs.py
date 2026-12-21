# The Kasubi Tombs at Kampala, Uganda, in the high-quality look (hq.py, parts.py), laid out in metres: the
# royal tombs of the Kabakas of Buganda. Muzibu Azaala Mpanga, the great round house of reeds, poles and
# grass thatch over four kings' graves: its dome of thatch laid in overlapping tiers, each tier's edge
# standing out over the one below, from eaves a little above the ground to the crown at its top; its great
# arched doorway under a hood of thatch, framed in rings of bound reeds; the gatehouse, Bujjabukula, a smaller
# round house of thatch with its doors through; the round houses round the court; the court's fence of
# woven reeds; the lawn, the path of red earth, fig trees and people. The great house is drawn a little
# taller than it is, and the court smaller.
# Run: blender -b --factory-startup -P kasubi-tombs.py -- kasubi-tombs-1024.png 1024 kasubi-tombs.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1882)
PL = Plan(0.05, origin=(0.0, -1.0))
S = PL.S
bpy.data.objects['turf'].data.materials[0] = M['lawn']   # hq.py paints the rim as the ground meeting it
M['ksThatch'] = cavity(thatch('ksThatch', '#c39a5c', '#8c6a3c', scale=110.0, streak=12.0), 0.04, 0.4)
M['ksThatchOld'] = cavity(thatch('ksThatchOld', '#a48761', '#6f5a40', scale=110.0, streak=12.0), 0.04, 0.45)
M['ksReed'] = banded(material('ksReed', '#d8b56c', 0.85, vary='#c69f55', vary_scale=40, bump=0.3, bump_scale=400), 'Z', 160.0, strength=0.5)
M['ksFence'] = banded(material('ksFence', '#c9a35e', 0.9, vary='#b48f4e', vary_scale=60, bump=0.45, bump_scale=500), 'Z', 90.0, strength=0.45)
M['ksPole'] = material('ksPole', '#6c4b2e', 0.85)
M['ksEarth'] = material('ksEarth', '#b0694a', 0.92, vary='#9e5c3f', vary_scale=12, bump=0.3, bump_scale=300)
M['ksDark'] = material('ksDark', '#1f1813', 0.95)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def thatched_dome(name, cx, cy, r, h, eave, tiers, mat, crown=1.0, point=1.2):
    """A round house's dome of thatch in overlapping tiers: radius r at the eaves (eave metres up), its top
    h metres up; each tier thicker at its foot, where it stands out over the tier below."""
    def at(t):
        rr = r * math.cos(t * math.pi / 2) ** (0.85 + 0.35 * t)
        return max(rr, 0.0), eave + (h - eave) * math.sin(t * math.pi / 2) ** 0.9

    prof = [(r - 0.9, -0.25), (r - 0.9, eave - 0.3)]
    for i in range(tiers):
        t0, t1 = i / tiers * 0.94, (i + 1) / tiers * 0.94
        r0, z0 = at(t0)
        r1, z1 = at(t1)
        lip = 0.32 * (1.0 - 0.5 * i / tiers)
        prof += [(r0 + lip * 0.6, z0 - 0.28), (r0 + lip, z0 - 0.18), (r0 + lip * 0.9, z0 + 0.1)]
        for k in range(1, 5):
            rr, zz = at(t0 + (t1 - t0) * k / 5)
            prof.append((rr + lip * (1.0 - k / 5) * 0.8 + 0.05, zz))
        prof.append((r1 + 0.02, z1 - 0.06))
    rt, zt = at(0.94)
    prof += [(rt * 0.7, zt + 0.25), (crown * 0.45, h + 0.2), (crown * 0.5, h + point * 0.5), (0.0, h + point)]
    lathe(name, mat, [(rr * S, zz * S) for rr, zz in prof], PL.p(cx, cy, 0.0), segs=72, smooth=True)


def arch_points(cx, y, w, h, z0=0.0, n=16):
    """A round-headed arch's outline (w wide, h high) on a wall facing -y, as tile points."""
    pts = [(cx - w / 2, z0)]
    for k in range(n + 1):
        a = math.pi - math.pi * k / n
        pts.append((cx + w / 2 * math.cos(a), z0 + h - w / 2 + w / 2 * math.sin(a)))
    pts.append((cx + w / 2, z0))
    return [PL.p(x, y, z).to_tuple() for x, z in pts]


# ------------------------------------------------------------------ the ground: the path of red earth from the gate to the great house
slab('path', M['ksEarth'], [PL.xy(x, y) for x, y in ((-2.6, -40.0), (2.6, -40.0), (2.6, -10.5), (-2.6, -10.5))], G - 0.002, G + 0.0007, margin=0.006)
slab('doorstep', M['ksEarth'], [PL.xy(5.0 * math.cos(math.pi * k / 16), -10.6 - 3.0 * math.sin(math.pi * k / 16)) for k in range(17)], G - 0.002, G + 0.0008,
     margin=0.006)

# ------------------------------------------------------------------ Muzibu Azaala Mpanga
CX, CY, R, H = 0.0, 6.0, 14.0, 15.0
thatched_dome('mpanga', CX, CY, R, H, 1.0, 5, M['ksThatch'], crown=1.4, point=1.8)
lathe('mpangaWall', M['ksReed'], [((R - 0.8) * S, 0.0), ((R - 0.8) * S, 1.1 * S)], PL.p(CX, CY, -0.2), segs=72)
for k in range(48):                                                                    # the posts round its foot
    a = 2 * math.pi * k / 48
    cylinder(f'post{k}', M['ksPole'], 0.16 * S, 1.0 * S, PL.p(CX + (R - 0.65) * math.cos(a), CY + (R - 0.65) * math.sin(a), -0.2), segs=6)
# the great doorway and its hood of thatch
DW, DH, HOOD = 6.8, 7.8, 6.2
y_door = CY - R + 3.4
rings = []
for j in range(7):
    y = y_door - HOOD * j / 6
    sag = 0.25 * math.sin(math.pi * j / 6)
    outer = [(math.cos(a) * (DW / 2 + 1.5), (DH - DW / 2) + math.sin(a) * (DW / 2 + 1.5) - sag) for a in (math.pi * k / 20 for k in range(21))]
    inner = [(math.cos(a) * DW / 2, (DH - DW / 2) + math.sin(a) * DW / 2) for a in (math.pi - math.pi * k / 20 for k in range(21))]
    leg = [(DW / 2 + 1.5, 0.0), (DW / 2 + 1.5, DH - DW / 2)]
    loop = [leg[0]] + outer + [(-DW / 2 - 1.5, 0.0), (-DW / 2, 0.0)] + inner + [(DW / 2, 0.0)]
    rings.append([PL.p(CX + u, y, z - 0.2 * (j == 6)).to_tuple() for u, z in loop])
loft('hood', M['ksThatch'], rings, cap=True, smooth=False)
for k, (w, h, rr) in enumerate(((DW + 0.25, DH + 0.12, 0.22), (DW + 0.85, DH + 0.42, 0.24), (DW + 1.5, DH + 0.75, 0.26))):    # the rings of bound reeds
    tube(f'reedRing{k}', M['ksReed'], arch_points(CX, y_door - HOOD - 0.15 - 0.05 * k, w, h), rr * S)
K.opening('dark', CX, y_door + 0.6, 0.0, DW - 0.2, DH - 0.1, 0.0, -1.0, 'round', 0.6)
for x in (-2.2, 2.2):                                                                   # the poles of the doorway
    cylinder(f'doorPole{x:.0f}', M['ksPole'], 0.18 * S, (DH - 2.4) * S, PL.p(CX + x, y_door - 1.4, -0.2), segs=8)

# ------------------------------------------------------------------ Bujjabukula, the gatehouse
GX, GY = 0.0, -22.0
thatched_dome('gatehouse', GX, GY, 5.0, 7.6, 1.2, 2, M['ksThatchOld'], crown=0.8, point=1.0)
lathe('gatehouseWall', M['ksReed'], [(4.4 * S, 0.0), (4.4 * S, 1.3 * S)], PL.p(GX, GY, -0.2), segs=48)
for sy in (-1, 1):
    y = GY + sy * 4.2
    tube(f'gateRing{sy}', M['ksReed'], arch_points(GX, y + sy * 0.9, 2.8, 3.4), 0.2 * S)
    K.box('thatchOld', GX - 1.9, min(y, y + sy * 0.9), GX + 1.9, max(y, y + sy * 0.9), -0.2, 1.4)
K.opening('dark', GX, GY - 5.0, 0.0, 2.4, 3.1, 0.0, -1.0, 'round', 0.6)

# ------------------------------------------------------------------ the round houses round the court
for k, (x, y, r) in enumerate(((-18.5, -7.0, 3.4), (18.5, -7.0, 3.4), (-17.5, 9.0, 3.2), (17.5, 9.0, 3.2))):
    if PL.r(x, y) + r < PL.reach - 1.0:
        thatched_dome(f'house{k}', x, y, r, 5.8, 1.1, 2, M['ksThatchOld'] if k % 2 else M['ksThatch'], crown=0.6, point=0.8)
        lathe(f'houseWall{k}', M['ksReed'], [((r - 0.6) * S, 0.0), ((r - 0.6) * S, 1.2 * S)], PL.p(x, y, -0.2), segs=36)
        a = math.atan2(-y, -x)
        K.opening('dark', x + (r - 0.3) * math.cos(a), y + (r - 0.3) * math.sin(a), 0.0, 1.3, 1.8, math.cos(a), math.sin(a), 'round', 0.5)

# ------------------------------------------------------------------ the court's fence of woven reeds, open at the gatehouse
FR = 22.5
for k in range(72):
    a0, a1 = 2 * math.pi * k / 72, 2 * math.pi * (k + 1) / 72
    am = (a0 + a1) / 2
    if abs(am - 3 * math.pi / 2) < 0.16:
        continue
    pts = [(FR * math.cos(a0), FR * math.sin(a0)), (FR * math.cos(a1), FR * math.sin(a1)), ((FR + 0.35) * math.cos(a1), (FR + 0.35) * math.sin(a1)),
           ((FR + 0.35) * math.cos(a0), (FR + 0.35) * math.sin(a0))]
    if max(PL.r(x, y) for x, y in pts) < PL.reach - 0.6:
        K.solid('fence', pts, -0.2, 2.6)
        if k % 3 == 0:
            K.box('pole', FR * math.cos(a0) - 0.15, FR * math.sin(a0) - 0.15, FR * math.cos(a0) + 0.15, FR * math.sin(a0) + 0.15, -0.2, 2.9)

# ------------------------------------------------------------------ fig trees outside, people
LEAVES = []
for k, (x, y, h, r) in enumerate(((-19.0, 19.0, 10.0, 4.2), (19.0, 19.0, 11.0, 4.4), (-25.0, 4.0, 8.0, 2.6), (25.0, 2.0, 8.0, 2.6))):
    if PL.r(x, y) + r < PL.reach - 0.8:
        tube(f'fig{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.4, y, h * 0.45), PL.p(x - 0.3, y + 0.3, h * 0.72)], 0.5 * S)
        for j in range(24):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, r * 0.8)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), h * 0.78 + rng.uniform(-1.0, 1.4)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.8))
blob_cloud('figs', M['leafDark'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-8.0, 8.0), rng.uniform(-17.0, -12.0)) for _ in range(9)], PL.people_scale(), seed=1882)

K.build({'dark': M['ksDark'], 'thatchOld': M['ksThatchOld'], 'fence': M['ksFence'], 'pole': M['ksPole']})

R_ = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R_ @ ob.matrix_world
render('kasubi-tombs')
