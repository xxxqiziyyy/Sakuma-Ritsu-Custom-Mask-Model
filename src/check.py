from model import *
from scipy.spatial import cKDTree
def check_intersections(ob,eps=1e-6):
    # Conservative segment vs face search, pruning by bounding box and shared topology
    v=np.array(ob.vertices);f=np.array(ob.faces)
    tri=v[f]
    a=tri.min(axis=1);b=tri.max(axis=1)
    c=(a+b)*.5
    r=(b-a).max(axis=1)*.5
    pairs=[]
    for l,h in zip([0,.2,.5,1,2,4,8,16,32],[.2,.5,1,2,4,8,16,32,128]):
        ids=np.where((r>l)&(r<=h))[0]
        if not len(ids):continue
        tree=cKDTree(c[ids])
        ix=tree.query_ball_point(c,r+h,p=np.inf)
        i=np.repeat(np.arange(len(f)),list(map(len,ix)))
        j=ids[np.concatenate(ix).astype(int)]
        k=(i!=j)&np.all((b[i]+eps>=a[j])&(b[j]+eps>=a[i]),1)
        i=i[k]; j=j[k]
        k=~np.any(f[i,:,None]==f[j,None,:],axis=(1,2))
        i=i[k];j=j[k]
        # test edges of i against j
        T=tri[j]
        u=T[:,1]-T[:,0];v1=T[:,2]-T[:,0]
        n=np.cross(u,v1);nr=np.linalg.norm(n,axis=1)
        for ti in range(3):
            p=tri[i,ti]
            d=tri[i,(ti+1)%3]-p
            def dot(x,y):return np.sum(x*y,axis=-1)
            det=-dot(d,n)
            div=1/np.where(np.abs(det)>nr*1.e-8,det,1.)
            tt=p-T[:,0]
            t=dot(tt,n)*div
            C=np.cross(tt,d)
            uu=dot(C,v1)*div;vv=-dot(C,u)*div
            k=(np.abs(det)>nr*1.e-8)&(t>=-eps)&(t<=1+eps)&(uu>=-eps)&(vv>=-eps)&(uu+vv<=1+eps)
            if k.any():pairs.append(np.c_[i[k],j[k],p[k]+t[k,None]*d[k]])
    return np.concatenate(pairs) if len(pairs) else np.zeros((0,5))
if __name__=='__main__':
    for name,s in [('form',main_form()),('body',make_body()),('disc',cap()),('coil',spiral()),('tube',hose())]:
        ob=mesh(s);p=check_intersections(ob)
        print(name,'intersections',len(p),'MinArea',ob.area_faces.min())
        if len(p):
            print(p[:4],p[:,2:].min(0),p[:,2:].max(0));np.savetxt(Path(__file__).parent/(name+'.csv'),p,fmt='%0.5f')
