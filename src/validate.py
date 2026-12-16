from export import *
from check import check_intersections
import xml.etree.ElementTree as ET
import itertools,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def checkmesh(m):
    assert m.is_watertight and m.is_winding_consistent and m.is_volume and np.isfinite(m.vertices).all()
    assert m.area_faces.min()>0
    aa=m.edges_unique
    nc=connected_components(coo_matrix((np.ones(len(aa)),aa.T),shape=(len(m.vertices),)*2),directed=False,return_labels=False)
    return nc
def testpiece(m):
    count=checkmesh(m)
    assert count==1
    p=check_intersections(m,1.e-9)
    assert not len(p),p[:2]
    return (round(m.volume,3),m.extents.round(3).tolist())
def getmat(s):
    a=np.array(s.split(),float).reshape(4,3)
    mat=np.eye(4)
    mat[:3]=a.T
    return mat
def verify(f):
    z=zipfile.ZipFile(f)
    assert not z.testzip()
    data={}
    for item in z.namelist():
        if item.endswith(('.model','.rels','.xml','.config')) and item!='Metadata/project_settings.config':
            data[item]=ET.fromstring(z.read(item))
    def objs(x):return {e.get('id'):e for e in x.findall('./{*}resources/{*}object')}
    def tomesh(o):
        v=np.array([(t.get('x'),t.get('y'),t.get('z')) for t in o.findall('./{*}mesh/{*}vertices/{*}vertex')],float)
        t=np.array([(t.get('v1'),t.get('v2'),t.get('v3')) for t in o.findall('./{*}mesh/{*}triangles/{*}triangle')],int)
        ob=tm.Trimesh(v,t,process=False)
        checkmesh(ob)
        return ob
    top=data['3D/3dmodel.model']
    obdict=objs(top)
    placed=[];assembled=[];print(f.name)
    is_native='Metadata/model_settings.config' in data
    if is_native:
        config=data['Metadata/model_settings.config']
        mult=json.loads(z.read('Metadata/project_settings.config'))
        assert len(mult['filament_colour'])==3
        assert mult['nozzle_diameter']==['0.2','0.2']
        assert mult['enable_support']=='1'
        assert {k.get('id') for k in config.findall('object')}==set(obdict)
        assert set(e.get('value') for e in config.findall('./plate/model_instance/metadata[@key="object_id"]'))==set(obdict)
        mats={k.get('object_id'):getmat(k.get('transform')) for k in config.findall('assemble/assemble_item')}
        assert set(mats)==set(obdict)
    for item in top.findall('./{*}build/{*}item'):
        pid=item.get('objectid')
        o=obdict[pid]
        if is_native:
            comp=[]
            for c in o.findall('./{*}components/{*}component'):
                cp=c.get('{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path')[1:]
                geom=tomesh(objs(data[cp])[c.get('objectid')])
                # per material volumes split at true boundaries
                pp=config.find('object[@id="'+pid+'"]/part[@id="'+c.get('objectid')+'"]')
                assert 1<=int(pp.find('metadata[@key="extruder"]').get('value'))<=3
                assert not len(check_intersections(geom,1.e-9))
                comp.append(geom.apply_transform(getmat(c.get('transform'))))
            ob=tm.util.concatenate(comp)
            assembled.append(ob.copy().apply_transform(mats[pid]))
        else:
            ob=tomesh(o)
            assert checkmesh(ob)==1
        ob.apply_transform(getmat(item.get('transform')))
        assert abs(ob.bounds[0,2])<.001
        assert np.all(ob.bounds[0,:2]>0) and np.all(ob.bounds[1,:2]<([325,320] if is_native else [256,256]))
        print(pid,'cc',round(ob.volume/1000,3),'dims',ob.extents.round(2), 'position',ob.bounds[:,:2].round(2).tolist())
        placed.append(ob)
    for a,b in itertools.combinations(placed,2):
        assert np.any((a.bounds[0,:2]-b.bounds[1,:2])>10) or np.any((b.bounds[0,:2]-a.bounds[1,:2])>10)
    if is_native:
        print('overall',tm.util.concatenate(assembled).extents.round(2))
        print('effective width',tm.util.concatenate(assembled[:3]).extents.round(2))
        assert len(placed)==(4 if f.name.startswith('02') else 5)
    return np.array([o.volume for o in placed])
if __name__=='__main__':
    for s in sorted(stls.glob('*.stl')):
        m=tm.load_mesh(s)
        print(s.name,testpiece(m))
    a=verify(out/'01_V3_面罩三色_H2C.3mf')
    b=verify(out/'03_面罩单色.3mf')
    c=verify(out/'00_试戴框和试装件.3mf')
    d=verify(out/'02_V3_背饰与分流三色_H2C.3mf')
    e=verify(out/'04_背饰与分流单色.3mf')
    assert np.allclose(d,e)
    assert np.allclose(a,b)
    assert len(c)==3 and abs(a[3]-c[2])<.001
    print('PASS')
