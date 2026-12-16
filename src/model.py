"""Cosplay half-mask. Dimensions in mm, X left-right, Y up, Z forwards.
python -m pip install manifold3d numpy scipy shapely trimesh pillow
"""
from pathlib import Path
import numpy as np, math
from math import sin,cos,pi
import manifold3d as md
from shapely.geometry import Polygon,LineString,box
from shapely.geometry.polygon import orient
from scipy.interpolate import PchipInterpolator
import trimesh as tm
M=md.Manifold
CS=md.CrossSection
def merge(*pieces):
    return M.batch_boolean(list(pieces),md.OpType.Add)
def sub(base,*tools):
    return M.batch_boolean([base,*tools],md.OpType.Subtract)
def mirror(s): return s.mirror((1,0,0))
def solid(points,faces):
    v=np.array(points,dtype=float).reshape(-1,3)
    f=np.array(faces,dtype=np.uint64).reshape(-1,3)
    s=M(md.Mesh64(v,f))
    assert s.status()==md.Error.NoError, s.status()
    if s.volume()<0: s=M(md.Mesh64(v,f[:,[0,2,1]].copy()))
    assert s.volume()>0
    return s
def signpoly(poly):
    pg=orient(poly,sign=1.)
    return CS([np.array(p.coords)[:-1] for p in [pg.exterior,*pg.interiors]])
def extr(poly,z0,z1):
    return signpoly(poly).extrude(z1-z0).translate((0,0,z0))
def rbox(x0,y0,x1,y1,r):
    return box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=8)
def cylinder(r,z0,z1,n=96):return M.cylinder(z1-z0,r,r,n).translate((0,0,z0))
def lathe(rz,n=96):return M.revolve(signpoly(Polygon(rz)),n)
def mesh(s):
    m=s.to_mesh64()
    return tm.Trimesh(m.vert_properties[:,:3].copy(),m.tri_verts.copy(),process=False)
def band_grid(a,b):
    # Closed loft with shared vertices across all corners, two open parameter directions
    n,m,_=a.shape
    ix=np.arange(n*m).reshape(n,m)
    v=np.stack([a,b])
    F=[]
    def quads(i,j,k,l):
        F.extend(np.stack([i,j,k],-1).reshape(-1,3))
        F.extend(np.stack([i,k,l],-1).reshape(-1,3))
    for i in (ix, ix[::-1,:]+m*n):
        quads(i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:])
    for row in (ix[:,0],ix[-1,:],ix[::-1,-1],ix[0,::-1]):
        quads(row[1:],row[:-1],row[:-1]+n*m,row[1:]+n*m)
    return solid(v,F)

