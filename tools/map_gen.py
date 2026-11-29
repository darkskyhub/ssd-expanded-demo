# Builds the SVG map of all seven legs (existing and proposed boards) from the pitch geometry.
import sys,os,json,math
sys.path.insert(0,'/workspace/eclipse'); cwd=os.getcwd(); os.chdir('/workspace/eclipse'); import lim; os.chdir('/workspace/ssd-expansion')
src=open('master.py').read().split('# eclipse')[0].replace("print(","(lambda *a,**k:None)(")
G={}; exec(src,G)
EAST,NOR,SOU,WEST,LR,N5=G['EAST'],G['NOR'],G['SOU'],G['WEST'],G['LR'],G['N5']
LL=G['LL']; KM=G['KM']
gj=json.load(open('/workspace/eclipse/page/ne/australia_admin1_10m.geojson'))
Nlim=sorted(lim.sel('Northern Limit',142,154),key=lambda p:p[1]); Slim=sorted(lim.sel('Southern Limit',142,154),key=lambda p:p[1])
os.chdir(cwd)
R=6371.0; LAT0=-31.5; SSO=(-31.2733,149.0617)
def P(lat,lon): return ((lon-SSO[1])*math.pi/180*R*math.cos(math.radians(LAT0)), -(lat-SSO[0])*math.pi/180*R)
def dp(pts,eps):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1e-9
    d=[abs(dy*(p[0]-a[0])-dx*(p[1]-a[1]))/L for p in pts[1:-1]]; i=max(range(len(d)),key=lambda i:d[i]) if d else 0
    if d and d[i]>eps: return dp(pts[:i+2],eps)[:-1]+dp(pts[i+1:],eps)
    return [a,b]
ZONE=[(120,'z0'),(330,'z1'),(370,'z2'),(468,'z3'),(1e9,'z4')]
def zone(k):
    for lim_,z in ZONE:
        if k<lim_: return z
LEGOF=[('east',EAST,0,1e9),('north',NOR,0,1e9),('south',SOU,0,1e9),('west',WEST,0,1e9),('west',LR,259,1e9),('farwest',N5['Far West leg'],96,1e9),('newengland',N5['Tamworth leg'],0,1e9),('newengland',N5['Oxley spur'],250,1e9),('hunter',N5['Merriwa leg'],149,1e9)]
def legs_svg():
    out=[]
    for leg,L,kmin,kmax in LEGOF:
        g=L['geom'];c=L['gcum']
        runs=[];cur=None
        for i,(a,b,ka,kb) in enumerate(zip(g,g[1:],c,c[1:])):
            k=(ka+kb)/2
            if k<kmin or k>kmax: cur=None; continue
            z=zone(k)
            if cur is None or cur[0]!=z: cur=[z,[P(*a)]]; runs.append(cur)
            cur[1].append(P(*b))
        for z,pts in runs:
            pts=dp(pts,0.9)
            d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)
            out.append(f'<path d="{d}" class="leg {z}" data-leg="{leg}"/>')
    return '\n'.join(out)
def land_svg():
    out=[]
    for f in gj['features']:
        g=f['geometry']; polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for poly in polys:
            ring=[P(la,lo) for lo,la in poly[0]]; h=len(ring)//2; pts=dp(ring[:h+1],1.2)[:-1]+dp(ring[h:],1.2)
            if len(pts)<3: continue
            if not any(-800<x<600 and -450<y<450 for x,y in pts): continue
            out.append('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z"/>')
    return '\n'.join(out)
def band_svg():
    pts=[P(*p) for p in Nlim]+[P(*p) for p in reversed(Slim)]
    return '<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z"/>'
