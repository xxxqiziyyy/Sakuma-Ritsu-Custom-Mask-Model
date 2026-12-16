"""Tricolour back medallion, two decorative hose anchors and open wye.
The drawing plane is XY, +Y up the jacket, +Z outward. Unit mm.
"""
from model import *
from render import white, pink, dark, setup, render
from functools import lru_cache

# Both sockets are specified in radial coordinates, axis facing local -Y.
MAIN_DEPTH=84.
SIDE_DEPTH=63.
SIDE_ANGLE=-29.
MAIN_Z=8.6
SIDE_Z=6.25
WYE_Z=9.
WYE_ANGLE=53.
PORTS=((0,16), (180-WYE_ANGLE,17.0), (180+WYE_ANGLE,17.0))

def radial(s,angle,depth,z):
    return s.rotate((90,0,0)).translate((0,-depth,z)).rotate((0,0,angle))

def facet_prism(xy,r,t,zbase,ztop):
    """Chamfered smooth convex plates, with a flat bed side."""
    outer = Polygon(xy).buffer(-r).buffer(r,quad_segs=7)
    top=outer.buffer(-t,quad_segs=7)
    rings=[]
    for curve,h in [(outer,zbase),(outer,ztop-t),(top,ztop)]:
        rings.extend([[x,y,h] for x,y in list(curve.exterior.coords)[:-1]])
    return M.hull_points(np.array(rings))

def face_pattern():
    # Pink ring interrupted by three wide radial spokes.
    ring = lathe([(19.2,7.5),(34.5,7.5),(34.5,9.45),(33.8,10.15),
                  (19.9,10.15),(19.2,9.45)],144)
    bar=extr(Polygon([(-3.3,16.5),(3.3,16.5),(5.,37),(-5.,37)]),6,12)
    sectors=sub(ring,*[bar.rotate((0,0,x)) for x in (0,120,240)])
    core = lathe([(0,7.4),(15.2,7.4),(15.2,10.2),(14.45,10.95),
                  (7.,10.95),(6.25,10.2),(6.25,9.3),(0,9.3)],128)
    heart = lathe([(0,9.1),(6.41,9.1),(6.41,10.65),(5.65,11.25),(0,11.25)],96)
    return sectors,core,heart

def cable_guard():
    silhouette=[(0,-36.9),(19.0,-52),(7.7,-84),(-7.7,-84),(-19.0,-52)]
    shape=facet_prism(silhouette,3.6,2.6,0,17.2)
    jewel=[(0,-46.5),(11.1,-55.7),(4.25,-77.6),(-4.25,-77.6),(-11.1,-55.7)]
    insert=facet_prism(jewel,1.75,.88,15.55,17.65)
    pocket=extr(Polygon(jewel).buffer(-1.75).buffer(2.76,quad_segs=7),16.15,20)
    return (shape-pocket)+insert,insert

def side_socket():
    seat=facet_prism([(-6.5,-47),(6.5,-47),(5.4,-63),(-5.4,-63)],2.4,1.5,0,11.65)
    return seat.rotate((0,0,SIDE_ANGLE))

@lru_cache(None)
def crest():
    # A thin rear plate and concentric sloping bezel. Groove inside the outer white ring.
    bezel=lathe([(0,0),(55.5,0),(58.9,3.4),(59.6,4.7),(59.6,7.4),
                 (56.1,10.9),(54.3,10.9),(53.6,10.2),(52.8,10.2),
                 (51.55,11.45),(45.05,11.45),(42.5,9.8),(40.5,9.8),
                 (39.25,8.55),(0,8.55)],160)
    # Back recesses reduce the weight. A wide centre land accepts hook and loop tape.
    relief=lathe([(25,-1),(51.5,-1),(51.5,1.2),(48.25,4.45),(28,4.45),(25,1.45)],144)
    bezel-=relief
    # Recessed circular face and raised three-sector motif.
    disk=lathe([(0,6.2),(39.7,6.2),(39.7,8.15),(38.6,9.25),(36.7,9.25),
                (36,8.88),(0,8.88)],160)
    sectors,core,heart=face_pattern()
    guard,insert=cable_guard()
    button_shape=Polygon([(50.8,0),(60.3,8.5),(60.3,-8.5)]).buffer(-.9).buffer(.9)
    key=extr(button_shape,4,15)
    arrows=key+mirror(key)
    base=merge(bezel,disk,sectors,core,heart,guard,side_socket())
    # Pair of sewing holes per quadrant in the reveal, through the peripheral land.
    thread=[]
    for a in (43,137,222,318):
        for off in (-2.7,2.7):
            thread.append(cylinder(1.03,-3,18,32).translate((53.25,off,0)).rotate((0,0,a)))
    main_hole=radial(cylinder(5.4,-13.5,3),0,MAIN_DEPTH,MAIN_Z)
    side_hole=radial(cylinder(3.45,-10,3),SIDE_ANGLE,SIDE_DEPTH,SIDE_Z)
    whole=sub(base,main_hole,side_hole,*thread)
    # Intersect the exact colour domains after all drilling.
    bright = merge(sectors, core-cylinder(6.32,6.85,12,128),insert, arrows)
    darkest = merge(disk,cylinder(6.6,7.3,13,128))
    rose=whole ^ bright
    plum=(whole-rose)^darkest
    pale=whole-rose-plum
    return whole, [(pale,white),(rose,pink),(plum,dark)]