# Smooth upper envelope over nose, hard chine over jaw, cheek returns.
xg=np.array([0,8,14,18,24,30,35,43,52,60,66,70,72.5])
Y=np.array([
[46,44,39,34,27,22,20,20,20,20,20,20,18],
[53,51,46,41,34,28,25,24,24,24,24,23,20],
[54,52,47,42,35,29,26,25,25,25,25,24,21],
[48,46,41,36,29,24,22,22,22,22,22,21,19],
[39,37,32,27,20,15,14,15,16,16,16,15,14],
[18,17,14,11,8,6,6,7,8,8,8,7,6],
[-9,-8,-6,-4,-1,1,1,1,1,1,1,0,-1],
[-17,-17,-16,-13,-8,-5,-4,-4,-5,-5,-5,-6,-7],
[-51,-51,-51,-47,-43,-39,-35,-31,-28,-25,-24,-23,-21],
[-51,-51,-51,-47,-43,-39,-35,-31,-28,-25,-24,-23,-21],
[-46,-46,-45,-43,-40,-36,-33,-29,-26,-23,-22,-21,-19],
[-35,-35,-35,-34,-33,-31,-29,-26,-24,-21,-20,-19,-17],
[-30,-30,-30,-30,-29,-28,-26,-23,-21,-19,-18,-17,-15]
],float)
Z=np.array([
[43,41,37,34,31,29,26,22,18,12,6,2,0],
[50,49,46,43,40,37,34,30,25,18,11,6,2],
[61,60,58,55,51,47,43,37,31,24,16,10,4],
[74,73,70,67,62,57,53,46,38,30,21,13,6],
[81,80,78,75,71,66,61,53,44,35,25,15,7],
[88,87,85,82,77,71,65,56,46,37,26,16,8],
[91,90,88,85,79,72,65.5,56.5,46.4,37.4,26.5,16.5,8.3],
[96,96,95,90,82,74,66,56.5,46.4,37.4,26.5,16.5,8.3],
[92,92,92,87,79,71,64,55,45,36,25.5,16,8],
[66,66,66,65,62,58,54,47,38,29,20,12,6],
[54,54,53,52,50,48,45,39,32,24,16,9,4],
[36,36,36,35,34,32,30,27,22,16,10,5,2],
[29,29,29,28,27,26,24,21,17,12,6,2,0]
],float)
# (negative Y at crown, negative Z toward the face)
dy=np.array([-1.9,-2.3,-2.6,-2.1,-1.45,-.6,0,0,2.6,2.6,2.4,2.3,2.2])
dz=np.array([1.6,.9,-.5,-1.6,-2.25,-2.65,-2.6,-2.7,-2.8,.4,1.45,1.7,1.6])
Y[:, -3:]=np.array([
 [25.2,24.8,24.0,21.6,16.,8.,1.,-5.,-21.8,-22.5,-23.,-23.6,-24.],
 [25.2,24.8,24.0,21.6,16.,8.,1.,-5.,-21.8,-22.5,-23.,-23.6,-24.],
 [24.,23.5,22.5,20.6,15.,8.,1.,-5.,-20.,-20.7,-21.3,-21.8,-22.]
]).T
Y[:, -1]=Y[:,-2]
Y[0,7:10]=[20.5,21.6,23.6]
Y[1,7:10]=[24,24.3,24.6]
Z[:, -1]=0.
Z[:, -2]=[2.,3.,4.,5.,6.,7.,7.5,7.5,7.,6.,5.,3.,2.]
# Extend the curved return under chin and raise bridge opening while keeping coupler flat.
Y[0,:7]=[49.5,47.8,43.0,36.5,28.5,22.9,20.4]
Y[1,:7]=[53.4,52.2,48.7,43,35.5,28.9,25.4]
Y[2,:7]=[54,52.9,49.2,43.8,36.5,30,26.8]
Y[3,:7]=[48,46.3,42,36.9,29.7,24.3,22.2]
Z[0,:7]=[41,38.5,34.5,31.7,29.3,27.6,25.3]
Y[10,:10]=[-49.9,-49.9,-49.9,-46,-42,-38,-34,-30,-27,-24]
Y[11,:10]=[-47.65,-47.45,-47.0,-44.2,-40.5,-36.4,-32.7,-28.6,-25.9,-22.9]
Y[12,:10]=[-45.4,-45.1,-44.1,-42,-38,-34.5,-31.2,-27.3,-24.3,-21.6]
Z[12,:9]=[31,30.5,29,27.8,26.3,24.8,23.2,20.6,16.8]
Z[11,:9]=[41,40.8,39.6,38.6,37,34.6,32.9,28.7,23.2]
dy[0]=-2.45
dy[-1]=2.2
dz[-2:]=[.95,.8]
fy=PchipInterpolator(xg,Y,axis=1)
fz=PchipInterpolator(xg,Z,axis=1)
def smoothstep(u):
    t = np.clip(u,0,1)
    return t*t*(3-2*t)

def sculpt(surface):
    """Cradle the recessed panel inside the arch. Displace both wall surfaces together."""
    result = surface.copy()
    x,y,z = np.moveaxis(result, -1, 0)
    side = np.abs(x)
    # Radius grows gradually from the brow down to the jaw.
    radius = np.sqrt((x/(26.7-.138*np.maximum(y,0)))**2 + (np.maximum(0,y)/37.8)**2)
    within = 1-smoothstep((radius-.79)/.24)
    bottom = smoothstep((y+14-.33*side)/9.2)
    crest = 1.15*np.exp(-((radius-1.095)/.078)**2)
    recess = 6.8*within*(1-.29*np.minimum(radius,1)**2)
    z += (crest-recess)*bottom*smoothstep((z-55)/13)
    # Taper the lower jaw toward the ear, preserving strap surfaces.
    blend = np.interp(side,[0,14,22,30,44,53,62,68,73],[0,0,3,7.5,12,11,5,0,0])
    y += blend*smoothstep((-y-5)/18)
    return result

