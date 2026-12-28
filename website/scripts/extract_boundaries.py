#!/usr/bin/env python3
"""One-off vendoring script for website/data/region_boundaries.json.

Reads the district candidate boundaries and SOATO region rows from
Sobir Shukurov's Ochiq Tuman project on this machine and the Aral
Sea outlines embedded in its language.js, dissolves districts to
the 14 territorial units, simplifies the dissolved geometry for
web display, and writes the self-contained geometry file the site
build consumes. The site build itself has NO dependency on Ochiq
Tuman; re-run this only to refresh the vendored geometry.
Provenance/licences are recorded in the output file and in
DATA_SOURCES.md.

Topology (external review 2026-12-28: stray line fragments inside
regions). The previous version simplified every district ring
separately, so the two copies of a shared district edge diverged
and the build's outline pass drew both mismatched copies as stray
interior fragments. This version is topology-preserving:

1. Dissolve first. District polygons form a planar partition, so
   an edge shared by two districts of the same region appears in
   both directions and cancels; only region-boundary edges (outer
   border, borders with other regions, enclave holes) survive.
   No internal district edge is ever written out.
2. Split the surviving boundary graph into arcs at junction
   vertices (degree != 2, or where the pair of neighbouring
   regions changes) and Douglas-Peucker-simplify each arc ONCE.
   A border shared by two regions is therefore byte-identical in
   both regions: no gaps, slivers or double outlines.
3. Reassemble each region's rings from its simplified arcs,
   chaining directed segments (interior on the right, as in the
   source: outer rings clockwise in lon/lat, holes counter-
   clockwise, so SVG nonzero fill cuts holes correctly).

Closed-loop arcs with |area| < 0.002 deg^2 (river-island specks,
the same display threshold the previous version applied to
district rings; the largest dropped loop is ~0.00008 deg^2) are
dropped from every region that owns them, consistently.

Stdlib only. Env vars: BOUNDARY_SRC, DISTRICT_NAMES,
OCHIQ_LANGUAGE_JS, BOUNDARIES_OUT.
"""
import collections
import json
import math
import os
import re
import sys

TOL = 0.015          # Douglas-Peucker tolerance, degrees
MIN_LOOP_AREA = 0.002  # deg^2; display threshold for island loops


def ring_area(ring):
    return sum(ring[i][0] * ring[i + 1][1]
               - ring[i + 1][0] * ring[i][1]
               for i in range(len(ring) - 1)) / 2


def dp(pts, tol):
    """Douglas-Peucker; endpoints always kept."""
    if len(pts) <= 2:
        return list(pts)
    ax, ay = pts[0]
    bx, by = pts[-1]
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy) or 1e-12
    dmax, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / length
        if d > dmax:
            dmax, idx = d, i
    if dmax > tol:
        return dp(pts[:idx + 1], tol)[:-1] + dp(pts[idx:], tol)
    return [pts[0], pts[-1]]


def _self_crosses(pts):
    """True if non-adjacent segments of the simplified arc cross
    or touch (within 0.002 deg, sub-pixel at display scale).
    Source spikes can return along their own outgoing side, which
    a proper-crossing test alone misses because the touching
    point is near-collinear."""
    def orient(p, q, r):
        return ((q[0] - p[0]) * (r[1] - p[1])
                - (q[1] - p[1]) * (r[0] - p[0]))

    def pt_seg(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length2 = dx * dx + dy * dy
        t = (0.0 if not length2 else
             max(0.0, min(1.0, ((p[0] - a[0]) * dx
                                + (p[1] - a[1]) * dy) / length2)))
        return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))

    segs = list(zip(pts, pts[1:]))
    closed = pts[0] == pts[-1]
    for i, (a, b) in enumerate(segs):
        for j in range(i + 2, len(segs)):
            if closed and i == 0 and j == len(segs) - 1:
                continue  # adjacent through the closure point
            c, d = segs[j]
            if len({a, b, c, d}) < 4:
                continue
            d1, d2 = orient(c, d, a), orient(c, d, b)
            d3, d4 = orient(a, b, c), orient(a, b, d)
            if (d1 and d2 and d3 and d4 and (d1 > 0) != (d2 > 0)
                    and (d3 > 0) != (d4 > 0)):
                return True
            if min(pt_seg(a, c, d), pt_seg(b, c, d),
                   pt_seg(c, a, b), pt_seg(d, a, b)) < 0.002:
                return True
    return False


