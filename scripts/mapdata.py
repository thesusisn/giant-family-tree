"""Simplify Natural Earth shapes: fine near family places, coarse elsewhere. Usage: mapdata.py <geojson dir> <out.json>"""
import json,sys
D,O=sys.argv[1:3]
FINE=[(-76,42,-59,51),(-6,42.5,11,56),(17.5,53,20.5,55),(33,46,37,49),(149,-35,152.5,-32)]
def tol(x,y,f,c):return f if any(a<=x<=b2 and b<=y<=d for a,b,b2,d in FINE) else c
def simp(r,f,c):
    o=[r[0]]
    for p in r[1:-1]:
        t=tol(p[0],p[1],f,c)
        if abs(p[0]-o[-1][0])+abs(p[1]-o[-1][1])>=t:o.append(p)
    o.append(r[-1]);return [round(v,3) for p in o for v in p[:2]]
def geo(f,kind,fi,c,minpts=4):
    out=[]
    for x in json.load(open(f'{D}/{f}.geojson'))['features']:
        g=x['geometry']
        if not g:continue
        q=g['coordinates'];t=g['type']
        rs=q if t in('Polygon','MultiLineString') else [q] if t=='LineString' else [r for p in q for r in p] if t=='MultiPolygon' else []
        for r in rs:
            s=simp(r,fi,c)
            if len(s)>=minpts*2 or kind=='l' and len(s)>=4:out.append(s)
    return out
def near(s):return any(tol(s[i],s[i+1],1,0) for i in range(0,len(s),2))
m=dict(land=geo('ne_10m_land','p',.012,.16),lakes=[s for s in geo('ne_10m_lakes','p',.012,.12) if near(s) or len(s)>30],rivers=[s for s in geo('ne_10m_rivers_lake_centerlines','l',.015,.4) if near(s)],
 borders=geo('ne_50m_admin_0_boundary_lines_land','l',.03,.15),states=[s for s in geo('ne_50m_admin_1_states_provinces_lines','l',.05,.2)])
open(O,'w').write('[\n'+',\n'.join(json.dumps([k,s],separators=(',',':')) for k,v in m.items() for s in v)+'\n]\n');import os;print({k:len(v) for k,v in m.items()},os.path.getsize(O)//1000,'KB')
