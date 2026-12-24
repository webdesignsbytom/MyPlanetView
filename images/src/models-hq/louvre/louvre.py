# The Louvre in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the Cour Napoléon
# with I. M. Pei's glass pyramid, its steel lattice standing proud over the diamond panes, the three little
# pyramids, the triangular pools with their granite rims and fountains; the palace's pale limestone wings
# round the court: the arcaded portico before each wing, its terrace lined with a balustrade and the statues
# of great men; the piano nobile's windows under triangular and segmental pediments between engaged
# columns, the upper floor, the cornice and balustrade; the mansards in slate courses with their pedimented
# dormers and oeil-de-boeuf windows, lead cresting on the ridges and tall chimneys. The pavilions: rusticated
# ground floors with their arched passages and quoins, two orders of paired columns, statues in niches,
# pediments, and their square domes in slate courses with lead hip rolls, cresting and gilded finials; the
# Pavillon de l'Horloge in the middle of the far wing with its caryatids and clock. The court in pale stone
# paving with its granite border and strips, lamps; outside, the Carrousel side's clipped hedges round
# their lawns, gravel walks, and plane trees in groups; visitors. The court's open side faces the camera.
# Laid out with x across the court (Richelieu wing west of the picture, Denon east) and y towards the Sully
# wing at its far end, then turned a little to the camera.
# Run: blender -b --factory-startup -P louvre.py -- louvre-1024.png 1024 louvre.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts, RIM_IN
from hq import window_outline, import_model, stand_sourced

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.0130, origin=(0.0, -1.0))
S = PL.S


def soften(mat, k):
    for nd in mat.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeBump' and abs(nd.inputs['Distance'].default_value - 0.0015) < 1e-6:
            nd.inputs['Strength'].default_value = k
    return mat


M['luStone'] = cavity(soften(ashlar('luStone', '#e4d9c1', '#d2c5a9', '#ebe2cf', 1.6, 0.7, S), 0.22), 0.02, 0.5)
M['luTrim'] = cavity(material('luTrim', '#efe7d4', 0.7, vary='#e6ddc8', vary_scale=16, bump=0.08, bump_scale=200), 0.02, 0.45)
M['luRecess'] = material('luRecess', '#b9ab90', 0.85, vary='#b0a287', vary_scale=20)
M['luSlate'] = material('luSlate', '#5a6573', 0.6, vary='#525c69', vary_scale=14, bump=0.1, bump_scale=220)
M['luLead'] = material('luLead', '#9099a2', 0.45, vary='#879099', vary_scale=18, metallic=0.4)
M['luGlass'] = material('luGlass', '#38434f', 0.3, vary='#323c47', vary_scale=40)
M['luStatue'] = material('luStatue', '#ddd3bf', 0.75, vary='#d2c8b3', vary_scale=20)
M['luPave'] = soften(ashlar('luPave', '#ddd6c8', '#bdb5a6', '#e5ded2', 2.0, 1.4, S), 0.3)
M['luBand'] = material('luBand', '#a29d93', 0.7, vary='#99948a', vary_scale=40)
M['luGravel'] = material('luGravel', '#d6c7a6', 0.95, vary='#cbbb98', vary_scale=60, bump=0.2, bump_scale=500)
M['luGranite'] = material('luGranite', '#5a5e63', 0.45, vary='#51555a', vary_scale=40)
M['luWater'] = material('luWater', '#2c5a72', 0.12, vary='#336580', vary_scale=10)
M['luJet'] = material('luJet', '#eef6f8', 0.2)
M['luPGlass'] = material('luPGlass', '#c3dbe6', 0.04, metallic=0.4, coat=1.0, transmission=0.55)
M['luSteel'] = material('luSteel', '#4c535b', 0.35, metallic=0.8)
M['luHall'] = material('luHall', '#5d6368', 0.6)
M['luHedge'] = material('luHedge', '#3d6a34', 0.85, vary='#47763b', vary_scale=40, bump=0.4, bump_scale=600)
M['luIron'] = material('luIron', '#2f2f2f', 0.5, metallic=0.5)
M['luLampGlass'] = material('luLampGlass', '#f3e6c2', 0.3)
M['luDial'] = material('luDial', '#22345c', 0.4)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def sdf_rect(x, y, rect_):
    x0, y0, x1, y1 = rect_
    qx = abs(x - (x0 + x1) / 2) - (x1 - x0) / 2
    qy = abs(y - (y0 + y1) / 2) - (y1 - y0) / 2
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)


# ------------------------------------------------------------------ the plan
WINGS = [(-54.0, 52.0, 54.0, 68.0), (-74.0, -52.0, -58.0, 48.0), (58.0, -52.0, 74.0, 48.0)]
PAVS = {'frontW': (-76.0, -74.0, -52.0, -50.0, 25.0, 15.0), 'frontE': (52.0, -74.0, 76.0, -50.0, 25.0, 15.0),
        'midW': (-76.0, -17.0, -52.0, 9.0, 27.0, 17.0), 'midE': (52.0, -17.0, 76.0, 9.0, 27.0, 17.0),
        'cornerW': (-76.0, 46.0, -52.0, 70.0, 25.0, 15.0), 'cornerE': (52.0, 46.0, 76.0, 70.0, 25.0, 15.0),
        'horloge': (-14.0, 44.0, 14.0, 72.0, 30.0, 20.0)}
PORTICOS = [(-52.0, 47.0, -14.0, 52.0), (14.0, 47.0, 52.0, 52.0), (-58.0, 9.0, -53.0, 46.0), (-58.0, -50.0, -53.0, -17.0),
            (53.0, 9.0, 58.0, 46.0), (53.0, -50.0, 58.0, -17.0)]
FOOT = WINGS + [p[:4] for p in PAVS.values()] + PORTICOS
COURT = (-53.0, -74.0, 53.0, 47.0)
FRONT = (-82.0, -120.0, 82.0, -74.0)
PARTERRES = [(-46.0, -98.0, -27.0, -82.0), (-22.0, -98.0, -6.0, -82.0), (6.0, -98.0, 22.0, -82.0), (27.0, -98.0, 46.0, -82.0)]
PX, PY, PB, PH = 0.0, -10.0, 35.4, 21.6


def foot_d(xm, ym):
    return min(sdf_rect(xm, ym, r) for r in FOOT)


# ------------------------------------------------------------------ the ground: the court's paving, gravel walks, the Carrousel's lawns
class Ground(Land):
    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) < RIM_IN:
            xm, ym = to_m(x, y)
            if sdf_rect(xm, ym, COURT) < 0.0:
                return IPAVE
            if any(sdf_rect(xm, ym, p) < -0.4 for p in PARTERRES):
                return Land.pick(self, z, nzv, x, y)
            if sdf_rect(xm, ym, FRONT) < 0.0 or foot_d(xm, ym) < 6.0:
                return IGRAV
        return Land.pick(self, z, nzv, x, y)