def barb(id_mm, exposed=16):
    r=id_mm/2
    steps=[(0,-2.0),(r-.11,-2),(r-.11,exposed-10),(r+.21,exposed-9.6),
           (r-.12,exposed-7.9),(r-.12,exposed-3.55),(r+.21,exposed-3.1),
           (r-.19,exposed-.56),(r-.54,exposed),(0,exposed)]
    return lathe(steps,80)

def plug(small=False):
    # Printed upright with straight cylindrical stem inside the medallion.
    if small:
        profile=[(0,-9.35),(2.75,-9.35),(3.17,-8.93),(3.17,-.5),(3.44,0),
                 (4.5,0),(4.9,.4),(4.9,3.85),(4.4,4.35),(0,4.35)]
        outer=lathe(profile,80)+barb(6,12).translate((0,0,4.35))
        return outer-cylinder(1.45,-11,19,64)
    profile=[(0,-12.9),(4.6,-12.9),(5.1,-12.4),(5.1,-.5),(5.3,0),
             (6.6,0),(7,.4),(7,5.95),(6.5,6.45),(0,6.45)]
    outer=lathe(profile,96)+barb(10).translate((0,0,6.45))
    return outer-cylinder(3.2,-14,26,80)

def junction_axis(s,angle,dist=0):
    return s.rotate((-90,0,0)).translate((0,dist,WYE_Z)).rotate((0,0,angle))

def splitter():
    front=[(-12.5,16),(12.5,16),(15.0,11),(9.4,-15.8),(-9.4,-15.8),(-15.,11)]
    centre=facet_prism(front,2.7,2.,0,18.)
    collar=lathe([(0,-6),(6.6,-6),(6.6,-.4),(6.2,0),(0,0)],72)
    outer=merge(centre,*[junction_axis(collar+barb(10),a,d) for a,d in PORTS])
    core=M.sphere(3.58,48).translate((0,0,WYE_Z))
    channels=[junction_axis(cylinder(3.2,-.1,d+18,72),a) for a,d in PORTS]
    return sub(outer,core,*channels).simplify(.003)

def assembly():
    obj,parts=crest()
    return parts+[(radial(plug(),0,MAIN_DEPTH,MAIN_Z),white),
                  (radial(plug(True),SIDE_ANGLE,SIDE_DEPTH,SIDE_Z),white)]

def quick():
    whole,parts=crest()
    group=assembly()
    for name,o in zip(('plate','white','pink','purple','plug','small','Y'),[whole,*[p for p,c in parts],plug(),plug(True),splitter()]):
        print(name,o.status(),o.bounding_box(),o.genus(),len(o.decompose()),o.num_tri(),round(o.volume(),1))
    print('collisions',[(whole ^ s).volume() for s,col in group[-2:]])
    for a,d in PORTS:
        ring=lathe([(5.25,.17),(8.,.17),(8.,40),(5.25,40)])
        print('hose OD 16',a,(junction_axis(ring,a,d)^splitter()).volume())
    render(setup(group),620,660,yaw=6,elev=-4,ctr=(0,-20,7),span=170,ortho=True,samples=14).save('badge.png')
    render(setup([(splitter(),white)]),480,480,yaw=19,elev=-32,ctr=(0,0,9),span=78,samples=12).save('Y.png')

if __name__=='__main__':quick()
