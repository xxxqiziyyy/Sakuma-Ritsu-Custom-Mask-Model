from export import *
def cross(s):
    lo=s.bounding_box()[2];hi=s.bounding_box()[5]
    h=np.arange(lo+.05,hi,.1)
    v=np.array([s.slice(z).area() for z in h])
    assert v.min()>0
    print('height %5.2f n %i: minimum %5.2f 1st %6.1f volume delta %6.4f%%'%(hi-lo,len(h),v.min(),v[0],100*(v.sum()*.1/s.volume()-1)))
def fit():
    head=make_body()
    for obj in (head,cap(),hose(),spiral(),trial(),gauge(),hose(8),hose(12)):cross(obj)
    for n in (8,10,12):
        for p in [spout(hose(n)), spout(spiral().translate((0,0,3.1))),pod_place(cap()),mirror(pod_place(cap()))]:
            assert (head^p).volume()<.0001
        assert (hose(n)^spiral().translate((0,0,3.1))).volume()<1.e-6
    # physical clearances at both complete slots in trial and full shell
    for test in (head,trial()):
        for strap in [orient_tab(extr(box(5.35,26.05,17.35,28.05),-8,8)),orient_tab(extr(box(6.,-11,8.,9.),-9,9))]:
            for side in [strap,mirror(strap)]: assert (test^side).volume()<1e-5
    g=gauge()
    assert (g^extr(box(-19.25,14.25,.75,16.25),-2,10)).volume()<1e-5
    assert (g^extr(box(7.5,14,19.5,16),-2,10)).volume()<1e-5
    # scan the uninterrupted dome from inside the front wall
    depth=[]
    for x in np.arange(-18,18.3,.75):
        for y in np.arange(-2,30.3,.75):
            q=head.ray_cast((x,y,68),(x,y,105))
            assert len(q)==2,(x,y,len(q))
            depth.append(q[1].position[2]-q[0].position[2])
    print('solid dome samples',len(depth),'depth range',min(depth),max(depth))
    assert min(depth)>1.4
    import back
    for piece in [back.crest()[0],back.splitter(),back.plug(),back.plug(True)]:
        cross(piece)
    for a,d in back.PORTS:
        channel=back.junction_axis(cylinder(3.17,0,d+19,72),a)
        assert (channel ^ back.splitter()).volume()<1.e-5
        sleeve=back.junction_axis(lathe([(5.25,.1),(8,.1),(8,38),(5.25,38)]),a,d)
        assert (sleeve ^ back.splitter()).volume()<1.e-5
    assert back.splitter().genus()==2
    for stem,colour in back.assembly()[-2:]:
        assert (stem ^ back.crest()[0]).volume()<1.e-5
    assert head.genus()==25
    assert spiral().genus()==2
    assert trial().genus()==5
    # diameters for hose coupler, contact faces and tube in the ornament
    assert (cylinder(8.4,0,51)^spiral()).volume()<1e-6
    print('Fit OK')
if __name__=='__main__':fit()
