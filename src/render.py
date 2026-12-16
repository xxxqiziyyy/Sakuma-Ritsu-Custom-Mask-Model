from model import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image
import sys
def norms(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-9)
def setup(parts):
    meshes=[];c=[]
    for part,color in parts:
        ob=mesh(part)
        meshes.append(ob)
        c.extend([color]*len(ob.faces))
    ob=tm.util.concatenate(meshes)
    s=EmbreeScene()
    model=TriangleMesh(s,ob.vertices.astype('f'),ob.faces.astype('i'))
    n=ob.face_normals.astype('f')
    # face-vertex normals split at bevels
    vn=ob.vertex_normals[ob.faces].astype('f')
    vn=np.where((np.sum(vn*n[:,None],-1)>.895)[...,None],vn,n[:,None])
    colors=(np.array(c,dtype='f')/255.)**2.2
    return s,model,n,vn,colors
def render(data,w=850,h=850,yaw=31,elev=13,ctr=(0,-18,52),span=215,samples=16,ortho=False,bg=True):
    scene,model,normals,vn,colors=data
    a,b=np.deg2rad([yaw,elev])
    sight=np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)],'f')
    right=np.array([cos(a),0,-sin(a)],'f')
    up=np.cross(sight,right)
    gy,gx=np.mgrid[:h,:w].astype('f')
    screen=(np.array(ctr,'f')+((gx-w*.5)[:,:,None]*right-(gy-h*.5)[:,:,None]*up)*(span/w)).reshape(-1,3)
    if ortho: origins=screen+sight*500;dr=np.tile(-sight,(w*h,1))
    else: origins=np.tile(np.array(ctr,'f')+sight*500,(w*h,1));dr=norms(screen-origins)
    q=scene.run(origins,dr,output=1)
    ii=q['primID']!=-1
    ids=q['primID'][ii]
    p=origins[ii]+dr[ii]*q['tfar'][ii,None]
    eye=-dr[ii]
    f=normals[ids]
    u=q['u'][ii,None];v=q['v'][ii,None]
    n=norms((1.-u-v)*vn[ids,0]+u*vn[ids,1]+v*vn[ids,2])
    alb=colors[ids]
    start=p+f*.016
    key=norms(-.58*right+.83*up+.74*sight)
    rim=norms(.8*right+.6*up-.5*sight)
    fill=norms(.72*right-.38*up+.45*sight)
    def dot(x,y):return np.maximum(0,(x*y).sum(-1,keepdims=True))
    rng=np.random.default_rng(21)
    ao=np.zeros_like(u); lit=np.zeros_like(u)
    for j in range(samples):
        r=norms(rng.normal(size=n.shape).astype('f'))
        ray=norms(f+r)
        d=scene.run(start,ray,output=1)['tfar'][:,None]
        ao+=np.minimum(1,d/38.)**.65
        ray=norms(key+r*.47)
        lit+=dot(n,ray)*(scene.run(start,ray)[:,None]<0)
    ao/=samples
    lit/=samples
    diff=alb*((.27+.18*dot(n,up)+.18*dot(n,fill))*ao*np.array([.9,.93,1.08],'f')+.80*lit+.41*dot(n,rim)*ao)
    spec=(.13*dot(n,norms(key+eye))**24*lit+.135*dot(n,norms(rim+eye))**18*ao+.038*dot(n,norms(fill+eye))**38*ao)
    rgb=diff+spec+(.07*(1-dot(n,eye))**3)*ao
    rgb=np.where(rgb>.85,.85+.15*(1-np.exp(-np.maximum(0,rgb-.85)/.15)),rgb)
    out=np.zeros((w*h,4),np.uint8)
    if bg:out[:,:3]=np.array([30,34,47])[None]+(gy.ravel()[:,None]/h)*18;out[:,3]=255
    out[ii,:3]=(np.clip(rgb,0,1)**(1/2.2)*255).astype('uint8');out[ii,3]=255
    return Image.fromarray(out.reshape(h,w,4))
white=[226,229,240];pink=[252,19,114];dark=[59,24,51];gray=[152,157,184]
def parted():
    b=make_body();r=max((b^stripe()).decompose(),key=lambda s:s.volume())
    r=merge(r,b^grille_color(),b^cheek_stripe());w=b-r
    ca=cap();c1=ca^cap_color();c2=(ca-c1)^cap_pink();c3=ca-c1-c2
    return [(w,white),(r,pink)],[(c3,white),(c2,pink),(c1,dark)]
def full():
    body,caps=parted()
    parts=body+[(pod_place(s),c) for s,c in caps]+[(mirror(pod_place(s)),c) for s,c in caps]
    parts.extend([(spout(hose()),pink),(spout(spiral().translate((0,0,3.1))),pink)])
    return parts
if __name__=='__main__':
    sc=setup(full())
    for i,(a,e) in enumerate([(32,13),(0,3),(146,6),(-64,-17)]):
        render(sc,680,680,yaw=a,elev=e,samples=5).save(Path(__file__).parent/('v%d.png'%i))
