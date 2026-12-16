from export import *
if __name__=='__main__':
    a,b=parted()
    fulla=full()
    final=render(setup(fulla),1580,1500,yaw=29.5,elev=12,ctr=(10,-18,57),span=210,samples=88)
    final.resize((1185,1125),Image.Resampling.LANCZOS).save(out/'面罩装配预览.png')
    print('main',flush=True)
    def exploded(s):return cheek(s.translate((0,0,32)))
    exp=a+[(exploded(s),c) for s,c in b]+[(mirror(exploded(s)),c) for s,c in b]+[(spout(hose().translate((0,0,23))),pink),(spout(spiral().translate((0,0,62))),pink)]
    render(setup(exp),1100,1040,yaw=18,elev=-14,ctr=(5,-46,58),span=282,samples=45,ortho=True,bg=False).save(root/'exp.png')
    print('parts',flush=True)
    render(setup(fulla),1160,810,yaw=154,elev=2,ctr=(-4,0,44),span=211,samples=36,ortho=True,bg=False).save(root/'back.png')
    obj=trial()
    print('rear',flush=True)
    samples=[(obj.translate((0,0,-.72)),white),(gauge().translate((98,16,0)),white),(hose().translate((95,-18,5.95)),pink)]
    render(setup(samples),1210,780,yaw=6,elev=23,ctr=(19,0,17),span=220,samples=38,ortho=True,bg=False).save(root/'fit.png')
    print('fit',flush=True)