def simplify_arc(path, tol=TOL):
    # A few source arcs are narrow spikes whose sides cross at
    # display scale (partition slivers). Simplify those harder
    # until the arc no longer crosses itself, rather than drawing
    # a self-crossing loop; endpoints (junctions) never move.
    while True:
        if path[0] == path[-1] and len(path) > 3:
            ring = path[:-1]
            far = max(range(len(ring)),
                      key=lambda i: (ring[i][0] - ring[0][0]) ** 2
                      + (ring[i][1] - ring[0][1]) ** 2)
            pts = dp(ring[:far + 1], tol)[:-1] + dp(ring[far:] + [ring[0]], tol)
        else:
            pts = dp(path, tol)
        # Drop interior points that would round to a sub-pixel
        # segment (<0.0025 deg); shared arcs stay identical for
        # both owners because this happens before reassembly.
        kept = [pts[0]]
        for pt in pts[1:-1]:
            if (math.hypot(pt[0] - kept[-1][0], pt[1] - kept[-1][1]) >= 0.0025
                    and math.hypot(pt[0] - pts[-1][0],
                                   pt[1] - pts[-1][1]) >= 0.0025):
                kept.append(pt)
        kept.append(pts[-1])
        if not _self_crosses(kept) or tol > 0.12:
            return kept
        tol *= 1.6


def dissolve(features):
    """Region code -> boundary edges.

    Returns {undirected edge: [(code, a, b), ...]} where (a, b) is
    the edge direction as traversed by that region's districts.
    Internal district edges cancel in directed pairs.
    """
    directed = collections.defaultdict(collections.Counter)
    for f in features:
        code = f["properties"]["map_group"][:4]
        geom = f["geometry"]
        polys = (geom["coordinates"] if geom["type"] == "MultiPolygon"
                 else [geom["coordinates"]])
        for poly in polys:
            for ring in poly:
                pts = [tuple(pt) for pt in ring]
                if pts[0] == pts[-1]:
                    pts = pts[:-1]
                for a, b in zip(pts, pts[1:] + pts[:1]):
                    if a != b:
                        directed[code][(a, b)] += 1
    boundary = {}
    for code, counts in directed.items():
        for (a, b), n in counts.items():
            net = n - counts.get((b, a), 0)
            for _ in range(max(net, 0)):
                boundary.setdefault(tuple(sorted((a, b))), []).append((code, a, b))
    return boundary


def boundary_arcs(boundary):
    """Split the boundary graph into arcs between junction vertices.

    A junction is a vertex of degree != 2 or where the set of
    owning regions changes, so every arc has a constant owner set
    and is simplified exactly once for all its owners.
    """
    adj = collections.defaultdict(list)
    owners = {}
    for (a, b), own in boundary.items():
        owners[(a, b)] = tuple(sorted(c for c, _, _ in own))
        adj[a].append(b)
        adj[b].append(a)

    def is_junction(v):
        if len(adj[v]) != 2:
            return True
        return (owners[tuple(sorted((v, adj[v][0])))]
                != owners[tuple(sorted((v, adj[v][1])))])

    junctions = {v for v in adj if is_junction(v)}
    visited, arcs = set(), []
    for a, b in boundary:
        if (a, b) in visited:
            continue
        path = [a, b]
        visited.add((a, b))
        prev, cur = a, b
        while cur not in junctions and cur != path[0]:
            nxt = adj[cur][0] if adj[cur][1] == prev else adj[cur][1]
            visited.add(tuple(sorted((cur, nxt))))
            path.append(nxt)
            prev, cur = cur, nxt
        if path[-1] != path[0]:
            prev, cur = b, a
            while cur not in junctions:
                nxt = adj[cur][0] if adj[cur][1] == prev else adj[cur][1]
                if tuple(sorted((cur, nxt))) in visited:
                    break
                visited.add(tuple(sorted((cur, nxt))))
                path.insert(0, nxt)
                prev, cur = cur, nxt
        arcs.append(path)
    assert len(visited) == len(boundary), "arc walk missed boundary edges"
    return arcs


