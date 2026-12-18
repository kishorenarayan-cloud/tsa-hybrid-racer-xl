"""Adjust the entire motor saddle longitudinally, using slots above fixed M2 holes."""
def motor_mount(s,frame):
    c=s['v2']['motor-mount']
    x,z=c['axis']
    e=c['side_gap']
    radius=s['design_targets']['motor_cradle_id_mm']/2
    outer=c['outer_r']
    xmin,xmax=c['base_x']
    ymin,ymax=c['base_y']
    low,high=c['base_z']
    join(frame,box(*c['mount_beam_x'],*c['mount_beam_y'],*c['mount_beam_z']))
    base=box(xmin,xmax,ymin,ymax,low,high)
    # Both saddles carry the motor can. Shaft, terminals and pinion remain exposed.
    w=c['ring_width']/2
    for center in [c['gear_side'],c['end_side']]:
        a,b=center-w,center+w
        ring=cyl(x,a,z,outer,b-a)
        cut(ring,box(x-outer-e,x+outer+e,a-e,b+e,c['cradle_top'],z+outer+e))
        cut(ring,cyl(x,a-e,z,radius,b-a+2*e))
        join(base,ring)
    for center in c['slot_y']:
        w=c['block_size']/2
        join(frame,box(*c['runner_x'],center-w,center+w,*c['runner_z']))
        for pos in c['slot_x']:
            cut(frame,cyl(pos,center,c['runner_z'][0]-e,c['bolt_d']/2,high-low+c['block_size'],'z'))
            half=c['slot_width']/2
            cut(base,box(pos+min(c['slide_x'])-half,pos+max(c['slide_x'])+half,
                         center-half,center+half,low-e,high+e))
    # Two vertical slots beside the can retain a replaceable tie around its waist.
    for sign in [-1,1]:
        center=x+sign*c['tie_offset']
        cut(base,box(center-c['tie_depth']/2,center+c['tie_depth']/2,-c['tie_width']/2,c['tie_width']/2,low-e,high+e))
    cut(base,box(x-outer-e,x+outer+e,ymin-e,ymax+e,z-outer-e,low))
    return solid(base,'motor slide')
