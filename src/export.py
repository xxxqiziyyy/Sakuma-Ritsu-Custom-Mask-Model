from render import *
import io,zipfile,uuid,json
from xml.sax.saxutils import escape
from pathlib import Path
root=Path(__file__).resolve().parent
out=root.parent/'面罩_M_V3'
out.mkdir(exist_ok=True)
stls=out/'STL'; stls.mkdir(exist_ok=True)
xhdr='<?xml version="1.0" encoding="UTF-8"?>\n'
hdr='<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
ver=' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
ident='1 0 0 0 1 0 0 0 1 '
mtype="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
rh='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
def uid():return str(uuid.uuid4())
def vec(a):return ' '.join('%.10g'%x for x in a)
def meta(k,v):
    return '    <metadata key="%s" value="%s"/>\n'%(k,escape(str(v)))
def geometry(s):
    m=mesh(s)
    return ('<mesh>\n<vertices>\n'+''.join('<vertex x="%.12g" y="%.12g" z="%.12g"/>\n'%tuple(v) for v in m.vertices)+'</vertices>\n<triangles>\n'+''.join('<triangle v1="%i" v2="%i" v3="%i"/>\n'%tuple(f) for f in m.faces)+'</triangles>\n</mesh>\n')
def prep(s):
    lo=np.array(s.bounding_box()[:3]);hi=np.array(s.bounding_box()[3:]);mid=(lo+hi)/2
    return mid,mid[2]-lo[2]