def region_rings(boundary, arcs):
    """Reassemble dissolved, simplified rings per region code."""
    simplified, dropped = [], 0
    for path in arcs:
        if path[0] == path[-1] and abs(ring_area(path)) < MIN_LOOP_AREA:
            simplified.append(None)  # island speck; dropped for all owners
            dropped += 1
        else:
            simplified.append(simplify_arc(path))
    edge_arc = {}
    for i, path in enumerate(arcs):
        for a, b in zip(path, path[1:]):
            edge_arc[tuple(sorted((a, b)))] = i
    # Directed simplified arc polylines per region, each arc once.
    per_region = collections.defaultdict(list)
    seen = set()
    for (a, b), own in boundary.items():
        i = edge_arc[(a, b)]
        if simplified[i] is None:
            continue
        for code, x, y in own:
            if (i, code) in seen:
                continue
            seen.add((i, code))
            path = arcs[i]
            forward = any(path[j] == x and path[j + 1] == y
                          for j in range(len(path) - 1))
            poly = simplified[i] if forward else list(reversed(simplified[i]))
            per_region[code].append(poly)
    rings_by_code = {}
    for code, polys in per_region.items():
        segments = []
        for poly in polys:
            pts = [(round(x, 3), round(y, 3)) for x, y in poly]
            pts = [p for j, p in enumerate(pts)
                   if j == 0 or p != pts[j - 1]]
            segments += [(a, b) for a, b in zip(pts, pts[1:]) if a != b]
        outgoing = collections.defaultdict(list)
        for idx, (a, _b) in enumerate(segments):
            outgoing[a].append(idx)
        used = [False] * len(segments)
        rings = []
        for idx, (a, b) in enumerate(segments):
            if used[idx]:
                continue
            used[idx] = True
            ring, prev, cur = [a, b], a, b
            while cur != ring[0]:
                cand = [j for j in outgoing[cur] if not used[j]]
                if not cand:
                    raise ValueError(f"{code}: boundary chain dead-ends "
                                     f"at {cur}")
                if len(cand) > 1:
                    # Pinch vertex (region touches itself at a point):
                    # keep the interior on the right by taking the
                    # first outgoing edge clockwise from the reverse
                    # of the incoming direction.
                    rev = math.atan2(prev[1] - cur[1], prev[0] - cur[0])

                    def sweep(j, rev=rev, cur=cur):
                        e = segments[j][1]
                        ang = math.atan2(e[1] - cur[1], e[0] - cur[0])
                        return (rev - ang) % (2 * math.pi)

                    cand = sorted((j for j in cand if sweep(j) > 1e-9),
                                  key=sweep) or cand
                j = cand[0]
                used[j] = True
                prev, cur = cur, segments[j][1]
                ring.append(cur)
            if len(ring) >= 4:
                rings.append([[x, y] for x, y in ring])
        assert all(used), f"{code}: unchained boundary segments remain"
        # Island specks that reached reassembly as multi-arc rings
        # (pinch-point loops) get the same display threshold; the
        # matching hole in the neighbouring region has the same
        # |area| and is dropped with it.
        rings = [r for r in rings if abs(ring_area(r)) >= MIN_LOOP_AREA]
        # Largest ring first, then exclaves/holes by size.
        rings.sort(key=lambda r: -abs(ring_area(r)))
        rings_by_code[code] = rings
    return rings_by_code, dropped


def proper_crossings(rings_by_code):
    """Count proper segment crossings (shared endpoints excluded).

    Grid-indexed so the unsimplified geometry can be checked too.
    """
    segments = []
    for code, rings in rings_by_code.items():
        for ring in rings:
            pts = [tuple(p) for p in ring]
            segments += [(code, a, b) for a, b in zip(pts, pts[1:])]
    cell = 0.05
    grid = collections.defaultdict(list)
    for idx, (_c, a, b) in enumerate(segments):
        for gx in range(int(min(a[0], b[0]) / cell),
                        int(max(a[0], b[0]) / cell) + 1):
            for gy in range(int(min(a[1], b[1]) / cell),
                            int(max(a[1], b[1]) / cell) + 1):
                grid[(gx, gy)].append(idx)

    def orient(p, q, r):
        return ((q[0] - p[0]) * (r[1] - p[1])
                - (q[1] - p[1]) * (r[0] - p[0]))

    crossings, seen_pairs = [], set()
    for idxs in grid.values():
        for i in idxs:
            for j in idxs:
                if j <= i or (i, j) in seen_pairs:
                    continue
                seen_pairs.add((i, j))
                c1, a, b = segments[i]
                c2, c, d = segments[j]
                if len({a, b, c, d}) < 4:
                    continue
                d1, d2 = orient(c, d, a), orient(c, d, b)
                d3, d4 = orient(a, b, c), orient(a, b, d)
                if (d1 and d2 and d3 and d4
                        and (d1 > 0) != (d2 > 0)
                        and (d3 > 0) != (d4 > 0)):
                    crossings.append((c1, a, b, c2, c, d))
    return crossings


