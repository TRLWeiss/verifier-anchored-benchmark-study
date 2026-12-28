"""Automatic layout by grouped rectangles, perimeter sampling and explicit access lanes.
Uses public requirements only. No layout IDs, labels, prior predictions or remote models."""

import math, collections
import numpy as np
from shapely import Polygon, Point, LineString
import shapely as sh
from shapely.geometry.polygon import orient

CSA = "Car Service Area"
HGV = "HGV Service Area"
BIKE = "Bike Service Area"
SHOP = "Shop"
UAP = "Underground Access Point"
USF = "Underground Service Facility"
PP = "Priority Parking"
CP = "Car Parking"
BP = "Bike Parking"
HP = "HGV Parking"
EV = "EV Service Area"
services = {CSA, HGV, BIKE}
parking = {PP, CP, BP, HP, EV}


def norm(x):
    return np.hypot(x[..., 0], x[..., 1])


def left(t):
    return np.stack([-t[..., 1], t[..., 0]], axis=-1)


def mid(poly):
    return np.asarray(poly.centroid.coords[0])


def long_vector(poly):
    p = np.asarray(poly.minimum_rotated_rectangle.exterior.coords)
    d = np.diff(p, axis=0)
    u = d[np.argmax(norm(d))]
    return u / norm(u)


def quad(c, t, w, d):
    a = t * (w * 0.5)
    b = left(t) * (d * 0.5)
    return np.stack([c - a - b, c + a - b, c + a + b, c - a + b], axis=-2)


def reduced(q):
    # Preserve the organizer's fixed site and access points, assigning consecutive integer indices.
    return [dict(el, id=i) for i, el in enumerate(q["elements"]) if "polygon" in el]


def formatted(q, pred):
    fixed = reduced(q)
    return dict(
        id=q["id"], elements=fixed + [dict(x, id=j) for j, x in enumerate(pred, start=len(fixed))]
    )


def dist_to(z, centers):
    return np.min(norm(z[:, None, :] - np.asarray(centers)[None, :, :]), axis=1)


class Site:
    def __init__(self, q):
        self.q = q
        self.classes = collections.defaultdict(list)
        for i, e in enumerate(q["elements"]):
            if "width" in e:
                self.classes[e["class"]].append((i, *sorted([e["width"], e["height"]])))
        fixed = reduced(q)
        self.poly = orient(
            Polygon(next(e["polygon"] for e in fixed if e["class"] == "Layout Polygon")), 1
        )
        assert self.poly.is_valid
        self.gates = [Polygon(e["polygon"]) for e in fixed if e["class"] in ("Entrance", "Exit")]
        en = [mid(Polygon(e["polygon"])) for e in fixed if e["class"] == "Entrance"]
        ex = [mid(Polygon(e["polygon"])) for e in fixed if e["class"] == "Exit"]
        self.entry = np.array(en)
        self.exits = np.array(ex)
        self.gatexy = np.vstack([en, ex])
        self.center = mid(self.poly)
        if not self.poly.contains(Point(self.center)):
            self.center = np.asarray(self.poly.representative_point().coords[0])
        self.axis = long_vector(self.poly)
        self.way = max((b - a for a in en for b in ex), key=norm)
        self.way = self.way / norm(self.way) if norm(self.way) > 0.1 else self.axis
        self.outer = self.poly.boundary
        self.door = sh.union_all(self.gates)
        self.safe = self.door.buffer(3.5)
        self.big = max(30, math.sqrt(self.poly.area))
        self.foot = (
            sum(w * d for k, arr in self.classes.items() if k != USF for i, w, d in arr)
            / self.poly.area
        )
        p = np.asarray(self.poly.exterior.coords)
        delta = np.diff(p, axis=0)
        lens = norm(delta)
        center = []
        tangent = []
        span = []
        for a, l, u in zip(p, lens, delta):
            if l < 0.55:
                continue
            t = u / l
            for r in np.linspace(0.05, 0.95, max(3, math.ceil(l / 1.75))):
                center.append(a + u * r)
                tangent.append(t)
                span.append(2 * min(r, 1 - r) * l)
        n = max(30, round(self.outer.length / 2.1))
        points = sh.get_coordinates(
            sh.line_interpolate_point(self.outer, np.arange(n) / n, normalized=True)
        )
        for step in [1, 3]:
            u = np.roll(points, -step, axis=0) - np.roll(points, step, axis=0)
            for p0, t in zip(points, u):
                if norm(t) > 0.1:
                    center.append(p0)
                    tangent.append(t / norm(t))
                    span.append(0.3)
        self.edge = np.array(center)
        self.vector = np.array(tangent)
        self.span = np.array(span)
        sh.prepare(self.poly)
        sh.prepare(self.door)
        sh.prepare(self.safe)

    def arrange(self, seed):
        return Plan(self, seed).build()


