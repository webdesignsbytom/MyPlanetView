# Shared parts for the high-quality models laid out in metres (hq.py's Plan): the details every landmark
# is to have by "The standard" in HQ-MODELS.md, built once here so each model calls them instead of
# building them again. A Kit collects a model's geometry by role (a name for a material: 'stone',
# 'trim', 'glass', 'roof' ...): solids in one bmesh per role, openings (windows, doors, panels) in
# lists per role and depth, small round things (crockets, finials, fruit) as blobs per role; build()
# turns them into objects with the materials the model gives for its roles.
#
# Walls are given by a point on their face and their outward normal (nx, ny); u runs along a wall
# (the normal turned a quarter left, (-ny, nx)) and d out from it. Every size is in metres.
from hq import *
from hq import window_outline

__all__ = ['Kit', 'offset_outline', 'coursed_profile']


def coursed_profile(a0, a1, z0, ridge, z1, courses, lip=0.12):
    """A gable roof's end profile as (across, z) points for prism_x or prism_y: eaves at a0 and a1 at
    height z0, the ridge at `ridge` at height z1, each slope stepped in `courses` courses (shingles,
    tiles, slates), each course's lower edge standing `lip` metres proud of the one below, so every
    course casts its own shadow line."""
    def slope(a):
        pts = [(a, z0)]
        for i in range(courses):
            t0, t1 = i / courses, (i + 1) / courses
            pts.append((a + (ridge - a) * t0, z0 + (z1 - z0) * t0 + lip))
            pts.append((a + (ridge - a) * t1, z0 + (z1 - z0) * t1))
        return pts
    return slope(a0) + list(reversed(slope(a1)))[1:]


def offset_outline(pts, out):
    """A polygon's outline moved `out` metres outward (inward when negative), its corners mitred."""
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    ring = pts if area > 0 else list(reversed(pts))
    n = len(ring)
    normals = []
    for k in range(n):
        (x0, y0), (x1, y1) = ring[k], ring[(k + 1) % n]
        length = math.hypot(x1 - x0, y1 - y0)
        normals.append(((y1 - y0) / length, -(x1 - x0) / length))
    moved = []
    for k in range(n):
        (ax, ay), (bx, by) = normals[k - 1], normals[k]
        dot = ax * bx + ay * by
        moved.append((ring[k][0] + out * (ax + bx) / (1.0 + dot), ring[k][1] + out * (ay + by) / (1.0 + dot)))
    return moved if area > 0 else list(reversed(moved))


