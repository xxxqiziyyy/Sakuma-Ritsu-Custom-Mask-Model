from back import *
from render import parted
from check import check_intersections
import io
plate,parts=crest()
head,lid=parted()
def examine(label,s):
    m=mesh(s)
    stl=tm.load_mesh(io.BytesIO(m.export(file_type='stl')),file_type='stl')
    msg=[label,len(s.decompose()),s.genus(),round(s.volume(),2),'mesh',m.is_volume,'stl',stl.is_volume,stl.area_faces.min()]
    issues=check_intersections(stl,1e-9)
    print(*msg,'X',len(issues),flush=True)
    if len(issues):print(issues[:2])
    if len(s.decompose())>1:print('component volumes',[(round(q.volume(),5)) for q in s.decompose()][:15])
for label,obj in [('back',plate),('splitter',splitter()),('body',make_body()),('cap',cap()),('fit',trial()),('anchor',plug()),('side',plug(True))]:
    examine(label,obj)
for name,objects in [('badge',parts),('front',head),('circle',lid)]:
    for i,(s,c) in enumerate(objects):examine(name+str(i),s)
