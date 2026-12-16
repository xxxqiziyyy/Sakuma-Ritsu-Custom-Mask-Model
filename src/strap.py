from export import *
from scipy.interpolate import CubicSpline
def straps():
    # Reference textile and keepers for the fitting illustration only
    tail=np.array([(73,-39),(72.9,-22),(72.5,-12),(71.5,-5),(68.45,.2),(66.55,4.9),(65.9,7.1),(66.2,8.2),(67.45,8.24),(70.5,8.1),(73,8.05),(74.3,6.2),(74.6,2),(74.8,-9),(75,-20),(75.6,-38),(76,-50)])
    tx=np.r_[0,np.linalg.norm(np.diff(tail,axis=0),axis=1).cumsum()]
    end=CubicSpline(tx,tail)(np.linspace(0,tx[-1],170))
    ang=np.linspace(0,pi,131)[1:-1]
    path=LineString(np.vstack((end,np.c_[76*np.cos(ang),-50-102*np.sin(ang)],end[::-1]*[-1,1]))*[1,-1])
    def lift(v):
        a=v.copy()
        a[:,1]+=np.minimum(28,.222*np.maximum(0,-v[:,2]))
        return a
    def sweep(t,a,b):
        return extr(path.buffer(t,cap_style='round'),a,b).rotate((-90,0,0)).warp_batch(lift)
    main=sweep(.7,-11,9)
    edges=merge(sweep(.74,-11,-9.8),sweep(.74,7.8,9))
    buckle=(extr(rbox(70.6,-13.1,78,11.1,1.34),25,29)-extr(rbox(72,-11.1,76.6,9.1,.62),24,30)).mirror((0,0,1)).warp_batch(lift)
    return [(main,[184,26,106]),(edges,[110,18,64]),(buckle,[57,43,73]),(mirror(buckle),[57,43,73])]
if __name__=='__main__':
    test="--draft" in sys.argv
    textile=straps()
    scene=full()
    print('Collision with fabric:',(textile[0][0]^make_body()).volume())
    if test:render(setup(scene+textile),800,610,yaw=50,elev=26,ctr=(1,-18,-23),span=330,samples=6,ortho=True).save(root/'strap-draft.png')
    else:render(setup(scene+textile),1530,1140,yaw=50,elev=26,ctr=(1,-18,-23),span=330,samples=65,ortho=True).resize((1224,912),Image.Resampling.LANCZOS).save(out/'穿带示意.png')
