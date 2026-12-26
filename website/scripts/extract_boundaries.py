#!/usr/bin/env python3
"""One-off vendoring script for website/data/region_boundaries.json.

Reads the district candidate boundaries and SOATO region rows from
Sobir Shukurov's Ochiq Tuman project on this machine and the Aral
Sea outlines embedded in its language.js, aggregates districts to
the 14 territorial units, simplifies rings for web display, and
writes the self-contained geometry file the site build consumes.
The site build itself has NO dependency on Ochiq Tuman; re-run this
only to refresh the vendored geometry. Provenance/licences are
recorded in the output file and in DATA_SOURCES.md.
"""
import json, re, math
src=json.load(open('/home/hatch/workspace/ochiq-tuman/data/boundary_source.geojson'))
names=json.load(open('/home/hatch/workspace/ochiq-tuman/data/district_names.json'))
reg={r['code']:r for r in names['regions']}
print({k:v['name_en'] for k,v in reg.items()})
# Aral from ochiq-tuman language.js
s=open('/home/hatch/workspace/ochiq-tuman/language.js',encoding='utf-8').read()
m=re.search(r'window\.OT_ARAL=(\{.*?\});',s,re.S)
aral=json.loads(m.group(1))
print('aral dry rings',len(aral['dry']),'water',len(aral['water']))

def dp(pts,tol):
    if len(pts)<=2: return pts
    ax,ay=pts[0]; bx,by=pts[-1]; dx,dy=bx-ax,by-ay
    L=math.hypot(dx,dy) or 1e-12
    dmax,idx=0,0
    for i in range(1,len(pts)-1):
        d=abs(dy*pts[i][0]-dx*pts[i][1]+bx*ay-by*ax)/L
        if d>dmax: dmax,idx=d,i
    if dmax>tol:
        return dp(pts[:idx+1],tol)[:-1]+dp(pts[idx:],tol)
    return [pts[0],pts[-1]]

def ring_area(r):
    return abs(sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1)))/2

regions={}
for f in src['features']:
    code=f['properties']['map_group'][:4]
    geom=f['geometry']
    polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
    for poly in polys:
        for ring in poly:
            if ring_area(ring)<0.002: continue
            # closed ring: split at point farthest from start, simplify halves
            far=max(range(len(ring)),key=lambda i:(ring[i][0]-ring[0][0])**2+(ring[i][1]-ring[0][1])**2)
            simp=dp(ring[:far+1],0.015)[:-1]+dp(ring[far:],0.015)
            if len(simp)>=4:
                regions.setdefault(code,[]).append([[round(x,3),round(y,3)] for x,y in simp])
for code,rings in sorted(regions.items()):
    pts=sum(len(r) for r in rings)
    xs=[p[0] for r in rings for p in r]; ys=[p[1] for r in rings for p in r]
    print(code,reg[code]['name_en'],'rings',len(rings),'pts',pts,'bbox',round(min(xs),2),round(min(ys),2),round(max(xs),2),round(max(ys),2))
out={'provenance':"Region polygons aggregated from district candidate boundaries in Sobir Shukurov's Ochiq Tuman project (data/boundary_source.geojson, docs/BOUNDARIES.md): planar partition from OpenStreetMap admin_level=6 (ODbL 1.0, © OpenStreetMap contributors) with HDX COD-AB inserts (CC BY-IGO, OCHA) and pdlpad/SOATO (CC BY 4.0). Candidate research boundaries, not official administrative boundaries. Districts grouped to the 14 territorial units by the first four digits of the SOATO code (SIAT classifier region rows, via Ochiq Tuman data/district_names.json). Rings simplified (Douglas-Peucker 0.015 deg) for web display; internal district borders are not drawn. Aral Sea outlines: Natural Earth lakes/historic lakes (public domain), generalised, cross-border unclipped; basemap context only.",
 'regions':{code:{'name_en':reg[code]['name_en'],'rings':rings} for code,rings in regions.items()},
 'aral':aral}
json.dump(out,open('/home/hatch/workspace/ethnoatlas-uz/website/data/region_boundaries.json','w'),separators=(',',':'))
import os; print('bytes',os.path.getsize('/home/hatch/workspace/ethnoatlas-uz/website/data/region_boundaries.json'))