def main():
    src = json.load(open(os.environ.get("BOUNDARY_SRC",
                                        "boundary_source.geojson")))
    names = json.load(open(os.environ.get("DISTRICT_NAMES",
                                          "district_names.json")))
    reg = {r["code"]: r for r in names["regions"]}
    s = open(os.environ.get("OCHIQ_LANGUAGE_JS", "language.js"),
             encoding="utf-8").read()
    aral = json.loads(re.search(r"window\.OT_ARAL=(\{.*?\});", s, re.S).group(1))
    print("aral dry rings", len(aral["dry"]), "water", len(aral["water"]))

    boundary = dissolve(src["features"])
    arcs = boundary_arcs(boundary)
    rings_by_code, dropped = region_rings(boundary, arcs)
    print(f"boundary edges {len(boundary)}, arcs {len(arcs)}, "
          f"tiny island loops dropped {dropped}")
    crossings = proper_crossings(rings_by_code)
    print("proper segment crossings in output:", len(crossings))
    for crossing in crossings[:10]:
        print("  crossing:", crossing)
    for code, rings in sorted(rings_by_code.items()):
        pts = sum(len(r) for r in rings)
        xs = [p[0] for r in rings for p in r]
        ys = [p[1] for r in rings for p in r]
        print(code, reg[code]["name_en"], "rings", len(rings),
              "pts", pts, "net area",
              round(sum(ring_area(r) for r in rings), 3),
              "bbox", round(min(xs), 2), round(min(ys), 2),
              round(max(xs), 2), round(max(ys), 2))
    assert set(rings_by_code) == set(reg), (
        f"region codes {sorted(rings_by_code)} != registry {sorted(reg)}")
    out = {
        "provenance": (
            "Region polygons dissolved from district candidate boundaries "
            "in Sobir Shukurov's Ochiq Tuman project "
            "(data/boundary_source.geojson, docs/BOUNDARIES.md): planar "
            "partition from OpenStreetMap admin_level=6 (ODbL 1.0, "
            "© OpenStreetMap contributors) with HDX COD-AB inserts "
            "(CC BY-IGO, OCHA) and pdlpad/SOATO (CC BY 4.0). Candidate "
            "research boundaries, not official administrative boundaries. "
            "Districts grouped to the 14 territorial units by the first "
            "four digits of the SOATO code (SIAT classifier region rows, "
            "via Ochiq Tuman data/district_names.json) and dissolved "
            "before simplification: internal district edges cancel and "
            "are not stored or drawn. The dissolved boundary graph was "
            "split into shared arcs at junction vertices and each arc "
            "simplified once (Douglas-Peucker 0.015 deg) for web "
            "display, so a border shared by two regions is identical "
            "in both; closed island loops under 0.002 deg^2 are "
            "dropped. Outer rings clockwise, holes counter-clockwise "
            "in lon/lat. Aral Sea outlines: Natural Earth lakes/historic "
            "lakes (public domain), generalised, cross-border "
            "unclipped; basemap context only."),
        "regions": {code: {"name_en": reg[code]["name_en"], "rings": rings}
                    for code, rings in sorted(rings_by_code.items())},
        "aral": aral,
        "licence": (
            "Derivative database offered under ODbL 1.0 "
            "(https://opendatacommons.org/licenses/odbl/). Contains "
            "information from OpenStreetMap (© OpenStreetMap "
            "contributors, https://www.openstreetmap.org/copyright), "
            "HDX COD-AB (OCHA, CC BY-IGO), pdlpad/SOATO (CC BY 4.0); "
            "Aral outlines Natural Earth (public domain). Candidate "
            "research boundaries, not official; districts dissolved to "
            "regions, then shared boundary arcs simplified about "
            "0.015 degrees (~1.7 km)."),
    }
    out_path = os.environ.get("BOUNDARIES_OUT",
                              "website/data/region_boundaries.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, separators=(",", ":"), ensure_ascii=False)
        fh.write("\n")
    print("bytes", os.path.getsize(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