class Kit:
    def __init__(self, plan):
        self.pl = plan
        self.S = plan.S
        self.solids = {}
        self.openings = {}
        self.blobs = {}

    # ------------------------------------------------------------------ collecting and building
    def bm(self, role):
        return self.solids.setdefault(role, bmesh.new())

    def opening(self, role, x, y, z, w, h, nx, ny, shape='rect', depth=0.3):
        """An opening's slab standing on a wall, `depth` metres thick about the wall's face."""
        self.pl.opening(self.openings.setdefault((role, round(depth, 3)), []), x, y, z, w, h, nx, ny, shape)

    def blob(self, role, x, y, z, r, squat=1.0):
        self.blobs.setdefault(role, []).append((self.pl.p(x, y, z), r * self.S, squat))

    def build(self, mats, name=''):
        """Makes the objects, each role with its material (mats: role -> material)."""
        for role, bm in self.solids.items():
            finish(f'{name}{role}', bm, mats[role], smooth_sides=False)
        for (role, depth), specs in self.openings.items():
            windows(f'{name}{role}{depth}', mats[role], specs, depth=depth * self.S)
        for role, blobs in self.blobs.items():
            blob_cloud(f'{name}{role}Blobs', mats[role], blobs, subdivisions=1)

    # ------------------------------------------------------------------ plain solids
    def box(self, role, x0, y0, x1, y1, z0, z1):
        self.pl.box(self.bm(role), min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z0, z1)

    def turned_box(self, role, cx, cy, w, d, z0, z1, a):
        self.pl.turned_box(self.bm(role), cx, cy, w, d, z0, z1, a)

    def solid(self, role, outline, z0, z1):
        self.pl.solid(self.bm(role), outline, z0, z1)

    def prism_x(self, role, x0, x1, prof):
        self.pl.prism_x(self.bm(role), x0, x1, prof)

    def prism_y(self, role, y0, y1, prof):
        self.pl.prism_y(self.bm(role), y0, y1, prof)

    def relief(self, role, x, y, nx, ny, d0, d1, profile):
        """A shape drawn on a wall, as (u along it, z) points, standing out from d0 to d1 metres."""
        bm, pl = self.bm(role), self.pl
        add_prism(bm, [bm.verts.new(pl.p(x - ny * u + nx * d1, y + nx * u + ny * d1, z)) for u, z in profile],
                  [bm.verts.new(pl.p(x - ny * u + nx * d0, y + nx * u + ny * d0, z)) for u, z in profile])

    def side_prism(self, role, x, y, nx, ny, w, profile):
        """A shape seen side-on, as (d out from the wall, z) points, w metres wide along the wall."""
        bm, pl = self.bm(role), self.pl
        add_prism(bm, [bm.verts.new(pl.p(x - ny * w / 2 + nx * d, y + nx * w / 2 + ny * d, z)) for d, z in profile],
                  [bm.verts.new(pl.p(x + ny * w / 2 + nx * d, y - nx * w / 2 + ny * d, z)) for d, z in profile])

    # ------------------------------------------------------------------ mouldings round a building
    def band(self, role, outline, z0, z1, out):
        """A moulding round a building: a ring from its walls out to `out` metres, z0 to z1. Only a
        ring, never a slab across the building, so its top never lies on the building's own."""
        outer = offset_outline(outline, out)
        n = len(outline)
        for k in range(n):
            j = (k + 1) % n
            self.solid(role, [outline[k], outline[j], outer[j], outer[k]], z0, z1)

    def plinth(self, role, outline, h=1.2, out=0.3):
        self.band(role, outline, -0.2, h, out)
        self.band(role, outline, h - 0.01, h + 0.2, out * 0.5)

    def string_course(self, role, outline, z, out=0.25, h=0.35):
        self.band(role, outline, z - h / 2, z + h / 2, out)

    def cornice(self, role, outline, z, out=0.7, h=1.0):
        """A cornice stepping out in three mouldings, its top at z."""
        self.band(role, outline, z - h, z - h * 0.6, out * 0.35)
        self.band(role, outline, z - h * 0.6, z - h * 0.25, out * 0.7)
        self.band(role, outline, z - h * 0.25, z, out)

    # ------------------------------------------------------------------ windows and doors
    def window(self, x, y, z, w, h, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, hood=None, bars=True, depth=0.3):
        """A window in its frame, with a sill, its panes divided, and a hood: None, 'cornice' (a
        little cornice) or 'pediment' (a triangle)."""
        m = max(0.18, min(w, h) * 0.14)
        self.opening(frame, x, y, z - m * 0.5, w + 2 * m, h + 1.5 * m, nx, ny, shape, depth)
        self.opening(glass, x, y, z, w, h, nx, ny, shape, depth + 0.06)
        if bars and shape == 'rect':
            self.opening(frame, x, y, z, max(0.08, w * 0.07), h, nx, ny, 'rect', depth + 0.12)
            self.opening(frame, x, y, z + h * 0.62, w, max(0.08, h * 0.05), nx, ny, 'rect', depth + 0.12)
        if sill:
            hw = w / 2 + m + 0.25
            self.relief(frame, x, y, nx, ny, -0.1, depth / 2 + 0.3, [(-hw, z - m - 0.2), (hw, z - m - 0.2), (hw, z - m + 0.05), (-hw, z - m + 0.05)])
        top = z + h + m
        hw = w / 2 + m + 0.35
        if hood == 'cornice':
            self.relief(frame, x, y, nx, ny, -0.1, depth / 2 + 0.35, [(-hw, top + 0.1), (hw, top + 0.1), (hw, top + 0.4), (-hw, top + 0.4)])
        elif hood == 'pediment':
            self.relief(frame, x, y, nx, ny, -0.1, depth / 2 + 0.3, [(-hw, top + 0.1), (hw, top + 0.1), (0.0, top + 0.1 + hw * 0.55)])

    def gothic_window(self, x, y, z, w, h, nx, ny, lights=2, frame='trim', glass='glass', depth=0.35):
        """A pointed window: its frame and hood mould, mullions dividing it into lights, and an oculus
        of tracery in its head."""
        self.opening(frame, x, y, z - 0.4, w + 1.3, h + 1.0, nx, ny, 'pointed', depth * 0.5)
        self.opening(frame, x, y, z - 0.2, w + 0.6, h + 0.45, nx, ny, 'pointed', depth)
        self.opening(glass, x, y, z, w, h, nx, ny, 'pointed', depth + 0.06)
        spring = h - w * 0.62
        for k in range(1, lights):
            u = -w / 2 + w * k / lights
            self.opening(frame, x - ny * u, y + nx * u, z, max(0.15, w * 0.06), spring + w * 0.1, nx, ny, 'rect', depth + 0.14)
        if lights > 1:
            r = w * 0.22
            self.opening(frame, x, y, z + spring + w * 0.08, 2 * r, 2 * r, nx, ny, 'round', depth + 0.14)
            self.opening(glass, x, y, z + spring + w * 0.08 + r * 0.3, r * 1.1, r * 1.1, nx, ny, 'round', depth + 0.2)
        hw = w / 2 + 0.6
        self.relief(frame, x, y, nx, ny, -0.1, depth / 2 + 0.28, [(-hw, z - 0.55), (hw, z - 0.55), (hw, z - 0.3), (-hw, z - 0.3)])

    def rose(self, x, y, z, r, nx, ny, frame_mat, glass_mat, spokes=16, name='rose'):
        """A rose window: its glass, a stone rim, an inner ring and spokes of tracery."""
        pl, S = self.pl, self.S
        rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        cylinder(f'{name}Glass', glass_mat, r * S, 0.5 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(pl.p(x - nx * 0.25, y - ny * 0.25, z)) @ rot)
        annulus(f'{name}Rim', frame_mat, (r + 0.9) * S, r * S, 0.0, 0.8 * S, segs=48, matrix=Matrix.Translation(pl.p(x, y, z)) @ rot)
        annulus(f'{name}Ring', frame_mat, r * 0.42 * S, r * 0.3 * S, 0.0, 0.6 * S, segs=32, matrix=Matrix.Translation(pl.p(x, y, z)) @ rot)
        c = pl.p(x + nx * 0.3, y + ny * 0.3, z)
        tan = Vector((-ny, nx, 0.0))
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            d = tan * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
            bar(f'{name}Spoke{k}', frame_mat, c + d * r * 0.36 * S, c + d * r * S, 0.28 * S)

    def row(self, role, x0, y0, x1, y1, n, z, w, h, shape='round', depth=0.25):
        """n openings spread along a wall from (x0, y0) to (x1, y1), its normal to the right of that
        line: a row of blind arches, the little arched frieze under brick eaves, a gallery."""
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        for k in range(n):
            t = (k + 0.5) / n
            self.opening(role, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape, depth)

    # ------------------------------------------------------------------ doorways
    @staticmethod
    def arch_band(w_out, h_out, w_in, h_in, shape):
        """An arch's band between two openings, as (u, z) points: open at the foot, up one side, over
        and down the other."""
        outer = window_outline(w_out, h_out, shape)
        inner = window_outline(w_in, h_in, shape)
        return [outer[1]] + outer[2:] + [outer[0], inner[0]] + list(reversed(inner[2:])) + [inner[1]]

    def portal(self, x, y, z, w, h, nx, ny, orders=3, shape='pointed', frame='trim', inner='shade', door='door', gable=0.0,
               crockets=None, step=0.55):
        """A doorway in its orders of arches: each order an arched band round the one inside it,
        standing out a step further, the door at the heart; with `gable` a gable of that height over
        it, crockets up its edges and a finial."""
        sizes = [(w + 2 * step * k, h + step * 1.1 * k) for k in range(orders + 1)]
        for k in range(1, orders + 1):
            (wo, ho), (wi, hi) = sizes[k], sizes[k - 1]
            self.relief(frame if k % 2 else inner, x, y, nx, ny, -0.2, 0.12 + 0.28 * k, [(u, z + v) for u, v in self.arch_band(wo, ho, wi, hi, shape)])
        self.opening(door, x, y, z, w, h, nx, ny, shape, 0.2)
        if gable:
            wo, ho = sizes[-1]
            hw, base, d1 = wo / 2 + 0.3, z + ho - 0.3, 0.12 + 0.28 * orders
            self.relief(frame, x, y, nx, ny, -0.2, d1, [(-hw, base), (hw, base), (0.0, base + gable)])
            if crockets:
                for t in (0.2, 0.4, 0.6, 0.8):
                    for s in (-1, 1):
                        u = s * hw * (1 - t)
                        self.blob(crockets, x - ny * u + nx * d1 * 0.8, y + nx * u + ny * d1 * 0.8, base + gable * t + 0.25, 0.35)
                self.blob(crockets, x + nx * d1 * 0.8, y + ny * d1 * 0.8, base + gable + 0.5, 0.55, 1.4)

    # ------------------------------------------------------------------ structure
    def buttress(self, x, y, nx, ny, w, depth, h, steps=2, role='stone', z0=-0.2):
        """A buttress against a wall, stepping in as it rises, each stage's top sloped back."""
        for i in range(steps):
            d = depth * (1.0 - 0.38 * i)
            d_next = depth * (1.0 - 0.38 * (i + 1)) if i + 1 < steps else 0.0
            za, zb = z0 + (h - z0) * i / steps, z0 + (h - z0) * (i + 1) / steps
            self.side_prism(role, x, y, nx, ny, w, [(-0.3, za), (d, za), (d, zb - 0.9), (d_next, zb), (-0.3, zb)])

    def flying_buttress(self, ax, ay, az, bx, by, bz, w=0.8, thick=1.1, drop=4.0, role='stone'):
        """A flying buttress from a pier's top (a) to a wall (b): a straight top on an arched underside."""
        bm, pl = self.bm(role), self.pl
        length = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / length, (by - ay) / length
        px, py = -uy * w / 2, ux * w / 2
        prof = []
        for k in range(9):
            t = k / 8
            prof.append((t, az + (bz - az) * t + thick))
        for k in range(8, -1, -1):
            t = k / 8
            prof.append((t, (az - drop) + (bz - 0.6 - (az - drop)) * math.sin(t * math.pi / 2)))
        add_prism(bm, [bm.verts.new(pl.p(ax + (bx - ax) * t + px, ay + (by - ay) * t + py, z)) for t, z in prof],
                  [bm.verts.new(pl.p(ax + (bx - ax) * t - px, ay + (by - ay) * t - py, z)) for t, z in prof])

    def pilasters(self, x0, y0, x1, y1, n, z0, z1, w=0.9, out=0.3, role='trim', capitals=True):
        """n + 1 pilasters spread along a wall from (x0, y0) to (x1, y1), its normal to the right of that line."""
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        for k in range(n + 1):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            self.relief(role, x, y, nx, ny, -0.2, out, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)])
            if capitals:
                self.relief(role, x, y, nx, ny, -0.2, out + 0.2, [(-w / 2 - 0.15, z1 - 0.5), (w / 2 + 0.15, z1 - 0.5), (w / 2 + 0.15, z1), (-w / 2 - 0.15, z1)])
                self.relief(role, x, y, nx, ny, -0.2, out + 0.15, [(-w / 2 - 0.1, z0), (w / 2 + 0.1, z0), (w / 2 + 0.1, z0 + 0.5), (-w / 2 - 0.1, z0 + 0.5)])

    def colonnade(self, x0, y0, x1, y1, n, z0, h, r, mat, cap_mat=None, name='col'):
        """n columns with their bases and capitals from (x0, y0) to (x1, y1)."""
        for k in range(n):
            t = k / (n - 1) if n > 1 else 0.5
            column(f'{name}{k}', mat, *self.pl.xy(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), self.pl.p(0, 0, z0).z, h * self.S, r * self.S,
                   cap_mat=cap_mat, segs=14)

    def pediment(self, x0, y0, x1, y1, z, rise, out=0.6, role='trim', fill=None):
        """A pediment on a wall from (x0, y0) to (x1, y1): its raking cornices and the tympanum inside."""
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        cx, cy, hw = (x0 + x1) / 2, (y0 + y1) / 2, length / 2
        self.relief(role, cx, cy, nx, ny, -0.3, out, [(-hw - 0.4, z), (hw + 0.4, z), (hw + 0.4, z + 0.5), (0.0, z + rise + 0.6), (-hw - 0.4, z + 0.5)])
        self.relief(fill or role, cx, cy, nx, ny, -0.3, out - 0.25, [(-hw + 0.6, z + 0.5), (hw - 0.6, z + 0.5), (0.0, z + rise - 0.1)])

    def stepped_gable(self, role, x0, y0, x1, y1, z, rise, steps=5, d0=-0.4, d1=0.4, coping=None):
        """A crow-stepped gable on the wall from (x0, y0) to (x1, y1), its foot at z, `rise` high,
        climbing in `steps` steps each side to a top step; each step capped in `coping` when given."""
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        cx, cy, hw = (x0 + x1) / 2, (y0 + y1) / 2, length / 2
        sw, sh = hw / (steps + 0.5), rise / (steps + 1)
        prof = [(-hw, z)]
        for i in range(steps):
            prof += [(-hw + i * sw, z + (i + 1) * sh), (-hw + (i + 1) * sw, z + (i + 1) * sh)]
        prof += [(-sw * 0.5, z + rise), (sw * 0.5, z + rise)]
        for i in reversed(range(steps)):
            prof += [(hw - (i + 1) * sw, z + (i + 1) * sh), (hw - i * sw, z + (i + 1) * sh)]
        prof.append((hw, z))
        self.relief(role, cx, cy, nx, ny, d0, d1, prof)
        if coping:
            for i in range(steps):
                for s in (-1, 1):
                    u = s * (hw - (i + 0.5) * sw)
                    self.relief(coping, cx, cy, nx, ny, d0 - 0.08, d1 + 0.08, [(u - sw / 2 - 0.05, z + (i + 1) * sh), (u + sw / 2 + 0.05, z + (i + 1) * sh),
                                                                              (u + sw / 2 + 0.05, z + (i + 1) * sh + 0.25), (u - sw / 2 - 0.05, z + (i + 1) * sh + 0.25)])
            self.relief(coping, cx, cy, nx, ny, d0 - 0.08, d1 + 0.08, [(-sw * 0.55, z + rise), (sw * 0.55, z + rise), (sw * 0.55, z + rise + 0.25), (-sw * 0.55, z + rise + 0.25)])

    def hip(self, role, x0, y0, x1, y1, z, rise, over=0.4):
        """A hipped roof over a rectangle, its eaves `over` beyond the walls (a pyramid when square)."""
        xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
        cx, cy, r = (xa + xb) / 2, (ya + yb) / 2, abs((xb - xa) - (yb - ya)) / 2
        if xb - xa >= yb - ya:
            top = [(cx - r, cy - 0.02), (cx + r, cy - 0.02), (cx + r, cy + 0.02), (cx - r, cy + 0.02)]
        else:
            top = [(cx - 0.02, cy - r), (cx + 0.02, cy - r), (cx + 0.02, cy + r), (cx - 0.02, cy + r)]
        bm = self.bm(role)
        add_prism(bm, [bm.verts.new(self.pl.p(px, py, z)) for px, py in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))],
                  [bm.verts.new(self.pl.p(px, py, z + rise)) for px, py in top])

    # ------------------------------------------------------------------ the skyline
    def spire(self, x, y, z0, r, h, mat, sides=8, crockets=None, finial='ball', finial_mat=None, bands=(), band_mat=None, name='spire'):
        """A spire: its cone of `sides`, crockets up its edges (a role), gilt bands round it, and a
        ball, a cross or a stone finial (in the crockets' role) at its tip."""
        pl, S = self.pl, self.S
        lathe(name, mat, [(r * S, 0.0), (r * S, 0.4 * S), (0.0, h * S)], pl.p(x, y, z0), segs=sides)
        if crockets:
            for k in range(sides):
                a = 2 * math.pi * k / sides
                for t in (0.22, 0.42, 0.62, 0.8):
                    rr = r * (1 - t)
                    self.blob(crockets, x + rr * math.cos(a), y + rr * math.sin(a), z0 + h * t, max(0.25, r * 0.13))
        for t in bands:
            rr = r * (1 - t)
            lathe(f'{name}Band{t:.2f}', band_mat or M['gold'], [((rr + 0.15) * S, 0.0), ((rr + 0.15) * S, 0.5 * S), (0.0, 0.5 * S)],
                  pl.p(x, y, z0 + h * t - 0.25), segs=sides)
        top = z0 + h
        fmat = finial_mat or M['gold']
        if finial in ('ball', 'cross'):
            lathe(f'{name}Ball', fmat, [(0.0, 0.0), (0.45 * S, 0.22 * S), (0.45 * S, 0.62 * S), (0.0, 0.9 * S)], pl.p(x, y, top - 0.2), segs=12, smooth=True)
        if finial == 'cross':
            cylinder(f'{name}Cross', fmat, 0.09 * S, 2.6 * S, pl.p(x, y, top + 0.5), segs=6)
            bar(f'{name}CrossBar', fmat, pl.p(x - 0.7, y, top + 2.3), pl.p(x + 0.7, y, top + 2.3), 0.16 * S)
        if finial == 'stone':
            self.blob(crockets, x, y, top + 0.3, max(0.35, r * 0.2), 1.5)

    def pinnacle(self, x, y, z0, h, w, shaft='stone', top='trim', crockets=None):
        """A pinnacle: its shaft with a little gable on each face, then a crocketed spirelet and a finial."""
        sz = z0 + 0.45 * h
        self.box(shaft, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z0, sz)
        for nx, ny in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
            self.relief(top, x + nx * w / 2, y + ny * w / 2, nx, ny, -0.05, 0.12, [(-w / 2, sz - w * 0.2), (w / 2, sz - w * 0.2), (0.0, sz + w * 0.6)])
        self.box(top, x - w * 0.6, y - w * 0.6, x + w * 0.6, y + w * 0.6, sz, sz + 0.25)
        bm, pl = self.bm(top), self.pl
        hw = w * 0.5
        base = [bm.verts.new(pl.p(x + dx, y + dy, sz + 0.25)) for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
        tip = bm.verts.new(pl.p(x, y, z0 + h))
        for k in range(4):
            bm.faces.new((base[k], base[(k + 1) % 4], tip))
        bm.faces.new(list(reversed(base)))
        if crockets:
            for dx, dy in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)):
                for f in (0.35, 0.65):
                    self.blob(crockets, x + dx * (1 - f), y + dy * (1 - f), sz + 0.25 + (z0 + h - sz - 0.25) * f, w * 0.18)
            self.blob(crockets, x, y, z0 + h + w * 0.12, w * 0.22, 1.3)

    def parapet(self, points, z, closed=False, h=1.0, spacing=1.0, role='trim'):
        """A balustrade: a rail on balusters along a line of points."""
        segs = list(zip(points, points[1:])) + ([(points[-1], points[0])] if closed else [])
        for (ax, ay), (bx, by) in segs:
            length = math.hypot(bx - ax, by - ay)
            a = math.atan2(by - ay, bx - ax)
            self.turned_box(role, (ax + bx) / 2, (ay + by) / 2, length + 0.3, 0.45, z + h - 0.25, z + h, a)
            self.turned_box(role, (ax + bx) / 2, (ay + by) / 2, length + 0.2, 0.4, z, z + 0.18, a)
            n = max(1, int(length / spacing))
            for k in range(n + 1):
                t = k / n
                self.turned_box(role, ax + (bx - ax) * t, ay + (by - ay) * t, 0.22, 0.22, z + 0.18, z + h - 0.25, a)

    def merlons(self, points, z, closed=True, w=0.95, h=1.3, step=1.7, depth=0.7, role='stone', caps=None):
        """Merlons along the edge of a roof, with little pointed caps when `caps` names a role."""
        segs = list(zip(points, points[1:])) + ([(points[-1], points[0])] if closed else [])
        for (ax, ay), (bx, by) in segs:
            length = math.hypot(bx - ax, by - ay)
            a = math.atan2(by - ay, bx - ax)
            n = max(1, int(length / step))
            for k in range(n):
                t = (k + 0.5) / n
                x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                self.turned_box(role, x, y, w, depth, z - 0.1, z + h, a)
                if caps:
                    bmesh.ops.create_cone(self.bm(caps), cap_ends=True, segments=4, radius1=w * 0.66 * self.S, radius2=0.0, depth=0.8 * self.S,
                                          matrix=Matrix.Translation(self.pl.p(x, y, z + h + 0.4)) @ Matrix.Rotation(a + math.pi / 4, 4, 'Z'))

    def dome(self, x, y, z, r, rise, mat, ribs=0, rib_mat=None, drum=0.0, drum_mat=None, cornice_mat=None, drum_windows=0, frame='trim',
             glass='glass', lantern_mat=None, finial='ball', finial_mat=None, name='dome'):
        """A dome on its drum: the drum with its windows between pilasters (roles frame, glass) and its
        cornice, the dome with its ribs, and a lantern (its openings in the role 'dark') with its cap
        and finial."""
        pl, S = self.pl, self.S
        z1 = z
        if drum:
            lathe(f'{name}Drum', drum_mat, [(r * S, 0.0), (r * S, drum * S)], pl.p(x, y, z), segs=32)
            for k in range(drum_windows):
                a = 2 * math.pi * (k + 0.5) / drum_windows
                c, s_ = math.cos(a), math.sin(a)
                self.window(x + r * c, y + r * s_, z + drum * 0.22, min(2.2, r * 0.3), drum * 0.5, c, s_, shape='round', frame=frame, glass=glass,
                            bars=False, sill=False)
                ca, sa = math.cos(a + math.pi / drum_windows), math.sin(a + math.pi / drum_windows)
                self.relief(frame, x + r * ca, y + r * sa, ca, sa, -0.2, 0.35, [(-0.45, z), (0.45, z), (0.45, z + drum), (-0.45, z + drum)])
            z1 = z + drum
            lathe(f'{name}DrumCornice', cornice_mat or drum_mat, [((r + 0.6) * S, 0.0), ((r + 0.6) * S, 0.8 * S), (0.0, 0.8 * S)], pl.p(x, y, z1 - 0.6), segs=32)
        top_r = max(r * 0.16, 0.8)
        prof = [(max(r * math.cos(t * math.pi / 2) ** 0.85, top_r), rise * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
        lathe(name, mat, [(rr * S, zz * S) for rr, zz in prof], pl.p(x, y, z1), segs=48, smooth=True)
        for k in range(ribs):
            a = 2 * math.pi * k / ribs
            tube(f'{name}Rib{k}', rib_mat, [pl.p(x + (rr + 0.12) * math.cos(a), y + (rr + 0.12) * math.sin(a), z1 + zz) for rr, zz in prof[:-1]], 0.2 * S)
        if lantern_mat is None:
            return
        lz, lr = z1 + rise - 0.2, top_r * 0.95
        lathe(f'{name}Lantern', lantern_mat, [(lr * S, 0.0), (lr * S, lr * 2.0 * S), ((lr + 0.3) * S, lr * 2.0 * S), ((lr + 0.3) * S, lr * 2.3 * S), (0.0, lr * 2.3 * S)],
              pl.p(x, y, lz), segs=8)
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            self.opening('dark', x + lr * math.cos(a), y + lr * math.sin(a), lz + lr * 0.4, lr * 0.5, lr * 1.2, math.cos(a), math.sin(a), 'round', 0.2)
        lathe(f'{name}LanternCap', mat, [((lr + 0.2) * S, 0.0), (lr * 0.4 * S, lr * 1.3 * S), (0.0, lr * 1.6 * S)], pl.p(x, y, lz + lr * 2.3), segs=16, smooth=True)
        self.spire(x, y, lz + lr * 3.9, 0.05, 0.3, mat, sides=6, finial=finial, finial_mat=finial_mat, name=f'{name}Finial')

    @staticmethod
    def east_roof_point(t, edge, u, w, d, ridge, h, kick, curve=1.5, gable=None):
        """A point on an East Asian hipped roof about its middle, its eaves at height 0: t from the eave (0)
        to the ridge (1); edge 0..3 (front -y, right +x, back +y, left -x); u along that edge, -1 to 1.
        Its slopes curve hollow and its corners turn up by `kick` metres. With `gable` (a t) the ends stop
        hipping there and rise as upright gables: a hip-and-gable roof."""
        hw = w / 2 - (w / 2 - ridge / 2) * (min(t, gable) if gable else t)
        hd = max(0.3, d / 2 * (1 - t))
        z = h * t ** curve + kick * (1 - t) ** 3 * abs(u) ** 3
        return ((u * hw, -hd, z), (hw, u * hd, z), (-u * hw, hd, z), (-hw, -u * hd, z))[edge]

    def east_roof(self, name, mat, cx, cy, z0, w, d, ridge, h, kick, rolls=True, curve=1.5, ridge_h=1.4, ends=None, ends_mat=None,
                  roll_r=0.22, roll_step=1.4, hips=True, gable=None, gable_mat=None):
        """A hipped roof of China, Korea or Japan over w x d about (cx, cy), its eaves at z0: the tiled
        surface curving hollow with its corners turned up, the tile rolls down its slopes, the main ridge,
        the four hip ridges (none when hips is False: a stone pagoda's slab), and at the ridge's ends
        `ends`: 'chiwen' (a dragon's tail) or 'shibi' (a fish's tail) in ends_mat. A pyramid when ridge
        is 0 and w equals d. With `gable` (0..1, where the hips stop) a hip-and-gable roof, its gables
        faced in gable_mat."""
        pl, S = self.pl, self.S
        NU, NT = 16, 14
        pt = lambda t, e, u, w_=w, d_=d: Kit.east_roof_point(t, e, u, w_, d_, ridge, h, kick, curve, gable)
        ts = [i / NT for i in range(NT + 1)]
        if gable and gable not in ts:
            ts = sorted(ts + [gable])
        bm = bmesh.new()
        rings = []
        for t in ts:
            ring = []
            for e in range(4):
                for j in range(NU):
                    x, y, z = pt(t, e, -1 + 2 * j / NU)
                    ring.append(bm.verts.new(pl.p(cx + x, cy + y, z0 + z)))
            rings.append(ring)
        n = len(rings[0])
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
        under = [bm.verts.new(pl.p(cx + x, cy + y, z0 - 0.35)) for x, y, _ in
                 (pt(0.0, e, -1 + 2 * j / NU, w * 0.97, d * 0.97) for e in range(4) for j in range(NU))]
        for k in range(n):                                                                        # the eave's thickness, then its underside
            bm.faces.new((rings[0][(k + 1) % n], rings[0][k], under[k], under[(k + 1) % n]))
        bm.faces.new(list(reversed(under)))
        finish(name, bm, mat, smooth_all=True)
        if rolls:
            rb = bmesh.new()
            for e in range(4):
                count = int((w if e % 2 == 0 else d) / roll_step)
                for j in range(count):
                    u = -0.97 + 1.94 * (j + 0.5) / count
                    top = gable if (gable and e % 2 == 1) else 1.0
                    pts = [pt(top * i / 10, e, u) for i in range(11)]
                    for p0, p1 in zip(pts, pts[1:]):
                        if (e % 2 == 1 and abs(p0[1]) < 0.4 and ridge > 0 and not gable) or (e % 2 == 0 and p0[1] == p1[1]):
                            continue
                        a = pl.p(cx + p0[0], cy + p0[1], z0 + p0[2] + roll_r)
                        b = pl.p(cx + p1[0], cy + p1[1], z0 + p1[2] + roll_r)
                        dv = b - a
                        if dv.length < 1e-6:
                            continue
                        rot = dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                        bmesh.ops.create_cone(rb, cap_ends=True, segments=6, radius1=roll_r * S, radius2=roll_r * S, depth=dv.length,
                                              matrix=Matrix.Translation((a + b) / 2) @ rot)
            finish(name + 'Rolls', rb, mat, smooth_all=True)
        top = z0 + h
        half = (w / 2 - (w / 2 - ridge / 2) * gable) if gable else ridge / 2
        if half > 0.3:
            box_m(name + 'Ridge', mat, Matrix.Translation(pl.p(cx, cy, top + ridge_h * 0.3)), (2 * half * S, ridge_h * 0.75 * S, ridge_h * S))
        for e in (1, 3):                                                                          # the hips (and a gable's raking ridges)
            for u in ((-1, 1) if hips else ()):
                tube(f'{name}Hip{e}{u}', mat, [pl.p(cx + q[0], cy + q[1], z0 + q[2] + ridge_h * 0.2) for q in (pt(k / 16, e, u) for k in range(17))],
                     ridge_h * 0.3 * S)
            if gable and gable_mat:                                                               # the gable's face
                sx = 1 if e == 1 else -1
                prof = [(pt(t, 1, 1)[1] * 0.985, pt(t, 1, 1)[2]) for t in (gable + (1 - gable) * k / 8 for k in range(9))]
                prof = prof + [(-y, z) for y, z in reversed(prof)]
                bmg = bmesh.new()
                pl.prism_x(bmg, cx + sx * (half + 0.03), cx + sx * (half + 0.18), [(cy + y, z0 + z) for y, z in prof])
                finish(f'{name}Gable{e}', bmg, gable_mat)
        if ends and half > 0.3:
            for sx in (-1, 1):
                prof = ((0.9, 0.0), (1.0, 1.5), (0.7, 3.0), (1.1, 3.4), (0.0, 3.6)) if ends == 'chiwen' else \
                       ((1.3, 0.0), (1.5, 1.2), (1.2, 2.6), (1.5, 3.6), (1.9, 4.3), (0.0, 4.6))
                k = ridge_h / 1.6
                lathe(f'{name}End{sx}', ends_mat or mat, [(r * k * S, z * k * S) for r, z in prof], pl.p(cx + sx * (half - 0.3), cy, top + ridge_h * 0.6),
                      segs=10, smooth=True, sy=0.4)

    def polygon_roof(self, role, pts, apex, z):
        """A roof from a polygon's edge at z up to one apex (x, y, z): a cone, a pyramid, a half cone."""
        bm, pl = self.bm(role), self.pl
        base = [bm.verts.new(pl.p(x, y, z)) for x, y in pts]
        tip = bm.verts.new(pl.p(*apex))
        for k in range(len(pts)):
            bm.faces.new((base[k], base[(k + 1) % len(pts)], tip))
        bm.faces.new(list(reversed(base)))

    def arch_frieze(self, x0, y0, x1, y1, z, n, h=0.75, role='trim', recess='recess'):
        """n little arches in relief hanging under z along a wall from (x0, y0) to (x1, y1), its normal to
        the right of that line, their insides in the role recess: a Lombard band, a Byzantine eaves frieze."""
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        w = length / n
        for j in range(n):
            x, y = x0 + ux * w * (j + 0.5), y0 + uy * w * (j + 0.5)
            self.relief(role, x, y, uy, -ux, -0.1, 0.16, [(u, z - h + zz) for u, zz in self.arch_band(w, h, w - 0.3, h - 0.15, 'round')])
            self.opening(recess, x, y, z - h, w - 0.3, h - 0.15, uy, -ux, 'round', 0.1)

    def lombard(self, outline, z, size=1.15, h=0.75, skip=(), role='trim', recess='recess', course=True):
        """A Lombard band round an outline (anticlockwise): little arches under z on each edge but those
        in skip, and the corbel course over them."""
        for k in range(len(outline)):
            if k in skip:
                continue
            (x0, y0), (x1, y1) = outline[k], outline[(k + 1) % len(outline)]
            self.arch_frieze(x0, y0, x1, y1, z - 0.25, max(2, round(math.hypot(x1 - x0, y1 - y0) / size)), h, role, recess)
        if course:
            self.string_course(role, outline, z - 0.1, out=0.2, h=0.3)

    def apse(self, cx, cy, r, h, rise, facing, wall='stone', roof='roof', trim='trim', recess='recess', sides=0, bays=0, windows=(),
             frieze=0, window_w=None, window_h=None, plinth=0.8):
        """An apse against a wall at (cx, cy), facing the angle `facing` (degrees, outward): round, or
        polygonal with `sides` faces; lesenes between `bays` bays (round) or on its corners (polygonal);
        `frieze` little arches a bay or face under the eaves; windows at the angles given (degrees from
        its axis); its roof a half cone or half pyramid rising `rise` to the wall."""
        f = math.radians(facing)
        n = sides or 24
        angles = [f - math.pi / 2 + math.pi * k / n for k in range(n + 1)]
        if sides:
            rr = r / math.cos(math.pi / 2 / n)                                                    # the corners, so the faces stand at r
        else:
            rr = r
        arc = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for a in angles]
        bx, by = -0.4 * math.cos(f), -0.4 * math.sin(f)
        outline = arc + [(arc[-1][0] + bx, arc[-1][1] + by), (arc[0][0] + bx, arc[0][1] + by)]
        self.solid(wall, outline, -0.2, h)
        if plinth:
            self.band(trim, outline, -0.2, plinth, 0.22)
        self.band(trim, outline, h - 0.35, h, 0.25)
        eave = offset_outline(outline, 0.5)
        self.polygon_roof(roof, eave, (cx, cy, h - 0.05 + rise), h - 0.05)
        if sides:
            for k in range(1, n):                                                                 # colonnettes on the corners
                a = angles[k]
                self.relief(trim, cx + rr * math.cos(a), cy + rr * math.sin(a), math.cos(a), math.sin(a), -0.25, 0.12,
                            [(-0.22, plinth), (0.22, plinth), (0.22, h - 0.35), (-0.22, h - 0.35)])
            if frieze:
                for k in range(n):
                    (x0, y0), (x1, y1) = arc[k], arc[k + 1]
                    self.arch_frieze(x0, y0, x1, y1, h - 0.4, frieze, 0.6, trim, recess)
        else:
            for k in range(1, bays):
                a = f - math.pi / 2 + math.pi * k / bays
                self.relief(trim, cx + r * math.cos(a), cy + r * math.sin(a), math.cos(a), math.sin(a), -0.2, 0.22,
                            [(-0.32, plinth), (0.32, plinth), (0.32, h - 0.35), (-0.32, h - 0.35)])
            if frieze:
                m = max(1, bays) * frieze
                for k in range(m):
                    a = f - math.pi / 2 + math.pi * (k + 0.5) / m
                    c, s_ = math.cos(a), math.sin(a)
                    w = math.pi * r / m
                    self.relief(trim, cx + r * c, cy + r * s_, c, s_, -0.1, 0.16, [(u, h - 1.15 + zz) for u, zz in self.arch_band(w, 0.75, w - 0.3, 0.6, 'round')])
                    self.opening(recess, cx + r * c, cy + r * s_, h - 1.15, w - 0.3, 0.6, c, s_, 'round', 0.1)
        ww = window_w or r * 0.2
        wh = window_h or h * 0.3
        for d in windows:
            a = f + math.radians(d)
            c, s_ = math.cos(a), math.sin(a)
            self.opening(trim, cx + r * c, cy + r * s_, h * 0.38 - 0.15, ww + 0.3, wh + 0.3, c, s_, 'round', 0.3)
            self.opening('dark', cx + r * c, cy + r * s_, h * 0.38, ww, wh, c, s_, 'round', 0.4)

    def dormer(self, x, y, z, w, h, nx, ny, wall='trim', roof='roof', glass='glass', out=1.4):
        """A dormer standing out from a roof: its little front with a window, under a gabled roof."""
        self.side_prism(wall, x, y, nx, ny, w, [(-0.6, z - 0.4), (out, z - 0.4), (out, z + h), (-0.6, z + h)])
        hw = w / 2 + 0.2
        self.relief(roof, x, y, nx, ny, -0.8, out + 0.25, [(-hw, z + h - 0.05), (hw, z + h - 0.05), (0.0, z + h + w * 0.45)])
        self.window(x + nx * out, y + ny * out, z + 0.15, w * 0.55, h * 0.62, nx, ny, 'round', frame=wall, glass=glass, sill=False, bars=False, depth=0.2)

    def balcony(self, x, y, z, w, nx, ny, depth=1.0, slab='trim', rail='iron'):
        """A balcony: its slab on brackets and an iron railing."""
        self.side_prism(slab, x, y, nx, ny, w, [(-0.1, z - 0.22), (depth, z - 0.22), (depth, z), (-0.1, z)])
        for s in (-1, 1):
            u = s * (w / 2 - 0.25)
            self.side_prism(slab, x - ny * u, y + nx * u, nx, ny, 0.18, [(-0.1, z - 0.7), (0.1, z - 0.7), (depth * 0.8, z - 0.22), (-0.1, z - 0.22)])
        self.relief(rail, x + nx * depth, y + ny * depth, nx, ny, -0.04, 0.04, [(-w / 2, z + 0.9), (w / 2, z + 0.9), (w / 2, z + 1.0), (-w / 2, z + 1.0)])
        for s in (-1, 1):
            u = s * w / 2
            self.side_prism(rail, x - ny * u, y + nx * u, nx, ny, 0.06, [(-0.05, z + 0.9), (depth, z + 0.9), (depth, z + 1.0), (-0.05, z + 1.0)])
        for k in range(int(w / 0.25) + 1):
            u = -w / 2 + w * k / int(w / 0.25)
            px, py = x + nx * depth - ny * u, y + ny * depth + nx * u
            self.box(rail, px - 0.03, py - 0.03, px + 0.03, py + 0.03, z, z + 0.92)

    def chimney(self, x, y, z0, h, w=0.9, role='brick', cap='trim'):
        self.box(role, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z0, z0 + h)
        self.box(cap, x - w / 2 - 0.12, y - w / 2 - 0.12, x + w / 2 + 0.12, y + w / 2 + 0.12, z0 + h - 0.25, z0 + h)
        self.box(cap, x - w * 0.15, y - w * 0.15, x + w * 0.15, y + w * 0.15, z0 + h, z0 + h + 0.35)

    # ------------------------------------------------------------------ scenery
    def house(self, x0, y0, x1, y1, h, wall, roof='roof', trim='trim', front=(0.0, -1.0), roof_kind='gable', shutters=None, door='door',
              storey=3.3, glass='glass'):
        """A plain house of the town round a landmark: plinth, windows in frames with sills (shutters
        when given a role), its door, a cornice, and a gabled or hipped roof."""
        outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        self.box(wall, x0, y0, x1, y1, -0.2, h)
        self.band(trim, outline, -0.2, 0.7, 0.12)
        self.band(trim, outline, h - 0.45, h, 0.3)
        fx, fy = front
        if fy:
            ya = y0 if fy < 0 else y1
            wall_pts = ((x0, ya), (x1, ya))
        else:
            xa = x0 if fx < 0 else x1
            wall_pts = ((xa, y0), (xa, y1))
        (ax, ay), (bx, by) = wall_pts
        length = math.hypot(bx - ax, by - ay)
        n = max(1, int(length / 2.8))
        floors = max(1, int((h - 1.0) / storey))
        for f in range(floors):
            for k in range(n):
                t = (k + 0.5) / n
                px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                if f == 0 and k == n // 2:
                    self.opening(door, px, py, 0.0, 1.1, 2.3, fx, fy, 'rect', 0.25)
                    self.relief(trim, px, py, fx, fy, -0.1, 0.25, [(-0.8, 2.3), (0.8, 2.3), (0.8, 2.55), (-0.8, 2.55)])
                    continue
                self.window(px, py, 0.9 + f * storey, 1.0, 1.6, fx, fy, frame=trim, glass=glass, depth=0.2)
                if shutters:
                    for s in (-1, 1):
                        u = s * 0.85
                        self.opening(shutters, px - fy * u, py + fx * u, 0.85 + f * storey, 0.5, 1.7, fx, fy, 'rect', 0.22)
        if roof_kind == 'hip':
            self.hip(roof, x0, y0, x1, y1, h - 0.05, min(x1 - x0, y1 - y0) * 0.35)
        elif abs(fy) > 0:
            self.prism_x(roof, x0 - 0.4, x1 + 0.4, [(y0 - 0.4, h - 0.05), (y1 + 0.4, h - 0.05), ((y0 + y1) / 2, h + (y1 - y0) * 0.4)])
        else:
            self.prism_y(roof, y0 - 0.4, y1 + 0.4, [(x0 - 0.4, h - 0.05), (x1 + 0.4, h - 0.05), ((x0 + x1) / 2, h + (x1 - x0) * 0.4)])

    def palm(self, x, y, h, z=0.0, name='palm'):
        """A palm: its leaning trunk and a crown of drooping fronds (the role 'palm')."""
        pl, S = self.pl, self.S
        bx, by = pl.xy(x, y)
        z0 = pl.p(0, 0, z).z
        tube(name + 'Trunk', M['trunk'], [(bx, by, z0), (bx + 0.2 * S, by, z0 + h * 0.5 * S), (bx + 0.45 * S, by, z0 + h * S)], 0.3 * S)
        bm = self.bm('palm')
        top = Vector((bx + 0.45 * S, by, z0 + h * S))
        for j in range(12):
            a = 2 * math.pi * j / 12
            droop = (0.5 + 0.3 * (j % 2)) * S
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((1.4 * S * math.cos(a), 1.4 * S * math.sin(a), -droop)))
                                       @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((2.0 * S, 0.5 * S, 0.35 * S, 1)))
        self.blob('palm', x + 0.45, y, z + h, 0.85)

    def orange_tree(self, x, y, h=5.0, r=2.0, name='orange'):
        tree(name, *self.pl.xy(x, y), h=h * self.S, r=r * self.S, mat='leafDark')
        lr = random.Random(hash(name) & 0xffff)
        for k in range(9):
            a, e = lr.uniform(0, 2 * math.pi), lr.uniform(0.3, 1.0)
            self.blob('fruit', x + r * 0.95 * math.cos(a) * e, y + r * 0.95 * math.sin(a) * e, h * 0.68 + r * 0.5 * (1.0 - e), 0.28)

    def clipped(self, role, poly, z0, z1, margin=0.006):
        """A flat piece cut to the base's circle (a sleeper, a kerb, a lane mark), standing z0 to z1."""
        pts = clip_to_plinth([self.pl.xy(x, y) for x, y in poly], margin)
        if len(pts) >= 3:
            bm = self.bm(role)
            zz0, zz1 = self.pl.p(0, 0, z0).z, self.pl.p(0, 0, z1).z
            add_prism(bm, [bm.verts.new((x, y, zz0)) for x, y in pts], [bm.verts.new((x, y, zz1)) for x, y in pts])

    def railway(self, x0, y0, x1, y1, ballast, sleeper='sleeper', rail='rail', gauge=2.0):
        """A railway along the line from (x0, y0) to (x1, y1), past the base's edge: its ballast,
        sleepers and rails all cut on the base's circle, so they end there together, on the base's
        top (the rim below keeps the colour of the ground round it). `gauge` is drawn wide, to read."""
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        px, py = -uy, ux

        def strip(half, a, b):
            return [(x0 + ux * a + px * -half, y0 + uy * a + py * -half), (x0 + ux * b + px * -half, y0 + uy * b + py * -half),
                    (x0 + ux * b + px * half, y0 + uy * b + py * half), (x0 + ux * a + px * half, y0 + uy * a + py * half)]
        slab('ballast', ballast, [self.pl.xy(x, y) for x, y in strip(gauge * 1.9, 0.0, length)], G - 0.003, G + 0.15 * self.S, margin=0.006, ground=False)
        for k in range(int(length / 0.75)):
            a = k * 0.75
            self.clipped(sleeper, strip(gauge * 0.85, a, a + 0.32), 0.12, 0.3)
        for s in (-1, 1):
            off = s * gauge / 2
            self.clipped(rail, [(x + px * off, y + py * off) for x, y in strip(0.08, 0.0, length)], 0.3, 0.5)

    def road(self, x0, y0, x1, y1, width, surface, marks='white', dash=4.0, gap=4.0):
        """A road along a line past the base's edge, its centre line dashed, all cut on the base's circle,
        ending on the base's top (the rim below keeps the colour of the ground round it)."""
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        px, py = -uy * width / 2, ux * width / 2
        slab('road', surface, [self.pl.xy(x, y) for x, y in ((x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py))],
             G - 0.003, G, margin=0.006, ground=False)
        a = 0.0
        while a + dash < length:
            mx, my = -uy * 0.09, ux * 0.09
            ax, ay, bx, by = x0 + ux * a, y0 + uy * a, x0 + ux * (a + dash), y0 + uy * (a + dash)
            self.clipped(marks, [(ax - mx, ay - my), (bx - mx, by - my), (bx + mx, by + my), (ax + mx, ay + my)], 0.0, 0.03)
            a += dash + gap

    def boat(self, x, y, a, length=7.0, hull='hull', cabin='wood'):
        c, s_ = math.cos(a), math.sin(a)
        self.turned_box(hull, x, y, length, length * 0.34, -0.3, 0.9, a)
        self.turned_box(hull, x + c * length * 0.5, y + s_ * length * 0.5, length * 0.16, length * 0.2, -0.2, 0.95, a + math.pi / 4)
        self.turned_box(cabin, x - c * length * 0.12, y - s_ * length * 0.12, length * 0.36, length * 0.24, 0.9, 2.3, a)

    def lamp(self, x, y, h=4.0, role='iron'):
        self.box(role, x - 0.08, y - 0.08, x + 0.08, y + 0.08, 0.0, h)
        self.blob('lampGlass', x, y, h + 0.25, 0.3, 1.2)

    def people(self, spots, scale, seed=7):
        """Figures at (x, y) or (x, y, z) spots inside the base."""
        rng = random.Random(seed)
        for k, spot in enumerate(spots):
            x, y = spot[0], spot[1]
            z = spot[2] if len(spot) > 2 else 0.0
            if self.pl.r(x, y) < self.pl.reach - 2.0:
                person(f'person{k}', *self.pl.xy(x, y), rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')),
                       scale=scale, z=self.pl.p(0, 0, z).z)