land = Ground(base=lambda x, y: 0.0, grass=('#6f9f47', '#79a94e'))
IPAVE = land.mat(M['luPave'])
IGRAV = land.mat(M['luGravel'])
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ helpers on a wall: (x, y) a point on its face, (nx, ny) out of it, u along it
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def slab(role, x, y, nx, ny, d0, d1, u0, z0, u1, z1):
    K.relief(role, x, y, nx, ny, d0, d1, rect(u0, z0, u1, z1))


def frame_outline(w_out, h_out, s_out, w_in, h_in, s_in):
    """A band of wall round an opening, as (u, z) points, open at the foot."""
    outer = window_outline(w_out, h_out, s_out)
    inner = window_outline(w_in, h_in, s_in)
    return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]


def strip(pts, inner, outer):
    """A band along an open (u, z) line, `outer` metres out from it (left of its travel) and `inner` in."""
    ns = []
    for a, b in zip(pts, pts[1:]):
        du, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dz)
        ns.append((-dz / ln, du / ln))

    def off(k, o):
        if k == 0 or k == len(pts) - 1:
            nn = ns[0] if k == 0 else ns[-1]
            return pts[k][0] + nn[0] * o, pts[k][1] + nn[1] * o
        a, b = ns[k - 1], ns[k]
        dot = a[0] * b[0] + a[1] * b[1]
        return pts[k][0] + o * (a[0] + b[0]) / (1 + dot), pts[k][1] + o * (a[1] + b[1]) / (1 + dot)
    return [off(k, outer) for k in range(len(pts))] + [off(k, -inner) for k in reversed(range(len(pts)))]


