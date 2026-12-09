"""Pure-python port of the GEOS snapper used by PostGIS ST_Snap(geom, ref, tol).

 1. every vertex of the input within `tol` of a reference vertex moves to the
    closest reference vertex;
 2. every reference vertex within `tol` of a segment of the input (and not yet a
    vertex) is inserted into the closest segment.
No qgis imports here so it can be tested stand-alone.
"""


def seg_dist2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = ((px - ax) * dx + (py - ay) * dy) / l2
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    cx, cy = ax + t * dx, ay + t * dy
    return (px - cx) ** 2 + (py - cy) ** 2


def snap_ring(coords, ref, tol):
    """coords: list of (x, y) (closed ring or open line). ref: list of (x, y)."""
    if len(coords) < 2 or not ref:
        return list(coords)
    closed = coords[0] == coords[-1]
    pts = list(coords[:-1]) if closed else list(coords)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx, miny, maxy = min(xs) - tol, max(xs) + tol, min(ys) - tol, max(ys) + tol
    local = [r for r in ref if minx <= r[0] <= maxx and miny <= r[1] <= maxy]
    if not local:
        return list(coords)
    tol2 = tol * tol

    # 1) snap vertices to reference vertices
    out = []
    for (x, y) in pts:
        best, bd, exact = None, tol2, False
        for (rx, ry) in local:
            d = (rx - x) ** 2 + (ry - y) ** 2
            if d == 0:
                exact = True
                break
            if d < bd:
                bd, best = d, (rx, ry)
        out.append((x, y) if exact or best is None else best)

    # drop consecutive duplicates created by snapping
    ded = [out[0]]
    for p in out[1:]:
        if p != ded[-1]:
            ded.append(p)
    if closed and len(ded) > 1 and ded[0] == ded[-1]:
        ded.pop()
    out = ded
    if closed and len(out) < 3:
        return list(coords)  # degenerate: leave untouched

    # 2) insert reference vertices into the closest segment
    existing = set(out)
    for (rx, ry) in local:
        if (rx, ry) in existing:
            continue
        n = len(out)
        segs = n if closed else n - 1
        best_i, bd = None, tol2
        for i in range(segs):
            ax, ay = out[i]
            bx, by = out[(i + 1) % n]
            d = seg_dist2(rx, ry, ax, ay, bx, by)
            if d < bd:
                bd, best_i = d, i
        if best_i is not None:
            out.insert(best_i + 1, (rx, ry))
            existing.add((rx, ry))

    return out + [out[0]] if closed else out