class Plan:
    def __init__(self, s, seed):
        self.s = s
        self.rng = rng = np.random.default_rng(seed)
        self.seed = seed
        self.centers = collections.defaultdict(list)
        self.taken = []
        self.reserves = []
        self.done = {}
        self.penalty = 0.0
        self.shops = []
        self.paths = []
        self.underground = []
        # Sample from the site rather than the possibly much larger bounding box of obstacles.
        a, b, c, d = s.poly.bounds
        pts = rng.uniform((a, b), (c, d), size=(1850, 2))
        pts = pts[sh.contains_xy(s.poly, pts[:, 0], pts[:, 1])]
        self.points = pts
        self.noise = rng.uniform(0.6, 1.6)
        self.front = rng.uniform(4.6, 7.7)
        self.side = rng.uniform(1.8, 3.6)

    def build(self):
        s = self.s
        by = s.classes
        rg = self.rng
        order = [SHOP, PP, HGV, HP, CSA, CP, EV, BP, BIKE, UAP, USF]
        if self.seed % 3 == 1:
            order = [CSA, SHOP, PP, CP, HGV, BIKE, HP, BP, EV, UAP, USF]
        if self.seed % 3 == 2:
            order = [SHOP, PP, CP, EV, HGV, CSA, HP, BP, BIKE, UAP, USF]
        for k in order:
            if k not in by:
                continue
            arr = sorted(by[k], key=lambda x: -x[1] * x[2])
            maxgroup = {
                SHOP: 1,
                UAP: 1,
                CSA: 3 if self.seed % 2 == 0 else 5,
                HGV: 4,
                HP: 3,
                BIKE: 5,
                USF: 6,
                PP: 3,
                BP: 9,
                CP: 8 if s.foot < 0.22 else 5,
                EV: 7,
            }[k]
            # Neighbouring service cells share a travel direction. Select similar-sized rows.
            while arr:
                n = min(maxgroup, len(arr))
                if k in (CSA, BIKE) and n == 4 and self.seed % 3:
                    n = 2
                if k == USF and len(arr) > 3 and len(self.paths) > 1 and not self.underground:
                    n = max(2, len(arr) // 2)
                if len(arr) > n and len(arr) - n == 1 and n > 3:
                    n -= 1
                if not self.put(k, arr[:n]):
                    return None
                arr = arr[n:]
        if len(self.done) != sum(map(len, by.values())):
            raise ValueError("missing element")
        return [self.done[i] for i in sorted(self.done)], self.penalty

    def put(self, k, items):
        # The tangent is the direction in which a row grows. Vehicles enter along its normal.
        s = self.s
        rng = self.rng
        n = len(items)
        dims = [(b, a) if k in (CSA, SHOP, UAP) else (a, b) for _, a, b in items]
        gap = 0.15 if k in parking else 0.42 if k in services else 0.20
        width = sum(a for a, b in dims) + (n - 1) * gap
        depth = max(b for a, b in dims)

        def split():
            m = (n + 1) // 2
            return n > 1 and self.put(k, items[:m]) and self.put(k, items[m:])

        if n > 1 and width > min(s.big * 0.64, 33):
            return split()
        # Prefer the perimeter for retail and parking. Keep traffic islands accessible on both sides.
        wall = k in parking or k in (UAP, SHOP)
        points = []
        dirs = []
        costs = []

        def add(p, t, c):
            points.append(p)
            dirs.append(t)
            costs.append(c if isinstance(c, np.ndarray) else np.full(len(p), c))

        if wall:
            for offset in [0.12, 0.43, 1.35, 3.7] if k == SHOP else [0.11, 0.4, 1.25]:
                c = s.edge + left(s.vector) * (offset + depth / 2)
                cost = np.maximum(0, 1 - s.span / width) * 1.4
                cost += offset * (0.7 if k in (SHOP, CP) else 3.2)
                add(c, s.vector, cost)
        if k in (PP, CP, EV) and self.shops:
            for cc, t, ww, dd in self.shops:
                for v, wide, deep in [
                    (t, ww, dd),
                    (-t, ww, dd),
                    (left(t), dd, ww),
                    (-left(t), dd, ww),
                ]:
                    if wide + 0.6 < width and k != PP:
                        continue
                    for z in [-0.47, -0.25, 0, 0.25, 0.47]:
                        a = cc + left(v) * ((deep + depth) / 2 + 0.12) + v * ((wide - width) * z)
                        add(
                            a[None, :],
                            v[None, :],
                            -15.0 if k == PP else -0.6 if wide > deep else 3.0,
                        )
        pts = self.points
        angle = rng.uniform(0, 2 * np.pi, len(pts))
        t = np.c_[np.cos(angle), np.sin(angle)]
        for i, z in enumerate([s.axis, left(s.axis), left(s.way), s.way]):
            t[5 * i :: 20] = z
            t[5 * i + 1 :: 20] = -z
            t[5 * i + 2 :: 20] = z
            t[5 * i + 3 :: 20] = -z
        add(pts, t, 10.0 if wall else 0.0)
        if not wall:
            ref = left(s.way)
            add(pts, np.tile(ref, (len(pts), 1)), 0.1)
        z = np.vstack(points)
        t = np.vstack(dirs)
        cost = np.hstack(costs).astype(float)
        Q = quad(z, t, width, depth)
        polys = sh.polygons(Q)
        ok = sh.contains(s.poly, polys)
        if k != USF:
            ok &= ~sh.intersects(s.door, polys)
        chosen = np.where(ok)[0]
        if not len(chosen):
            return split()
        z = z[chosen]
        t = t[chosen]
        polys = polys[chosen]
        cost = cost[chosen]
        occupied = self.underground if k == USF else self.taken
        for p in occupied:
            keep = ~sh.intersects(p, polys)
            if not keep.any():
                return split()
            polys = polys[keep]
            z = z[keep]
            t = t[keep]
            cost = cost[keep]
        if k != USF:
            cost += 16 * sh.intersects(s.safe, polys)
            for p in self.reserves:
                cost += 19 * sh.intersects(p, polys)
        cost += rng.normal(0, self.noise, len(cost))
        if k in services:
            # Prefer straight accessible approaches along the gate-to-gate chord.
            cost += 0.18 * norm(z - s.center) + 3.0 * np.abs(t @ s.way)
            cost += 0.095 * (dist_to(z, s.entry) + dist_to(z, s.exits))
            if (k in (CSA, BIKE) and self.centers[HGV]) or (k == HGV and self.centers[CSA]):
                targets = self.centers[HGV] if k != HGV else self.centers[CSA]
                cost += np.maximum(0, 17 - dist_to(z, targets)) * 0.95
        elif k == USF:
            targets = self.paths or [s.center]
            if self.underground:
                targets = sorted(
                    targets,
                    key=lambda pt: min(norm(pt - mid(p)) for p in self.underground),
                    reverse=True,
                )[:1]
            cost += 0.53 * dist_to(z, targets)
        elif k == UAP:
            cost += 0.4 * dist_to(z, self.paths or [s.center])
        elif k in (CP, BP, HP, EV, PP):
            cost += 0.137 * dist_to(z, s.exits) + 0.07 * dist_to(z, s.entry)
            if k == PP:
                cost += 0.2 * dist_to(z, s.entry)
            if k == EV and self.centers[SHOP]:
                cost += 0.16 * dist_to(z, self.centers[SHOP])
        elif k == SHOP:
            cost += 0.1 * dist_to(z, s.entry)
            cost -= 0.16 * dist_to(z, s.gatexy)
        opt = np.argsort(cost)[:160]
        z = z[opt]
        t = t[opt]
        polys = polys[opt]
        cost = cost[opt]
        if k in services or k in parking:
            # Keep parking fronts and both ends of service lanes clear of later placements.
            front = (
                self.front + 2
                if k in (HGV, HP)
                else self.front
                if k != BIKE
                else self.front * 0.62
            )
            extra = front if k in services else front / 2
            move = 0 if k in services else front / 2
            reserve = sh.polygons(quad(z + move * left(t), t, width + 0.4, depth + 2 * extra))
            cost += 18 * (~sh.contains(s.poly, reserve))
            for p in self.taken:
                cost += 18 * sh.intersects(p, reserve)
            if k in services:
                cost += 5 * sh.dwithin(s.outer, polys, self.side)
                for p in self.taken:
                    cost += 6 * sh.dwithin(p, polys, self.side)
                if k == HGV:
                    for p in self.taken:
                        cost += 3 * sh.dwithin(p, polys, 4.7)
        ix = int(np.argmin(cost))
        c = z[ix]
        axis = t[ix]
        normal = left(axis)
        blk = polys[ix]
        self.penalty += float(max(0, cost[ix]))
        if k == USF:
            self.underground.append(blk)
        else:
            self.taken.append(blk)
        sh.prepare(blk)
        if k in parking or k in services:
            res = reserve[ix]
            sh.prepare(res)
            self.reserves.append(res)
        if k == SHOP:
            self.shops.append((c, axis, width, depth))
        if k in services:
            self.paths.append(c)
        self.centers[k].append(c)
        cursor = -width * 0.5
        for (i, _, _), (w, h) in zip(items, dims):
            center = c + axis * (cursor + w * 0.5)
            if k in parking:
                center = center + normal * ((h - depth) / 2)
            corners = quad(center, axis, w, h)
            self.done[i] = {"class": k, "polygon": np.round(corners, 7).tolist()}
            cursor += w + gap
        return True
