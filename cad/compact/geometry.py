"""Compact revision. Reuse the verified mount interfaces and the original follower sockets."""
import copy as python_copy


def compact_config(spec):
    s=python_copy.deepcopy(spec)
    for field in ('hinge','hitch'):
        s['v2'][field].update(s['compact'][field])
    return s


def sides(sign,lo,hi):
    return sorted([sign*lo,sign*hi])


def frame_and_slide(s,src):
    c=s['compact']['frame']
    f=copy(src)
    # Excise only the obsolete upright and motor webs. Retain all axle bosses and the two switch lands.
    cut(f,box(*c['tower_range'],-56,56,c['root_top'],70))
    a,b=c['old_saddle_range']
    r=c['motor_window_half']
    cut(f,box(a,b,-r,r,10,40))
    a,b,z0,z1=c['guide_boss']
    w=c['bridge_half']
    join(f,box(a,b,-w,w,z0,z1))
    x,r,depth=c['guide_bore']
    cut(f,cyl(x,0,z0-1,r,depth+1,'z'))
    w=c['hitch_blank_y']
    cut(f,box(c['hitch_blank_x'],230,-w,w,15,45))
    hitch(s,f)
    for sign in (-1,1):
        join(f,box(*c['motor_tie_x'],*sides(sign,*c['motor_tie_y']),*c['motor_tie_z']))
        # Underside reliefs leave both nose edges, the guide boss and the sloped bond face intact.
        u,v=c['front_pocket_x']
        def depth(x):
            return c['front_slope_intercept']+x*c['front_gradient']-c['front_min_roof']
        for limits in c['front_pocket_ranges']:
            cut(f,poly([(u,c['front_lower']),(v,c['front_lower']),(v,depth(v)),(u,depth(u))],
                       *sides(sign,*limits)))
        cut(f,poly([tuple(q) for q in c['hood_cut']],*sides(sign,46,55)))
    slide=motor_mount(s,f)
    return solid(f,'short frame'),slide


def compact_door(s,source,sign):
    c=s['compact']['frame']
    b=copy(source)
    if sign<0:
        join(b,box(*(v for pair in c['pin_hole_plug'] for v in pair)))
    # Reduce the inside only, keeping the old locating pads, flange and outer facets.
    for a,z in [(4,49),(61,110),(122,136),(157,211)]:
        cut(b,box(a,z,*sides(sign,53.4,53.7+c['side_lighten']),0,60))
    return solid(b,'door')


def cradle(s,frame):
    h=s['v2']['hinge']
    k=s['compact']['carrier']
    c=s['compact']['frame']
    cfg=hinge(s,joint_only=True)
    x=h['pivot_x']
    z=h['pivot_z']
    high=h['panel_bottom']
    R=k['rail_y']
    ww=k['rail_width']/2
    floor=high-k['rail_height']
    rim=high-k['cross_depth']
    w=k['width']/2
    half=s['manufacturer_nominals']['solar_panel']['lwh_mm'][1]/2
    inner=half+k['clip_gap']
    outer=inner+k['hook_t']
    clip_z=high+h['panel_cad_thickness']+k['clip_top_gap']
    front=k['x_front']
    # Two rails stand below the glass. Only four isolated pads support the unmodified panel.
    carrier=cfg['rotor']
    sx=k['stud_x']
    ws=k['stud_width']/2
    join(carrier,box(sx-ws,x,-h['knuckle_width']/2,h['knuckle_width']/2,z-1,z+1))
    join(carrier,box(sx-ws,sx+ws,-ww,ww,z-1,high-k['under_gap']))
    bridge=box(sx-ws,x+w,-ww,ww,rim,high-k['under_gap'])
    join(carrier,bridge)
    def spar(pos):
        bar=box(pos-w,pos+w,-outer,outer,rim,high-k['under_gap'])
        for sign in (-1,1):
            join(bar,box(pos-w,pos+w,*sides(sign,half-k['edge_pad'],outer),rim,high))
            finger=[(inner,high-k['under_gap']),(outer,high-k['under_gap']),
                    (outer,clip_z+k['hook_ramp']),(half-k['hook_lap'],clip_z),
                    (inner,clip_z)]
            join(bar,endpoly([(sign*y,z) for y,z in finger],pos-w,pos+w))
        return bar
    join(carrier,spar(x))
    join(frame,cfg['deck'])
    for sign in [-1,1]:
        join(carrier,box(front-w,x+w,*sides(sign,R-ww,R+ww),floor,high-k['under_gap']))
        # Triangular feet at both sides of each upright distribute bending load into the rail.
        r=c['hinge_base_radius']
        for direction in [-1,1]:
            top=x+direction*(h['deck_depth']/2)
            tri=[(top-direction,30),(top+direction*r,30),(top+direction*r,31),
                 (top,31+r),(top-direction,31+r)]
            join(frame,poly(tri,*sides(sign,h['deck_y']-c['hinge_web']/2,h['deck_y']+c['hinge_web']/2)))
    join(carrier,spar(front))
    # Front seats share the battery cross tie. One outward flex tab catches the rail.
    seat=h['front_x']
    lo,hi=seat-h['front_w']/2,seat+h['front_w']/2
    g=h['clearance']
    for sign in [-1,1]:
        join(frame,box(lo,hi,*sides(sign,R-ww,R+ww),26,floor-g))
        for direction in [-1,1]:
            y=R+direction*ww
            join(frame,endpoly([(sign*(y-direction),27),(sign*(y+direction*3),27),
                                (sign*(y+direction*3),28.5),(sign*(y-direction),32.5)],lo,hi))
    # The tab is on the selector side. It comes up beside the glass, not over its surface.
    # Its tip clears the edge when flexed. The other seat is plain.
    shoulder=k['seat_z']
    tip=outer+k['lateral_fit']
    arm=tip+h['spring_t']
    join(frame,box(lo,hi,-arm,-R,shoulder,shoulder+k['catch_w']))
    join(carrier,box(lo,hi,-outer,-R,floor,high-k['under_gap']))
    join(frame,box(lo,hi,-arm,-tip,shoulder,clip_z+h['release_h']))
    clip_z=high-k['under_gap']+g
    join(frame,endpoly([(-arm,clip_z),(-outer+k['hook_lap'],clip_z),
                       (-tip,clip_z+k['hook_ramp']),(-arm,clip_z+k['hook_ramp'])],lo,hi))
    join(frame,box(lo,hi,-arm-k['tip_overhang'],-tip,clip_z+h['release_h']-1,clip_z+h['release_h']))
    return solid(carrier,'open cradle'),cfg