def main_form():
    xp=np.unique(np.concatenate([np.linspace(l,r,int(np.ceil((r-l)/.98))+1) for l,r in zip(xg,xg[1:])]))
    x=np.r_[-xp[:0:-1],xp]
    a=np.abs(x)
    yy,zz=fy(a),fz(a)
    front=np.stack([np.broadcast_to(x,yy.shape),yy,zz],-1)
    # cubic interpolation nose to bridge, crisp lower and side facets
    f=PchipInterpolator(np.arange(8),front[:8],axis=0)
    t=np.linspace(0,7,80)
    outer=np.concatenate([f(t),front[8:]])
    fx=np.interp(a,[0,14,24,35,60,66,70,72.5],[0,0,.85,1.75,1.8,2.1,2.4,2.55])
    fzscale=np.interp(a,[0,14,24,35,60,66,70,72.5],[1,1,.85,.70,.66,.43,.25,0.])
    fyscale=np.interp(a,[0,14,24,35,60,66,70,72.5],[1,1,.88,.88,1.0,1.15,1.0,1.])
    inner=front.copy()
    inner[:,:,0]-=np.sign(x)*fx
    inner[:,:,1]+=dy[:,None]*fyscale
    inner[-1,:,1]+=np.interp(a,[0,24,47,54],[.75,.6,0,0])
    inner[:3,:,1]-=np.interp(a,[0,52,60,66,70,72.5],[0,0,.5,.55,0,0])
    inner[9:,:,1]+=np.interp(a,[0,52,60,66,70,72.5],[0,0,.4,.65,.3,.3])
    inner[:,:,2]+=dz[:,None]*fzscale
    inner=np.concatenate([PchipInterpolator(np.arange(8),inner[:8],axis=0)(t),inner[8:]])
    body=band_grid(sculpt(outer),sculpt(inner))
    return body

pod_angle=47.0
pod_orig=(46.,19.6,53.35)
def cheek(s):return s.rotate((0,pod_angle,0)).translate(pod_orig)
def spout(s):return s.rotate((90,0,0)).translate((0,-51,79))
def front(s):return s.rotate((math.degrees(math.atan(4/34)),0,0)).translate((0,-34,94))
def x_panel():
    # Hourglass vent with a bevelled raised rim matching the prow
    frame=[(-13,15),(13,15),(10.8,-15),(-10.8,-15)]
    rim=Polygon(frame).buffer(.8,quad_segs=3)
    ledge=extr(rim,-3.8,.94)
    holes=[ [(-9.9,13),(9.9,13),(0,2.5)], [(-8.1,-12.9),(8.1,-12.9),(0,-2.4)],
         [(-10.9,10),(-1.95,0),(-9.1,-10.4)],[(10.9,10),(1.95,0),(9.1,-10.4)]]
    vents=merge(*[extr(Polygon(h).buffer(-.92).buffer(.92,quad_segs=6),-10,4) for h in holes])
    return front(ledge),front(vents)
def grille():
    slats=merge(*[extr(rbox(i*3.15-.94,-13.75,i*3.15+.94,13.75,.55),-2.9,-1.45) for i in range(-3,4)])
    return front(slats)
def grille_color():
    return front(extr(Polygon([(-12.1,14),(12.1,14),(10.4,-13.75),(-10.4,-13.75)]),-3.28,-1.4))
def emblem(grow=0):
    # Three chevrons with a closed floor
    a=[(-8.9,6.2),(-1.2,18.8),(1.2,18.8),(8.9,6.2),(4.2,6.2),(0,13),(-4.2,6.2)]
    p=Polygon(a).buffer(-.8).buffer(.8+grow,quad_segs=6)
    arr=extr(p,69,105)
    return merge(*[arr.rotate((0,0,q)) for q in (0,120,240)]).scale((.936,.936,1)).translate((0,10,0))
UPPER=13
HEAD=21.5
def orient_tab(s):return s.rotate((0,-90,0)).rotate((0,-16,0)).translate((72.45,0,1.7))
def loop():
    # small top tie eye, rounded. long direction follows upper cheek
    ctr=11.35
    tab=extr(rbox(ctr-UPPER/2-3,17.5,ctr+UPPER/2+3,31.3,2.9),-1.95,1.95)
    cut=extr(rbox(ctr-UPPER/2,25.55,ctr+UPPER/2,28.55,1.),-8,8)
    return orient_tab(tab),orient_tab(cut)
