from back import *
from export import root,out,full
from scipy.interpolate import CubicSpline
from strap import straps
import sys

Y_CENTER=-213.
def hose_path(points,radius,bore):
    """A flexible hose around a smooth centreline for illustrating assembly."""
    nodes=np.array(points,dtype=float)
    arc=np.r_[0,np.linalg.norm(np.diff(nodes,axis=0),axis=1).cumsum()]
    tangent=np.diff(nodes,axis=0)/np.diff(arc)[:,None]
    path=CubicSpline(arc,nodes,axis=0,bc_type=((1,tangent[0]),(1,tangent[-1])))
    ts=np.linspace(0,arc[-1],int(arc[-1]/1.7)+2)
    xyz=path(ts)
    t=path(ts,1)
    t/=np.linalg.norm(t,axis=1)[:,None]
    # Parallel transport the two cross-section directions to avoid a twist.
    side=np.array([1.,0,0]) if abs(t[0,0])<.8 else np.array([0.,0,1])
    vertices=[]
    steps=48
    angles=np.linspace(0,2*pi,steps,endpoint=False)
    for c,n in zip(xyz,t):
        side-=np.dot(side,n)*n
        side/=np.linalg.norm(side)
        around=np.cos(angles[:,None])*side+np.sin(angles[:,None])*np.cross(n,side)
        vertices.extend(c+radius*around)
        vertices.extend(c+bore*around)
    idx=np.arange(len(vertices)).reshape(len(ts),2,steps)
    faces=[]
    def strip(i,j):
        n=np.roll(i,-1,-1)
        m=np.roll(j,-1,-1)
        faces.extend(np.stack([i,n,m],-1).reshape(-1,3))
        faces.extend(np.stack([i,m,j],-1).reshape(-1,3))
    strip(idx[:-1,0],idx[1:,0])
    strip(idx[1:,1],idx[:-1,1])
    strip(idx[0,1],idx[0,0])
    strip(idx[-1,0],idx[-1,1])
    return solid(vertices,faces)

def back_fit():
    crest_parts=assembly()
    y_drop=splitter().translate((0,Y_CENTER,0))
    trunk=hose_path([(0,-90.65,MAIN_Z),(0,-97,MAIN_Z),(0,-104,MAIN_Z),(0,-112,MAIN_Z),(1.5,-144,9.4),(0,-175,9),(0,-182,9),(0,-191,9),(0,Y_CENTER+16.15,9)],7.1,5.29)
    def lead(angle,d,z):
        a=np.deg2rad(angle)
        return (sin(a)*d,-cos(a)*d,z)
    aux=hose_path([lead(SIDE_ANGLE,d,SIDE_Z) for d in [67.45,73,79,85,96]]+
                  [(-59,-121,6.5),(-78,-168,8),(-106,-212,15),(-138,-252,25),(-141,-278,27),(-130,-316,24)],4.3,3.33)
    branch=hose_path([lead(WYE_ANGLE,d,9.) for d in [17.12,23,29,35,44]]+
                     [(64,-41,10),(103,-54,12),(141,-66,13),(161,-76,14),(165,-106,16)],7.1,5.29).translate((0,Y_CENTER,0))
    return crest_parts+[(y_drop,white)]+[(s,[241,28,122]) for s in [trunk,aux,branch,mirror(branch)]]

def mask_line():
    return hose_path([(0,-54.45,79),(0,-63,79),(0,-71,79),(0,-77,79),(0,-103,79),(0,-119,79),(5,-154,75)],6.65,5.25)
if __name__=='__main__':
    demo=back_fit()
    print('Tube fits',[[round((m^t).volume(),4) for m,c in demo[:-4]] for t,c in demo[-4:]],flush=True)
    print('Route checks',[(demo[i][0]^demo[j][0]).volume() for i in range(-4,0) for j in range(i+1,0)])
    test='--draft' in sys.argv
    if test:
        render(setup(demo),640,720,yaw=3,elev=-2,ctr=(3,-129,7),span=368,ortho=True,samples=8).save('backdraft.png')
        render(setup(full()+[(mask_line(),pink)]),560,680,yaw=54,elev=3,ctr=(0,-43,56),span=193,ortho=True,samples=14).save('frontdraft.png')
    else:
        from PIL import Image
        render(setup(demo),1536,1728,yaw=3,elev=-2,ctr=(3,-129,7),span=368,ortho=True,samples=65).resize((1152,1296),Image.Resampling.LANCZOS).save(out/'背饰接管示意.png')
        print('back tubes',flush=True)
        render(setup(full()+[(mask_line(),pink)]),1300,1500,yaw=53,elev=3,ctr=(0,-38,56),span=195,ortho=True,samples=78).resize((1040,1200),Image.Resampling.LANCZOS).save(out/'面罩侧视.png')
        print('profile',flush=True)
        render(setup(assembly()+[(splitter().translate((0,-160,10)),white)]),1260,1450,yaw=11,elev=-8,ctr=(2,-62,8),span=240,samples=57,ortho=True,bg=False).save(root/'backcover.png')
        print('cover',flush=True)