def fil(c):return [white,pink,dark].index(c)+1
def native(name,items,template='h2c-template.zip',colors=True,rear=False):
    tmplt=zipfile.ZipFile(root/template)
    z=zipfile.ZipFile(root/name,'w',zipfile.ZIP_DEFLATED,compresslevel=5)
    for filename in ['[Content_Types].xml','_rels/.rels','Metadata/slice_info.config']:
        z.writestr(filename,tmplt.read(filename))
    proj=json.loads(tmplt.read('Metadata/project_settings.config'))
    proj.update(flush_multiplier=['1','1'],flush_multiplier_fast=['1.2','1.2'])
    proj.update(enable_support='1',support_type='tree(auto)',support_on_build_plate_only='0',support_threshold_angle='32',brim_type='outer_only',brim_width='4',brim_object_gap='0.12',wall_loops='4',sparse_infill_density='12%',wipe_tower_x=['38'],wipe_tower_y=['235'],extruder_nozzle_count=['1','1'],extruder_nozzle_diameter=['0.2','0.2'],extruder_nozzle_volume_type=['Standard','Standard'])
    if colors:
        for k,v in proj.items():
            if isinstance(v,list) and len(v)==1 and (k.startswith('filament_') or k in ['default_filament_colour','first_x_layer_part_fan_speed','pressure_advance','ironing_fan_speed','enable_pressure_advance','overhang_threshold_participating_cooling','enable_overhang_bridge_fan','min_temperature_when_ec']):proj[k]=v*3
        proj.update(filament_colour=['#E9EBF3','#FB1478','#38172F'],filament_map=['1','2','2'],filament_map_2=['1','2','2'],filament_nozzle_map=['1','2','2'],flush_volumes_matrix=['0','280','280','400','0','280','550','400','0']*2,flush_volumes_vector=['140']*6)
    else:proj.update(filament_colour=['#E9EBF3'],flush_volumes_matrix=['0','0'],flush_volumes_vector=['140','140'])
    z.writestr('Metadata/project_settings.config',json.dumps(proj,ensure_ascii=False,indent=2))
    top=xhdr+hdr+' <metadata name="Application">BambuStudio-'+proj['version']+'</metadata>\n'+ver+'<metadata name="Title">Pulse M V3</metadata>\n<metadata name="Description">Cosplay prop | 20 mm side strap | 13 x 3 mm top slots | recessed emblem | 10 mm ID hose | millimeters</metadata>\n<resources>\n'
    if rear:
        top=top.replace('Pulse M V3','V3 Back crest and Y').replace('20 mm side strap | 13 x 3 mm top slots | recessed emblem | 10 mm ID hose','119.2 mm crest | 6 and 10 mm ID | 10 mm Y')
    build='<build p:UUID="'+uid()+'">\n'
    rels=xhdr+rh
    conf=xhdr+'<config>\n'
    plate=' <plate>\n'+meta('plater_id',1)+meta('plater_name','背饰 V3 · Y形分流' if rear else '面罩 M V3 · 10 mm')+meta('locked','false')+meta('filament_map_mode','Auto For Flush')+meta('thumbnail_file','Metadata/plate_1.png')
    assembled='<assemble>\n'
    for i,(title,whole,parts,xy,mat) in enumerate(items,1):
        if not colors:parts=[(whole,white)]
        objf='3D/Objects/object_%d.model'%i
        rels+=' <Relationship Target="/%s" Id="rel-%d" Type="%s"/>\n'%(objf,i,mtype)
        subfile=xhdr+hdr+ver+'<resources>\n'
        objid=i*10+5
        top+=' <object id="%d" p:UUID="%s" type="model"><components>\n'%(objid,uid())
        mid,h=prep(whole)
        conf+=' <object id="%d">\n'%objid+meta('name',title)+meta('extruder',fil(parts[0][1]))+' <metadata face_count="%d"/>\n'%sum(s.num_tri() for s,c in parts)
        for j,(piece,color) in enumerate(parts):
            pid=i*10+j
            cp,_=prep(piece)
            subfile+=' <object id="%d" p:UUID="%s" type="model">\n'%(pid,uid())+geometry(piece.translate(-cp))+'</object>\n'
            top+='  <component p:path="/%s" objectid="%d" p:UUID="%s" transform="%s"/>\n'%(objf,pid,uid(),ident+vec(cp-mid))
            matrix=np.eye(4);matrix[:3,3]=cp-mid
            conf+='   <part id="%d" subtype="normal_part" uuid="%s">\n'%(pid,uid())+meta('name',title+' · '+['白','玫红','深紫'][fil(color)-1])+meta('matrix',vec(matrix.ravel()))+meta('extruder',fil(color))+'    <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n   </part>\n'%piece.num_tri()
        subfile+='</resources><build/></model>'
        z.writestr(objf,subfile)
        top+=' </components></object>\n'
        instance=ident+vec([*xy,h])
        build+=' <item objectid="%d" p:UUID="%s" transform="%s" printable="1"/>\n'%(objid,uid(),instance)
        conf+=' </object>\n'
        plate+='  <model_instance>\n'+meta('object_id',objid)+meta('instance_id',0)+meta('identify_id',100+i)+'  </model_instance>\n'
        rot=mat[:3,:3]; pos=mat[:3,3]+rot@mid
        assembled+=' <assemble_item object_id="%d" instance_id="0" transform="%s" offset="0 0 0"/>\n'%(objid,vec([*rot.T.ravel(),*pos]))
    z.writestr('Metadata/model_settings.config',conf+plate+' </plate>\n'+assembled+'</assemble>\n</config>')
    z.writestr('3D/3dmodel.model',top+'</resources>\n'+build+'</build></model>')
    z.writestr('3D/_rels/3dmodel.model.rels',rels+'</Relationships>')
    for side,suffix in [(512,''),(128,'_small')]:
        buf=io.BytesIO()
        art=Image.open(root/('backcover.png' if rear else 'cover.png')).convert('RGBA')
        art.thumbnail((side,side),Image.Resampling.LANCZOS)
        square=Image.new('RGBA',(side,side))
        square.alpha_composite(art,((side-art.width)//2,(side-art.height)//2))
        art=square
        art.save(buf,format='PNG')
        z.writestr('Metadata/plate_1'+suffix+'.png',buf.getvalue())
    z.close()
def standard(name,items):
    with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('[Content_Types].xml',zipfile.ZipFile(root/'h2c-template.zip').read('[Content_Types].xml'))
        z.writestr('_rels/.rels',xhdr+rh+'<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="'+mtype+'"/></Relationships>')
        top=xhdr+hdr.split(' xmlns:BambuStudio')[0]+'>\n<resources>\n'
        build='<build>\n'
        for j,(title,obj,xy) in enumerate(items,1):
            mid,h=prep(obj)
            top+=' <object id="%d" name="%s" type="model">\n'%(j,title)+geometry(obj.translate(-mid))+'</object>\n'
            build+=' <item objectid="%d" transform="%s"/>\n'%(j,ident+vec([*xy,h]))
        z.writestr('3D/3dmodel.model',top+'</resources>\n'+build+'</build></model>')
def transform(axis,angle,offset):
    t=tm.transformations.rotation_matrix(np.deg2rad(angle),axis);t[:3,3]=offset;return t
def produce():
    a,b=parted()
    case=make_body();cup=cap();coil=spiral();nozzle=hose();rim=trial();test=gauge()
    x,y,z=pod_orig
    trans=(x+4.2*sin(np.deg2rad(pod_angle)),y,z+4.2*cos(np.deg2rad(pod_angle)))
    items=[('01 面罩主体 V3',case,a,(162,141),np.eye(4)),('02 左圆盘',cup,b,(142,244),transform([0,1,0],-pod_angle,[-trans[0],*trans[1:]])),('03 右圆盘',cup,b,(219,244),transform([0,1,0],pod_angle,trans)),('04 接头 10 mm',nozzle,[(nozzle,pink)],(276,174),transform([1,0,0],90,[0,-51,79])),('05 镂空螺旋',coil,[(coil,pink)],(276,117),transform([1,0,0],90,[0,-54.1,79]))]
    if not (root/'cover.png').exists():
        render(setup(full()),900,900,yaw=29,elev=12,ctr=(10,-18,57),span=210,samples=34,bg=False).save(root/'cover.png')
    native(out/'01_V3_面罩三色_H2C.3mf',items)
    if (root/'mono_template.3mf').exists(): native('mono.3mf',items,'mono_template.3mf',False)
    sample=[('贴脸试戴框',rim,(136,137)),('扁带和管径量规',test,(136,54)),('10 mm 接头',nozzle,(193,54))]
    standard(out/'00_试戴框和试装件.3mf',sample)
    single=[(title,whole,xy) for (title,whole,parts,_,mat),xy in zip(items,[(114,99),(79,198),(151,198),(216,128),(216,73)])]
    standard(out/'03_面罩单色.3mf',single)
    for name,obj in [('01_面罩主体_V3',case),('02_圆盘_打印两件',cup),('03_接头_内径10mm',nozzle),('04_镂空螺旋_V3',coil),('选配_接头_内径8mm',hose(8)),('选配_接头_内径12mm',hose(12)),('试戴_边框',rim),('试装_量规',test)]:
        ob=mesh(obj)
        ob.apply_translation([0,0,-ob.bounds[0,2]])
        ob.export(stls/(name+'.stl'))
    print('Exported',out)
def export_back():
    import back
    plate,colours=back.crest()
    main=back.plug()
    thin=back.plug(True)
    y=back.splitter()
    main_pose=transform([1,0,0],90,[0,-back.MAIN_DEPTH,back.MAIN_Z])
    thin_pose=transform([0,0,1],back.SIDE_ANGLE,[0,0,0]) @ transform([1,0,0],90,[0,-back.SIDE_DEPTH,back.SIDE_Z])
    y_pose=transform([1,0,0],0,[0,-213,0])
    items=[
        ('01 背部三辐圆盘',plate,colours,(153,143),np.eye(4)),
        ('02 主接头 10 mm',main,[(main,white)],(244,202),main_pose),
        ('03 侧接头 6 mm',thin,[(thin,white)],(278,202),thin_pose),
        ('04 白色分流件 10 mm',y,[(y,white)],(264,124),y_pose)
    ]
    native(out/'02_V3_背饰与分流三色_H2C.3mf',items,rear=True)
    standard(out/'04_背饰与分流单色.3mf',[(t,o,xy) for (t,o,parts,pos,mat),xy in zip(items,[(85,130),(183,181),(218,181),(195,107)])])
    for name,obj in [('05_背部圆盘',plate),('06_背饰主接头_10mm',main),('07_背饰侧接头_6mm',thin),('08_白色Y形一分二_10mm',y)]:
        m=mesh(obj)
        m.apply_translation([0,0,-m.bounds[0,2]])
        m.export(stls/(name+'.stl'))
if __name__=='__main__':
    produce()
    export_back()