def rear():
    # The vertical load path lies behind the caps and is independent from the top eyes.
    pad=extr(rbox(1.,-15.5,12.8,13.5,3.5),-.3,2.)
    slot=extr(rbox(5.25,-1-HEAD/2,8.75,-1+HEAD/2,1.1),-9,9)
    return orient_tab(pad),orient_tab(slot)
def relief(shell):
    # Blind stepped engraving. The rear surface stays intact.
    outline = emblem(.61) - emblem(-.44)
    deeper = (shell - shell.translate((0,0,-1.07))) ^ outline
    inset = (shell - shell.translate((0,0,-.52))) ^ emblem()
    return sub(shell,deeper,inset)

# Each raised cheek socket carries a narrow radial air gap. The flat target lid
# can be printed on the plate without inaccessible support inside the rim.
CAP_HEIGHT=11.85
def socket_land():
    shoulder = lathe([(0,-7.4),(19.5,-7.4),(23.3,-4.2),(23.3,2.9),(22.4,4.2),(0,4.2)])
    collar = lathe([(15,3.75),(22.55,3.75),(25.6,7),(25.6,8.3),(25,8.9),(15,8.9)])
    web = extr(rbox(16,-3,23.8,3,1.35),8.3,CAP_HEIGHT)
    posts = [web.rotate((0,0,angle)) for angle in range(0,360,60)]
    land = merge(shoulder,collar,*posts)
    void = cylinder(16.55,-4.95,12.5) + cylinder(8.6,-13,12).translate((0,-8.6,0))
    return cheek(land),cheek(void)
    
def make_body():
    body=main_form()
    print('Form:',body.bounding_box(),body.volume(),body.genus())
    # tangent sockets, annular glue lands
    land,hole=socket_land()
    tab,slot=loop()
    panel,vent=x_panel()
    socket=spout(lathe([(0,-6.5),(9.3,-6.5),(11,-4.8),(11,-1),(0,-1)]))
    bore=spout(cylinder(6.55,-13,3))
    pad,rearslot=rear()
    body=merge(relief(body),land,mirror(land),tab,mirror(tab),pad,mirror(pad),panel,socket)
    body=sub(body,hole,mirror(hole),rearslot,mirror(rearslot),vent,bore,slot,mirror(slot))
    body=body+grille()
    # round rear ends on lower cheek and trim exactly flat onto bed
    cut=box(-6,-45,10,-15)-rbox(.45,-24,24,2,6.4)
    cutter=extr(cut,-91,91).rotate((0,-90,0))
    body=(body-cutter).trim_by_plane((0,0,1),.45)
    body=body.simplify(.012).trim_by_plane((0,0,1),.72).simplify(.006)
    return body.warp_batch(lambda v: np.maximum(v,[-100,-51,.72]))

if __name__=='__main__':
    for name,obj in [('form',main_form()),('body',make_body())]:
        print(name,obj.status(),obj.volume(),obj.num_tri(),obj.genus(), [s.volume() for s in obj.decompose()])
        ob=mesh(obj); print(ob.is_volume,ob.euler_number)
        ob.export(str(Path(__file__).parent/(name+'.stl')))



def cap():
    # An uninterrupted front target with side exhaust gaps between the two flanges
    rim = lathe([(22,7.65),(27.6,7.65),(30.5,10.6),(30.5,13.0),(28.2,15.3),
                 (25.7,15.3),(24.2,13.8),(24.2,12),(22,10.8)],16).rotate((0,0,11.25))
    face = lathe([(0,7.65),(24,7.65),(25,8.75),(25,12.3),(24,13.3),(22.7,13.3),
                  (22,12.8),(15.65,12.8),(15.1,13.55),(10.55,13.55),(9.95,12.8),
                  (5.65,12.8),(5.15,13.5),(4.7,13.9),(0,13.9)],112)
    return (rim+face).simplify(.002)

def cap_color():
    return merge(cylinder(5.43,11.6,15),lathe([(10.21,11.6),(15.38,11.6),(15.38,15),(10.21,15)]),
                 lathe([(22.37,11.6),(24.23,11.6),(24.23,15),(22.37,15)]))
def cap_pink():
    return cylinder(22.55,11.95,15)