def arc(uc, zc, r, a0, a1, n):
    return [(uc + r * math.cos(a0 + (a1 - a0) * k / n), zc + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def ring_relief(role, x, y, nx, ny, d0, d1, uc, zc, r_out, r_in, n=10):
    for a0 in (0.0, math.pi):
        K.relief(role, x, y, nx, ny, d0, d1, arc(uc, zc, r_out, a0, a0 + math.pi, n) + arc(uc, zc, r_in, a0 + math.pi, a0, n))


def disc_relief(role, x, y, nx, ny, d0, d1, uc, zc, r, n=20):
    K.relief(role, x, y, nx, ny, d0, d1, arc(uc, zc, r, 0.0, 2 * math.pi, n)[:-1])


def win(x, y, nx, ny, z, w, h, shape='rect', band=0.22, proud=0.3, sill=True, hood=None, bars=True):
    """A window set back in its carved surround: the surround standing proud, the pane behind it with its
    glazing bars, a sill, and a hood: None, 'cornice', 'pediment' or 'segment'."""
    K.relief('trim', x, y, nx, ny, 0.0, proud, [(u, z + v) for u, v in frame_outline(w + 2 * band, h + band, shape, w, h, shape)])
    K.opening('glass', x, y, z, w, h, nx, ny, shape, 0.08)
    if bars:
        K.relief('trim', x, y, nx, ny, 0.0, 0.12, rect(-0.05, z, 0.05, z + h - (w / 2 if shape == 'round' else 0.0)))
        if shape == 'rect':
            K.relief('trim', x, y, nx, ny, 0.0, 0.12, rect(-w / 2, z + h * 0.64, w / 2, z + h * 0.64 + 0.1))
    hw = w / 2 + band + 0.06
    if sill:
        K.relief('trim', x, y, nx, ny, 0.0, proud + 0.14, rect(-hw, z - 0.26, hw, z - 0.02))
    top = z + h + band + 0.03
    if hood is not None:
        K.relief('trim', x, y, nx, ny, 0.0, proud + 0.12, rect(-hw, top, hw, top + 0.18))
    if hood == 'cornice':
        K.relief('trim', x, y, nx, ny, 0.0, proud + 0.26, rect(-hw - 0.1, top + 0.18, hw + 0.1, top + 0.36))
    elif hood == 'pediment':
        K.relief('trim', x, y, nx, ny, 0.0, proud + 0.24, [(-hw - 0.1, top + 0.18), (hw + 0.1, top + 0.18), (0.0, top + 0.18 + hw * 0.5)])
    elif hood == 'segment':
        K.relief('trim', x, y, nx, ny, 0.0, proud + 0.24, [(u, top + 0.18 + hw * 0.36 * (1 - (u / (hw + 0.1)) ** 2))
                                                           for u in [(hw + 0.1) * (k / 5 - 1) for k in range(11)]])


def cornice(role, x, y, nx, ny, u0, u1, z, out=0.6, h=0.75):
    """A cornice stepping out in three mouldings, its top at z."""
    for za, zb, o in ((z - h, z - h * 0.55, out * 0.35), (z - h * 0.55, z - h * 0.2, out * 0.7), (z - h * 0.2, z, out)):
        slab(role, x, y, nx, ny, 0.0, o, u0, za, u1, zb)


def col(x, y, nx, ny, u, z0, z1, r=0.4, out=0.2):
    """An engaged column: its octagonal shaft standing half out of the wall, its base and capital."""
    cx, cy = at(x, y, nx, ny, u, out)
    K.solid('trim', [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)],
            z0 + 0.45, z1 - 0.5)
    for za, zb, s in ((z0, z0 + 0.45, r + 0.14), (z1 - 0.5, z1, r + 0.2)):
        slab('trim', x, y, nx, ny, 0.0, out + s, u - s, za, u + s, zb)


def balustrade(x, y, nx, ny, u0, u1, z, d1=0.0, posts=()):
    """A balustrade: its plinth and rail, the balusters between, posts at `posts`."""
    d0 = d1 - 0.55
    slab('trim', x, y, nx, ny, d0 - 0.05, d1 + 0.05, u0, z, u1, z + 0.25)
    slab('trim', x, y, nx, ny, d0 - 0.05, d1 + 0.05, u0, z + 0.85, u1, z + 1.1)
    n = max(1, int((u1 - u0) / 0.6))
    for k in range(n):
        u = u0 + (k + 0.5) * (u1 - u0) / n
        if all(abs(u - p) > 0.62 for p in posts):
            slab('trim', x, y, nx, ny, d0 + 0.12, d1 - 0.12, u - 0.13, z + 0.25, u + 0.13, z + 0.85)
    for p in posts:
        slab('trim', x, y, nx, ny, d0 - 0.12, d1 + 0.12, p - 0.38, z, p + 0.38, z + 1.25)


def rustic(x, y, nx, ny, u0, u1, z0, z1, holes, course=0.85):
    """Rusticated courses standing proud, cut round the openings: holes are (u0, u1, up to z)."""
    z = z0
    while z + 0.3 < z1:
        zt = min(z + course - 0.14, z1)
        u = u0
        for a, b in sorted((a, b) for a, b, top in holes if z < top):
            if a > u:
                slab('stone', x, y, nx, ny, 0.0, 0.18, u, z, a, zt)
            u = max(u, b)
        if u < u1:
            slab('stone', x, y, nx, ny, 0.0, 0.18, u, z, u1, zt)
        z += course


# ------------------------------------------------------------------ the statues: two scans, scaled and turned for each place
def scan_source(folder, turn):
    src = import_model(folder, folder + 'Src')
    if src is None:
        print('NO SCAN', folder)
        return src
    stand_sourced(src, cut=0.2, turn=turn, height=S, z=0.0, mat=M['luStatue'], report=False)
    if len(src.data.polygons) > 3000:
        mod = src.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = 3000.0 / len(src.data.polygons)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        src.modifiers.clear()
        src.data = me
    for p in src.data.polygons:
        p.use_smooth = True
    return src


SRC = [scan_source('st-cyril', 180.0), scan_source('nepomuk', 0.0)]
STATUES = iter(range(100000))


def statue(x, y, z, h, nx, ny):
    k = next(STATUES)
    src = SRC[k % 2]
    if src is None:
        return
    ob = src.copy()
    ob.name = f'statue{k}'
    src.users_collection[0].objects.link(ob)
    ob.location = PL.p(x, y, z)
    ob.rotation_euler = (0.0, 0.0, math.atan2(ny, nx) + math.pi / 2)
    ob.scale = (h, h, h)


# ------------------------------------------------------------------ the roofs' parts: dormers, oeils-de-boeuf
def dormer(x, y, nx, ny, u, d, zb, w=2.2, h=3.4, back=3.2, hood='pediment'):
    """A stone dormer on the mansard: pilasters, an arched window in its frame, an entablature and a
    triangular or segmental pediment, its slate roof running back into the slope."""
    px, py = at(x, y, nx, ny, u)
    K.side_prism('stone', px, py, nx, ny, w, [(d - back, zb - 0.4), (d, zb - 0.4), (d, zb + h), (d - back, zb + h)])
    ww, wh = w * 0.5, h - 1.15
    K.opening('glass', *at(x, y, nx, ny, u, d), zb + 0.35, ww, wh, nx, ny, 'round', 0.12)
    K.relief('trim', px, py, nx, ny, d, d + 0.2, [(a, zb + 0.35 + b) for a, b in frame_outline(ww + 0.36, wh + 0.18, 'round', ww, wh, 'round')])
    for s in (-1, 1):
        slab('trim', px, py, nx, ny, d, d + 0.28, s * (w / 2 - 0.2) - 0.17, zb, s * (w / 2 - 0.2) + 0.17, zb + h - 0.35)
    slab('trim', px, py, nx, ny, d - 0.1, d + 0.36, -w / 2 - 0.12, zb + h - 0.35, w / 2 + 0.12, zb + h)
    if hood == 'pediment':
        K.relief('trim', px, py, nx, ny, d - 0.1, d + 0.4, [(-w / 2 - 0.22, zb + h), (w / 2 + 0.22, zb + h), (0.0, zb + h + 0.95)])
    else:
        K.relief('trim', px, py, nx, ny, d - 0.1, d + 0.4, [(u_, zb + h + 0.75 * (1 - (u_ / (w / 2 + 0.22)) ** 2))
                                                            for u_ in [(w / 2 + 0.22) * (k / 5 - 1) for k in range(11)]])
    K.relief('slate', px, py, nx, ny, d - back - 0.2, d - 0.1, [(-w / 2 - 0.15, zb + h - 0.05), (w / 2 + 0.15, zb + h - 0.05), (0.0, zb + h + 0.85)])


def oculus(x, y, nx, ny, u, d, zc, r=0.75, back=3.0):
    """An oeil-de-boeuf dormer: its round window in a carved ring under a hood and keystone, its cheeks
    and little roof running back into the slope."""
    px, py = at(x, y, nx, ny, u)
    K.side_prism('stone', px, py, nx, ny, 2 * r + 1.0, [(d - back, zc - r - 0.6), (d, zc - r - 0.6), (d, zc + r + 0.4), (d - back, zc + r + 0.4)])
    disc_relief('glass', px, py, nx, ny, d - 0.1, d + 0.06, 0.0, zc, r)
    ring_relief('trim', px, py, nx, ny, d, d + 0.3, 0.0, zc, r + 0.3, r)
    K.relief('trim', px, py, nx, ny, d, d + 0.42, strip(arc(0.0, zc, r + 0.42, 0.2, math.pi - 0.2, 8), 0.2, 0.0))
    slab('trim', px, py, nx, ny, d, d + 0.48, -0.22, zc + r + 0.05, 0.22, zc + r + 0.7)
    slab('trim', px, py, nx, ny, d - 0.1, d + 0.35, -r - 0.45, zc - r - 0.6, r + 0.45, zc - r - 0.35)
    K.relief('slate', px, py, nx, ny, d - back - 0.2, d - 0.1, [(-r - 0.55, zc + r + 0.35), (r + 0.55, zc + r + 0.35), (0.0, zc + r + 1.05)])


# ------------------------------------------------------------------ the wings' fronts
def bays(u0, u1, bay=5.4):
    n = max(1, round((u1 - u0) / bay))
    return n, (u1 - u0) / n


def upper(x, y, nx, ny, u0, u1, n, bw, show=True):
    """The wall over the ground floor: engaged columns between the bays, the piano nobile's windows under
    alternating pediments, the string course, the upper floor's windows between pilasters, the frieze,
    cornice and balustrade, and the mansard's dormers and oeils-de-boeuf."""
    if show:
        slab('trim', x, y, nx, ny, 0.0, 0.5, u0, 7.6, u1, 8.2)
        for i in range(n + 1):
            col(x, y, nx, ny, u0 + bw * i, 8.2, 15.8, r=0.36)
            slab('trim', x, y, nx, ny, 0.0, 0.22, u0 + bw * i - 0.35, 16.3, u0 + bw * i + 0.35, 18.9)
        for i in range(n):
            px, py = at(x, y, nx, ny, u0 + bw * (i + 0.5))
            win(px, py, nx, ny, 9.6, 2.0, 3.8, hood='pediment' if i % 2 else 'segment')
            win(px, py, nx, ny, 16.9, 1.8, 2.0, band=0.2, proud=0.25)
        slab('trim', x, y, nx, ny, 0.0, 0.45, u0, 15.8, u1, 16.3)
    slab('trim', x, y, nx, ny, 0.0, 0.25, u0, 18.9, u1, 19.2)
    cornice('trim', x, y, nx, ny, u0, u1, 20.0, out=1.1, h=0.8)
    balustrade(x, y, nx, ny, u0, u1, 20.0, posts=[u0 + bw * i for i in range(n + 1)])
    if show:
        for i in range(n):
            uc = u0 + bw * (i + 0.5)
            if i % 2 == 0:
                dormer(x, y, nx, ny, uc, -0.75, 21.3, hood='pediment' if i % 4 == 0 else 'segment')
            else:
                oculus(x, y, nx, ny, uc, -1.0, 23.3)


def court_front(x, y, nx, ny, u0, u1, show=True):
    """A wing's front on the court: the arcaded portico before it between its engaged columns, the
    terrace over it with its balustrade and statues, and the wall behind."""
    n, bw = bays(u0, u1)
    P = 5.0
    K.relief('stone', x, y, nx, ny, -0.5, P, rect(u0 - 0.5, -0.2, u1 + 0.5, 7.6))
    if show:
        slab('trim', x, y, nx, ny, P - 0.1, P + 0.3, u0, -0.2, u1, 0.7)
        for i in range(n):
            px, py = at(x, y, nx, ny, u0 + bw * (i + 0.5), P)
            K.opening('dark', px, py, 0.7, bw - 2.0, 5.0, nx, ny, 'round', 0.5)
            K.relief('trim', px, py, nx, ny, 0.0, 0.4, [(a, 0.7 + b) for a, b in frame_outline(bw - 1.3, 5.35, 'round', bw - 2.0, 5.0, 'round')])
            slab('trim', px, py, nx, ny, 0.0, 0.55, -0.28, 5.35, 0.28, 6.25)
        for i in range(n + 1):
            col(*at(x, y, nx, ny, 0.0, P), nx, ny, u0 + bw * i, 0.7, 6.3, r=0.4, out=0.25)
        slab('trim', x, y, nx, ny, P - 0.1, P + 0.55, u0, 6.3, u1, 7.0)
    slab('trim', x, y, nx, ny, P, P + 0.8, u0, 7.0, u1, 7.3)
    slab('trim', x, y, nx, ny, P, P + 1.05, u0, 7.3, u1, 7.6)
    posts = [u0 + bw * i for i in range(n + 1)]
    balustrade(x, y, nx, ny, u0, u1, 7.6, d1=P, posts=posts)
    for u in posts:
        slab('trim', x, y, nx, ny, P - 0.75, P + 0.2, u - 0.5, 8.85, u + 0.5, 9.1)
        sx, sy = at(x, y, nx, ny, u, P - 0.28)
        statue(sx, sy, 9.1, 2.5, nx, ny)
    upper(x, y, nx, ny, u0, u1, n, bw, show)


def outer_front(x, y, nx, ny, u0, u1):
    """A wing's outer front: rusticated ground floor with arched windows and keystones, the wall above."""
    n, bw = bays(u0, u1)
    holes = []
    slab('trim', x, y, nx, ny, 0.0, 0.35, u0, -0.2, u1, 0.6)
    for i in range(n):
        uc = u0 + bw * (i + 0.5)
        holes.append((uc - 1.55, uc + 1.55, 6.3))
        win(*at(x, y, nx, ny, uc), nx, ny, 1.6, 2.3, 4.2, shape='round', band=0.25, proud=0.35)
        slab('trim', x, y, nx, ny, 0.0, 0.55, uc - 0.3, 5.9, uc + 0.3, 6.7)
    rustic(x, y, nx, ny, u0, u1, 0.6, 7.6, holes)
    upper(x, y, nx, ny, u0, u1, n, bw)


def plain_top(x, y, nx, ny, u0, u1):
    cornice('trim', x, y, nx, ny, u0, u1, 20.0, out=1.1, h=0.8)
    balustrade(x, y, nx, ny, u0, u1, 20.0)


def mansard_prof(b0, b1, z0, run=1.8, steep=6.5, up=1.6):
    """A mansard's end profile across b0..b1: the steep lower slope in slate courses, each course's foot
    standing proud, then the low upper slope in its courses to the ridge."""
    bm_ = (b0 + b1) / 2

    def side(b, s):
        e = b + s * 0.6
        pts = [(e, z0 - 0.4)]
        for i in range(11):
            t0, t1 = i / 11, (i + 1) / 11
            pts.append((e + s * run * t0 - s * 0.14, z0 + steep * t0))
            pts.append((e + s * run * t1, z0 + steep * t1))
        top = e + s * run
        for i in range(3):
            t0, t1 = i / 3, (i + 1) / 3
            pts.append((top + (bm_ - top) * t0, z0 + steep + up * t0 + 0.09))
            pts.append((top + (bm_ - top) * t1, z0 + steep + up * t1))
        return pts
    return side(b0, 1) + list(reversed(side(b1, -1)))[1:]


ZR = 20.0 + 6.5 + 1.6


def wing_roof(along, a0, a1, b0, b1, runs, stacks):
    """A wing's mansard, its ridge roll and lead cresting over the runs left open between the pavilions,
    and its chimney stacks."""
    prism = K.prism_x if along == 'x' else K.prism_y
    prism('slate', a0, a1, mansard_prof(b0, b1, 20.0))
    bm_ = (b0 + b1) / 2
    for r0, r1 in runs:
        prism('lead', r0, r1, [(bm_ - 0.3, ZR - 0.05), (bm_ + 0.3, ZR - 0.05), (bm_ + 0.3, ZR + 0.15), (bm_, ZR + 0.32), (bm_ - 0.3, ZR + 0.15)])
        prism('lead', r0, r1, [(bm_ - 0.06, ZR + 0.95), (bm_ + 0.06, ZR + 0.95), (bm_ + 0.06, ZR + 1.08), (bm_ - 0.06, ZR + 1.08)])
        n = int((r1 - r0) / 0.9)
        for k in range(n + 1):
            a = r0 + (r1 - r0) * k / n
            if along == 'x':
                K.box('lead', a - 0.06, bm_ - 0.06, a + 0.06, bm_ + 0.06, ZR + 0.2, ZR + 0.96)
            else:
                K.box('lead', bm_ - 0.06, a - 0.06, bm_ + 0.06, a + 0.06, ZR + 0.2, ZR + 0.96)
    for a in stacks:
        for role, a_, b_, za, zb in (('stone', 0.6, 1.3, 25.0, 31.4), ('trim', 0.8, 1.5, 31.4, 31.8)):
            if along == 'x':
                K.box(role, a - a_, bm_ - b_, a + a_, bm_ + b_, za, zb)
            else:
                K.box(role, bm_ - b_, a - a_, bm_ + b_, a + a_, za, zb)
        for f in (-0.7, 0.7):
            if along == 'x':
                K.box('trim', a - 0.25, bm_ + f - 0.25, a + 0.25, bm_ + f + 0.25, 31.8, 32.5)
            else:
                K.box('trim', bm_ + f - 0.25, a - 0.25, bm_ + f + 0.25, a + 0.25, 31.8, 32.5)


for x0, y0, x1, y1 in WINGS:
    K.box('stone', x0, y0, x1, y1, -0.2, 20.0)

# the Sully wing's court front, and the Denon and Richelieu wings'; the Richelieu wing's outer front
for u0, u1 in ((-52.0, -14.0), (14.0, 52.0)):
    court_front(0.0, 52.0, 0.0, -1.0, u0, u1)
    plain_top(0.0, 68.0, 0.0, 1.0, u0, u1)
for u0, u1 in ((-46.0, -9.0), (17.0, 50.0)):
    court_front(58.0, 0.0, -1.0, 0.0, u0, u1)
    outer_front(-74.0, 0.0, -1.0, 0.0, u0, u1)
for u0, u1 in ((9.0, 46.0), (-50.0, -17.0)):
    court_front(-58.0, 0.0, 1.0, 0.0, u0, u1, show=False)
    plain_top(74.0, 0.0, 1.0, 0.0, u0, u1)
wing_roof('x', -56.0, 56.0, 52.0, 68.0, ((-52.0, -14.0), (14.0, 52.0)), (-40.0, -26.0, 26.0, 40.0))
wing_roof('y', -54.0, 50.0, -74.0, -58.0, ((-50.0, -17.0), (9.0, 46.0)), (-38.0, -28.0, 22.0, 34.0))
wing_roof('y', -54.0, 50.0, 58.0, 74.0, ((-50.0, -17.0), (9.0, 46.0)), (-38.0, -28.0, 22.0, 34.0))


# ------------------------------------------------------------------ the pavilions and their square domes
SHAPE = [(1.0, 0.0), (0.97, 0.15), (0.93, 0.35), (0.87, 0.55), (0.78, 0.72), (0.66, 0.86), (0.52, 0.95), (0.4, 1.0)]


def shape_f(t):
    for (f0, t0), (f1, t1) in zip(SHAPE, SHAPE[1:]):
        if t <= t1:
            return f0 + (f1 - f0) * (t - t0) / (t1 - t0)
    return SHAPE[-1][0]


def square_dome(name, cx, cy, hw, hd, z0, rise):
    """A square dome: its slate courses, each course's foot standing proud, lead rolls up its four hips,
    the flat top's lead cresting and a gilded finial."""
    r = math.sqrt(2) * hw
    n = max(8, int(rise / 0.75))
    prof = [(r, 0.0)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = Vector((r * shape_f(t0), rise * t0))
        b = Vector((r * shape_f(t1), rise * t1))
        nrm = Vector(((b - a).y, -(b - a).x)).normalized()
        prof.append(tuple(a + nrm * 0.2))
        prof.append(tuple(b))
    prof.append((0.0, rise))
    m = Matrix.Translation(PL.p(cx, cy, z0)) @ Matrix.Diagonal((1.0, hd / hw, 1.0, 1.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
    lathe(name + 'Dome', M['luSlate'], [(a * S, b * S) for a, b in prof], (0.0, 0.0, 0.0), segs=4, matrix=m)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pts = [PL.p(cx + sx * (hw * shape_f(t) + 0.18), cy + sy * (hd * shape_f(t) + 0.18), z0 + rise * t) for t in [j / 16 for j in range(17)]]
        tube(f'{name}Hip{k}', M['luLead'], pts, 0.26 * S)
    tw, td = hw * SHAPE[-1][0], hd * SHAPE[-1][0]
    zt = z0 + rise
    K.box('lead', cx - tw - 0.15, cy - td - 0.15, cx + tw + 0.15, cy + td + 0.15, zt - 0.3, zt + 0.35)
    K.band('lead', [(cx - tw, cy - td), (cx + tw, cy - td), (cx + tw, cy + td), (cx - tw, cy + td)], zt + 1.25, zt + 1.4, 0.15)
    for x0, y0, x1, y1 in ((cx - tw, cy - td, cx + tw, cy - td), (cx + tw, cy - td, cx + tw, cy + td), (cx + tw, cy + td, cx - tw, cy + td),
                           (cx - tw, cy + td, cx - tw, cy - td)):
        m_ = max(2, int(math.hypot(x1 - x0, y1 - y0) / 0.7))
        for j in range(m_):
            px, py = x0 + (x1 - x0) * j / m_, y0 + (y1 - y0) * j / m_
            K.box('lead', px - 0.07, py - 0.07, px + 0.07, py + 0.07, zt + 0.35, zt + 1.3)
    lathe(name + 'Finial', M['gold'], [(0.0, 0.0), (0.5 * S, 0.1 * S), (0.55 * S, 0.5 * S), (0.2 * S, 0.9 * S), (0.4 * S, 1.3 * S), (0.4 * S, 1.6 * S),
                                       (0.1 * S, 1.9 * S), (0.0, 3.4 * S)], PL.p(cx, cy, zt + 0.35), segs=10, smooth=True)


def dome_oculus(cx, cy, hw, hd, z0, rise, nx, ny):
    h = hd if ny else hw
    t = 2.7 / rise
    fx, fy = cx + nx * h, cy + ny * h
    oculus(fx, fy, nx, ny, 0.0, h * shape_f(t) - h + 0.45, z0 + 2.7, r=0.9, back=3.4)


def pav_front(fx, fy, nx, ny, W, H, kind):
    """A pavilion's front: the rusticated ground floor with its arched passage and windows; two orders of
    paired columns and pilasters; statues in niches; the central windows under pediments; the attic's
    balustrade, or the great pediment with its carving or clock and statues on it; at the Horloge the
    attic storey's caryatids."""
    hw, ca = W / 2, W * 0.17
    cols = (ca + 0.5, ca + 1.8)
    us = (ca + 2.2 + hw - 1.4) / 2
    rustic(fx, fy, nx, ny, -hw + 1.3, hw - 1.3, 0.6, 7.6, [(-2.45, 2.45, 6.8), (-us - 1.5, -us + 1.5, 6.0), (us - 1.5, us + 1.5, 6.0)])
    K.opening('dark', fx, fy, 0.6, 4.0, 5.8, nx, ny, 'round', 0.3)
    K.relief('trim', fx, fy, nx, ny, 0.0, 0.4, [(a, 0.6 + b) for a, b in frame_outline(4.8, 6.2, 'round', 4.0, 5.8, 'round')])
    slab('trim', fx, fy, nx, ny, 0.0, 0.6, -0.35, 6.15, 0.35, 7.3)
    top2 = H - 1.2 if H < 28 else 23.4
    for s in (-1, 1):
        u = s * us
        win(*at(fx, fy, nx, ny, u), nx, ny, 1.8, 2.2, 3.8, shape='round', band=0.25, proud=0.35)
        for c in cols:
            col(fx, fy, nx, ny, s * c, 8.6, 16.2, r=0.42)
            slab('trim', fx, fy, nx, ny, 0.0, 0.28, s * c - 0.36, 17.2, s * c + 0.36, top2)
        K.opening('recess', *at(fx, fy, nx, ny, u), 9.2, 1.7, 4.4, nx, ny, 'round', 0.5)
        K.relief('trim', fx, fy, nx, ny, 0.0, 0.38, [(u + a, 9.2 + b) for a, b in frame_outline(2.3, 4.7, 'round', 1.7, 4.4, 'round')])
        slab('trim', fx, fy, nx, ny, 0.0, 0.75, u - 0.6, 9.0, u + 0.6, 9.3)
        statue(*at(fx, fy, nx, ny, u, 0.45), 9.3, 2.9, nx, ny)
        slab('trim', fx, fy, nx, ny, 0.0, 0.3, u - 0.9, 14.3, u + 0.9, 15.6)
        win(*at(fx, fy, nx, ny, u), nx, ny, 18.0, 1.9, min(3.0, top2 - 19.0), hood='cornice')
    px, py = at(fx, fy, nx, ny, 0.0)
    win(px, py, nx, ny, 9.6, 2.6, 4.4, hood='segment', band=0.25, proud=0.35)
    slab('trim', fx, fy, nx, ny, 0.0, 1.1, -2.0, 8.6, 2.0, 8.9)
    for k in range(8):
        slab('trim', fx, fy, nx, ny, 0.82, 1.02, -1.75 + 0.5 * k - 0.09, 8.9, -1.75 + 0.5 * k + 0.09, 9.5)
    slab('trim', fx, fy, nx, ny, 0.75, 1.1, -2.0, 9.5, 2.0, 9.65)
    win(px, py, nx, ny, 17.9, 2.4, min(3.6, top2 - 19.2), hood='pediment', band=0.25, proud=0.35)
    if H >= 28:
        for s in (-1, 1):
            for c in cols:
                slab('trim', fx, fy, nx, ny, 0.0, 0.2, s * c - 0.4, 24.4, s * c + 0.4, H - 1.2)
                slab('trim', fx, fy, nx, ny, 0.0, 0.75, s * c - 0.42, 24.4, s * c + 0.42, 24.75)
                statue(*at(fx, fy, nx, ny, s * c, 0.45), 24.75, 3.4, nx, ny)
            win(*at(fx, fy, nx, ny, s * us), nx, ny, 25.0, 1.8, 2.4, band=0.2, proud=0.25)
        disc_relief('glass', fx, fy, nx, ny, -0.1, 0.06, 0.0, 26.6, 1.0)
        ring_relief('trim', fx, fy, nx, ny, 0.0, 0.32, 0.0, 26.6, 1.35, 1.0)
    a = ca + 2.4
    if kind == 'plain':
        balustrade(fx, fy, nx, ny, -hw + 0.3, hw - 0.3, H, d1=0.5, posts=(-hw + 0.7, -ca - 1.0, ca + 1.0, hw - 0.7))
        return
    for u0, u1 in ((-hw + 0.3, -a - 0.6), (a + 0.6, hw - 0.3)):
        balustrade(fx, fy, nx, ny, u0, u1, H, d1=0.5, posts=(u0 + 0.4, u1 - 0.4))
    rise = 4.6 if kind == 'horloge' else 4.0
    K.relief('stone', fx, fy, nx, ny, -1.6, 0.15, [(-a, H), (a, H), (0.0, H + rise)])
    K.relief('trim', fx, fy, nx, ny, -1.6, 0.75, strip([(-a - 0.45, H - 0.05), (0.0, H + rise + 0.25), (a + 0.45, H - 0.05)], 0.05, 0.6))
    zc = H + rise * 0.37
    if kind == 'horloge':
        disc_relief('dial', fx, fy, nx, ny, 0.15, 0.32, 0.0, zc, 1.35)
        ring_relief('gold', fx, fy, nx, ny, 0.15, 0.42, 0.0, zc, 1.55, 1.35, n=14)
        for ang, ln in ((math.radians(60), 1.15), (math.radians(160), 0.8)):
            c_, s_ = math.cos(ang), math.sin(ang)
            K.relief('gold', fx, fy, nx, ny, 0.32, 0.44, [(-s_ * 0.07, zc + c_ * 0.07), (c_ * ln - s_ * 0.07, zc + s_ * ln + c_ * 0.07),
                                                          (c_ * ln + s_ * 0.07, zc + s_ * ln - c_ * 0.07), (s_ * 0.07, zc - c_ * 0.07)])
        for s in (-1, 1):
            K.relief('trim', fx, fy, nx, ny, 0.15, 0.5, strip(arc(0.0, zc, 2.3, math.pi / 2 - s * 0.45, math.pi / 2 - s * 1.25, 6), 0.0, 0.35))
    else:
        ring_relief('trim', fx, fy, nx, ny, 0.15, 0.5, 0.0, zc, 1.1, 0.7)
        disc_relief('trim', fx, fy, nx, ny, 0.15, 0.32, 0.0, zc, 0.7)
        for s in (-1, 1):
            K.relief('trim', fx, fy, nx, ny, 0.15, 0.45, strip([(s * 1.2, zc + 0.3), (s * 2.2, zc - 0.25), (s * 3.4, zc + 0.05), (s * 4.3, zc - 0.5)], 0.18, 0.18))
    for u, z, d in ((0.0, H + rise + 0.25, -0.6), (-a - 0.1, H, 0.25), (a + 0.1, H, 0.25)):
        slab('trim', fx, fy, nx, ny, d - 0.5, d + 0.5, u - 0.5, z, u + 0.5, z + 0.55)
        statue(*at(fx, fy, nx, ny, u, d), z + 0.55, 2.6, nx, ny)


def pavilion(name, x0, y0, x1, y1, H, rise, fronts, oculi):
    cx, cy, hw, hd = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    K.box('stone', x0, y0, x1, y1, -0.2, H + 1.2)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for z0, z1, o in ((-0.2, 0.6, 0.35), (7.6, 8.2, 0.4), (8.2, 8.6, 0.75), (16.2, 16.8, 0.4), (16.8, 17.2, 0.7)):
        K.band('trim', out, z0, z1, o)
    if H >= 28:
        K.band('trim', out, 23.4, 24.0, 0.4)
        K.band('trim', out, 24.0, 24.4, 0.65)
    K.cornice('trim', out, H, out=1.2, h=1.2)
    for qx, qy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
        z, k = 0.6, 0
        while z + 0.5 < H - 1.2:
            a, b = (1.3, 0.8) if k % 2 == 0 else (0.8, 1.3)
            K.box('trim', qx - sx * 0.3, qy - sy * 0.3, qx + sx * a, qy + sy * b, z, z + 0.72)
            z, k = z + 0.85, k + 1
    for fx, fy, nx, ny, kind in fronts:
        pav_front(fx, fy, nx, ny, 2 * (hd if nx else hw), H, kind)
    square_dome(name, cx, cy, hw, hd, H + 1.2, rise)
    for nx, ny in oculi:
        dome_oculus(cx, cy, hw, hd, H + 1.2, rise, nx, ny)


NEAR, LEFT = (0.0, -1.0), (-1.0, 0.0)
FRONTS = {'frontW': [(-64.0, -74.0, 0.0, -1.0, 'plain'), (-76.0, -62.0, -1.0, 0.0, 'plain')],
          'frontE': [(64.0, -74.0, 0.0, -1.0, 'plain'), (52.0, -62.0, -1.0, 0.0, 'plain')],
          'midW': [(-76.0, -4.0, -1.0, 0.0, 'pediment')], 'midE': [(52.0, -4.0, -1.0, 0.0, 'pediment')],
          'cornerW': [(-76.0, 58.0, -1.0, 0.0, 'plain')], 'cornerE': [], 'horloge': [(0.0, 44.0, 0.0, -1.0, 'horloge')]}
OCULI = {'frontW': (NEAR, LEFT), 'frontE': (NEAR, LEFT), 'midW': (NEAR,), 'midE': (NEAR,), 'cornerW': (NEAR, LEFT), 'cornerE': (NEAR, LEFT),
         'horloge': (LEFT,)}
for key, (x0, y0, x1, y1, H, rise) in PAVS.items():
    pavilion(key, x0, y0, x1, y1, H, rise, FRONTS[key], OCULI[key])


# ------------------------------------------------------------------ the court's paving: its granite border and strips
def band_rect(x0, y0, x1, y1, top):
    K.solid('band', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, top)


K.band('band', [(-50.5, -74.0), (50.5, -74.0), (50.5, 41.5), (-50.5, 41.5)], -0.1, 0.07, 1.6)
K.band('band', [(-40.0, -50.0), (40.0, -50.0), (40.0, 30.0), (-40.0, 30.0)], -0.1, 0.07, 1.2)
for x in (-46.0, 46.0):
    band_rect(x - 0.4, -74.0, x + 0.4, 41.5, 0.05)
for x in (-34.0, -22.0, -10.0, 10.0, 22.0, 34.0):
    band_rect(x - 0.4, -74.0, x + 0.4, -51.2, 0.05)
    band_rect(x - 0.4, 31.2, x + 0.4, 41.5, 0.05)
band_rect(-50.5, -63.4, 50.5, -62.6, 0.06)
band_rect(-50.5, 35.6, 50.5, 36.4, 0.06)
for y in (-38.0, -26.0, -14.0, -2.0, 10.0, 22.0):
    band_rect(-50.5, y - 0.4, -41.2, y + 0.4, 0.06)
    band_rect(41.2, y - 0.4, 50.5, y + 0.4, 0.06)


# ------------------------------------------------------------------ the pyramid, the little pyramids, the pools and their fountains
def beam(a, b, nrm, w, t, lift=-0.05):
    side = (b - a).cross(nrm).normalized() * (w / 2)
    bm = K.bm('steel')

    def quad(p):
        p = p + nrm * lift
        return [bm.verts.new(PL.p(*q)) for q in (p - side, p + side, p + side + nrm * t, p - side + nrm * t)]
    add_prism(bm, quad(a), quad(b))


def glass_pyramid(cx, cy, b, h, n, edge, bar, z0=0.3):
    """A glass pyramid: its panes, the steel members of its lattice standing proud in the two directions of
    its slanting edges so the panes are diamonds, its heavier edges and foot."""
    T = Vector((cx, cy, z0 + h))
    C = [Vector((cx - b / 2, cy - b / 2, z0)), Vector((cx + b / 2, cy - b / 2, z0)), Vector((cx + b / 2, cy + b / 2, z0)), Vector((cx - b / 2, cy + b / 2, z0))]
    bm = K.bm('pglass')
    vs = [bm.verts.new(PL.p(*c)) for c in C]
    vt = bm.verts.new(PL.p(*T))
    for i in range(4):
        bm.faces.new((vs[i], vs[(i + 1) % 4], vt))
    bm.faces.new(vs)
    for i in range(4):
        A, B = C[i], C[(i + 1) % 4]
        nrm = (B - A).cross(T - A).normalized()
        if nrm.dot(A - Vector((cx, cy, z0))) < 0:
            nrm = -nrm
        beam(A, T, nrm, edge, edge)
        beam(A, B, nrm, edge, edge)
        for j in range(1, n):
            t = j / n
            P = A + (B - A) * t
            beam(P, B + (T - B) * (1 - t), nrm, bar, bar * 0.8)
            beam(P, A + (T - A) * t, nrm, bar, bar * 0.8)
    K.band('granite', [(c.x, c.y) for c in C], -0.1, z0, 0.7)
    K.box('hall', cx - b / 2 + 0.4, cy - b / 2 + 0.4, cx + b / 2 - 0.4, cy + b / 2 - 0.4, -0.2, 0.1)


glass_pyramid(PX, PY, PB, PH, 14, 0.6, 0.42)
for k, (x, y) in enumerate(((0.0, 19.0), (-29.0, PY), (29.0, PY))):
    glass_pyramid(x, y, 9.0, 5.5, 5, 0.3, 0.2)

JETS = []
for cx_, cy_ in ((-40.0, 30.0), (40.0, 30.0), (-40.0, -50.0), (40.0, -50.0)):
    sx, sy = (1 if cx_ > 0 else -1), (1 if cy_ > PY else -1)
    C = (cx_, cy_)
    A = (cx_ - sx * 24.0, cy_)
    B = (cx_, cy_ - sy * 24.0)
    Mid = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    for tri in ((C, A, Mid), (C, Mid, B)):
        water = offset_outline(list(tri), -1.9)
        K.band('granite', water, -0.2, 0.6, 0.9)
        K.solid('water', water, -0.3, 0.38)
        gx, gy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
        JETS.append((gx, gy))
for k, (x, y) in enumerate(JETS):
    lathe(f'jet{k}', M['luJet'], [(0.5 * S, 0.0), (0.3 * S, 0.5 * S), (0.16 * S, 1.6 * S), (0.07 * S, 2.6 * S), (0.0, 2.9 * S)], PL.p(x, y, 0.38),
          segs=10, smooth=True)
    lathe(f'jetFoam{k}', M['luJet'], [(1.1 * S, 0.0), (0.9 * S, 0.12 * S), (0.0, 0.18 * S)], PL.p(x, y, 0.36), segs=14, smooth=True)


# ------------------------------------------------------------------ lamps
def lamp(x, y, k):
    """A lamp: its moulded foot, a tapering post with a collar, the lantern with its corner posts, glass,
    cap and finial."""
    lathe(f'lampPost{k}', M['luIron'], [(0.4 * S, 0.0), (0.4 * S, 0.35 * S), (0.26 * S, 0.5 * S), (0.2 * S, 0.7 * S), (0.26 * S, 0.8 * S), (0.15 * S, 0.95 * S),
                                         (0.12 * S, 4.4 * S), (0.24 * S, 4.5 * S), (0.24 * S, 4.62 * S), (0.32 * S, 4.72 * S), (0.0, 4.73 * S)], PL.p(x, y, 0.0), segs=10)
    for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.box('iron', x + dx * 0.32 - 0.05, y + dy * 0.32 - 0.05, x + dx * 0.32 + 0.05, y + dy * 0.32 + 0.05, 4.73, 5.7)
    K.box('lampGlass', x - 0.28, y - 0.28, x + 0.28, y + 0.28, 4.75, 5.68)
    lathe(f'lampCap{k}', M['luIron'], [(0.5 * S, 0.0), (0.5 * S, 0.08 * S), (0.08 * S, 0.45 * S), (0.0, 0.47 * S)], (0.0, 0.0, 0.0), segs=4,
          matrix=Matrix.Translation(PL.p(x, y, 5.7)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    lathe(f'lampFinial{k}', M['luIron'], [(0.0, 0.0), (0.1 * S, 0.06 * S), (0.1 * S, 0.16 * S), (0.0, 0.26 * S)], PL.p(x, y, 6.15), segs=8, smooth=True)


LAMPS = [(-47.5, -66.0), (47.5, -66.0), (-47.5, -38.0), (47.5, -38.0), (-47.5, -8.0), (47.5, -8.0), (-47.5, 22.0), (47.5, 22.0), (-30.0, 39.0),
         (30.0, 39.0), (-60.0, -80.0), (60.0, -80.0)]
for k, (lx, ly) in enumerate(LAMPS):
    lamp(lx, ly, k)


# ------------------------------------------------------------------ the Carrousel side: clipped hedges round their lawns, plane trees in groups
def hedge(x0, y0, x1, y1, h=1.2, w=1.3):
    """A clipped hedge, its top chamfered."""
    if abs(y1 - y0) < 1e-6:
        b = y0
        K.prism_x('hedge', min(x0, x1), max(x0, x1), [(b - w / 2, -0.1), (b + w / 2, -0.1), (b + w / 2, h - 0.3), (b + w / 2 - 0.3, h), (b - w / 2 + 0.3, h),
                                                     (b - w / 2, h - 0.3)])
    else:
        b = x0
        K.prism_y('hedge', min(y0, y1), max(y0, y1), [(b - w / 2, -0.1), (b + w / 2, -0.1), (b + w / 2, h - 0.3), (b + w / 2 - 0.3, h), (b - w / 2 + 0.3, h),
                                                     (b - w / 2, h - 0.3)])


TOPIARY = []
for x0, y0, x1, y1 in PARTERRES:
    hedge(x0 - 0.65, y0, x1 + 0.65, y0)
    hedge(x0 - 0.65, y1, x1 + 0.65, y1)
    hedge(x0, y0 + 0.65, x0, y1 - 0.65, h=1.18)
    hedge(x1, y0 + 0.65, x1, y1 - 0.65, h=1.18)
    for k in range(3):
        TOPIARY.append((x0 + (x1 - x0) * (k + 1) / 4, (y0 + y1) / 2))
for k, (x, y) in enumerate(TOPIARY):
    lathe(f'topiary{k}', M['luHedge'], [(1.3 * S, 0.0), (1.4 * S, 0.5 * S), (1.0 * S, 1.6 * S), (0.5 * S, 2.6 * S), (0.0, 3.2 * S)], PL.p(x, y, -0.1),
          segs=12, smooth=True)
for s in (-1, 1):
    hedge(s * 82.8, -70.0, s * 82.8, 62.0)
hedge(-60.0, 78.8, 60.0, 78.8)

HEDGES = [(x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0) for x0, y0, x1, y1 in PARTERRES]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S
    if foot_d(xm, ym) < 7.0 + m or sdf_rect(xm, ym, COURT) < 2.0 + m or sdf_rect(xm, ym, FRONT) < 1.0 + m:
        return True
    if abs(abs(xm) - 82.8) < 1.5 + m and ym < 63.0 or abs(ym - 78.8) < 1.5 + m and abs(xm) < 61.0:
        return True
    return any(sdf_rect(xm, ym, h_) < 0.5 + m for h_ in HEDGES)


PLANE = ('#4f8a3a', '#5b9641', '#467d33')
for (gx, gy, gr), seed in (((-97.0, 36.0, 9.0), 71), ((-98.0, -20.0, 9.0), 72), ((97.0, 36.0, 9.0), 73), ((98.0, -20.0, 9.0), 74),
                           ((-36.0, 92.0, 10.0), 75), ((36.0, 92.0, 10.0), 76)):
    cx, cy = PL.xy(gx, gy)
    wood(land, area=(cx, cy, gr * S), kind='broadleaf', size=0.06, density=1.8, cap=12, seed=seed, gaps=0.05, edge=0.2, colours=PLANE, avoid=keep_clear)
grass_drifts(land, area=None, size=0.018, density=1.6, cap=240, seed=78, colours=('#79a94e', '#6a9a44', '#84b057'), avoid=keep_clear)

spots = [(-8.0, -34.0), (6.0, -36.0), (-3.0, -44.0), (12.0, -46.0), (-14.0, -40.0), (20.0, -31.0), (-22.0, -28.0), (-32.0, -30.0), (20.0, -38.0),
         (-44.0, -20.0), (44.0, -24.0), (-34.0, -2.0), (36.0, -2.0), (-8.0, 26.0), (16.0, 28.0), (-6.0, 34.0), (8.0, 37.0), (-42.0, 34.0),
         (40.0, 34.0), (-12.0, -58.0), (10.0, -62.0), (-28.0, -66.0), (26.0, -58.0), (0.0, -70.0), (-40.0, -60.0), (42.0, -68.0), (-4.0, -54.0),
         (-14.0, -78.0), (12.0, -80.0), (-2.0, -88.0), (3.0, -100.0), (-62.0, -88.0), (64.0, -86.0), (-50.0, -78.0), (50.0, -77.0),
         (-36.0, -12.0), (35.0, -2.0), (-24.0, 12.0), (24.0, 6.0)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=93)

K.build({'stone': M['luStone'], 'trim': M['luTrim'], 'recess': M['luRecess'], 'slate': M['luSlate'], 'lead': M['luLead'], 'glass': M['luGlass'],
         'dark': M['shadow'], 'gold': M['gold'], 'dial': M['luDial'], 'band': M['luBand'], 'granite': M['luGranite'], 'water': M['luWater'],
         'pglass': M['luPGlass'], 'steel': M['luSteel'], 'hall': M['luHall'], 'hedge': M['luHedge'], 'iron': M['luIron'], 'lampGlass': M['luLampGlass']})

for src in SRC:
    if src is not None:
        bpy.data.objects.remove(src)
bpy.context.view_layer.update()
R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('louvre')