def hose(idmm=10.):
    r=idmm*.5
    hole=r-1.8
    return lathe([(hole,-5.95),(5.7,-5.95),(6.25,-5.4),(6.25,-.65),(6.34,0),
        (11.45,0),(11.9,.45),(11.9,2.7),(11.5,3.1),(r+.34,3.1),(r-.12,3.65),
        (r-.12,8.7),(r+.22,9.15),(r-.12,10.9),(r-.12,14.7),(r+.22,15.15),
        (r-.18,17.6),(r-.50,18.2),(hole+.35,18.2),(hole,17.85)],80)
def spiral():
    # sleeve free bore 17 mm, three open turns. flat bonding face at Z0
    length=51.0
    rim=lathe([(8.5,0),(11.6,0),(12.15,.55),(12.15,2.65),(11.4,3.4),(9.05,3.4),(8.5,2.85)])
    bottom=rim.mirror((0,0,1)).translate((0,0,length))
    section=np.array([(8.65,-1.25),(8.98,-2.05),(9.80,-2.45),(12.05,-2.45),(12.85,-1.95),(13.25,-1.15),(13.25,1.15),(12.85,1.95),(12.05,2.45),(9.80,2.45),(8.98,2.05),(8.65,1.25)])
    turns=3
    n=turns*144+1
    v=[]
    for t in np.linspace(0,1,n):
        th=t*2*pi*turns-pi/2
        for r,y in section:
            v.append([r*cos(th),r*sin(th),2.55+(length-5.1)*t+y])
    f=[]
    k=len(section)
    for j in range(n-1):
        for i in range(k):
            a=j*k+i;b=j*k+(i+1)%k
            f.extend([(a,b,b+k),(a,b+k,a+k)])
    for i in range(1,k-1):
        f.extend([(0,i+1,i),((n-1)*k,(n-1)*k+i,(n-1)*k+i+1)])
    return merge(rim,solid(v,f),bottom).simplify(.002)
def pod_place(s):
    return cheek(s.translate((0,0,4.2)))
def cheek_stripe():
    ring=cheek(lathe([(23.,6.8),(28.,6.8),(28.,8.83),(23.,8.83)]))
    return ring + mirror(ring)
def stripe():
    # Continuous coloured arch with a smooth crown.
    p=np.array([(0,44),(6,42.7),(11,40),(16,35),(20,30),(24,23),(27,16),(29,9),(30,0),(30,-3)])
    from scipy.interpolate import CubicSpline
    knots=np.r_[p[:0:-1]*[-1,1],p]
    smooth=CubicSpline(np.arange(len(knots)),knots)(np.linspace(0,len(knots)-1,121))
    return extr(LineString(smooth).buffer(2.58,quad_segs=10),59,106)

def quick():
    m=make_body();c=cap();p=spiral();h=hose()
    print('Checks')
    for name,o in zip(['body','cap','spiral','hose','red'],[m,c,p,h,m^stripe()]):
        print(name, o.status(),o.bounding_box(),int(o.volume()),len(o.decompose()),o.genus(),o.num_tri())
    print('collisions',[(a^b).volume() for a,b in [(m,pod_place(c)),(m,spout(h)),(spout(h),spout(p.translate((0,0,3.1))))]])
if __name__=='__main__':quick()



def trial():
    # rear contact rim from the final shell, incl. narrow reinforcements
    x=np.array([0,8,14,18,24,30,35,43,52,60,66,70,72.5,82])
    z=np.array([50.65,49,45,42,39,37,34,30,26,25,25,25,25,25])
    q=np.r_[np.c_[-x[:0:-1],-z[:0:-1]],np.c_[x,-z],[[82,5],[-82,5]]]
    cutter=extr(Polygon(q),-58,58).rotate((-90,0,0))
    obj=(make_body()^cutter)
    return max(obj.decompose(),key=lambda a:a.volume()).simplify(.008)
def gauge():
    # Two slots and both mating diameters
    base=extr(rbox(-23,-12,23,22,4),0,4.1)
    return sub(base,cylinder(8.50,-1,6).translate((10.5,0,0)),cylinder(6.55,-1,6).translate((-11,0,0)),extr(rbox(-20,13.5,-20+HEAD,17,1.1),-1,6),extr(rbox(20-UPPER,13.5,20,16.5,1.0),-1,6))
