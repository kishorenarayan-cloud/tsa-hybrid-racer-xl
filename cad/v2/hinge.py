"""Opposing tapered pintles, paired stop sectors and a perimeter-only solar seat."""
def hinge(s, joint_only=False):
    h=s['v2']['hinge']
    x,z=h['pivot_x'],h['pivot_z']
    g,r,R=h['clearance'],h['pin_d']/2,h['barrel_r']
    n,w=h['knuckle_count'],h['knuckle_width']
    assert n>=3 and n%2 and h['tip_r']<r<R-g
    half=w/2
    gap=h['flange_gap']
    lip=h['flange_embed']
    reach=half+gap
    pitch=w+gap
    H=h['deck_h']
    top=h['deck_z']+H
    assert (n//2)*pitch+half<h['deck_half_w']
    # Each flange has a thick sector in the joint gap and a thin side at the barrel.
    def sector(low,high,lo,hi):
        count=math.ceil((high-low)/h['facet_deg'])
        angles=[math.radians(low+(high-low)*i/count) for i in range(count+1)]
        points=[(x,z)]+[(x-h['flange_outer_r']*math.cos(a),
                         z+h['flange_outer_r']*math.sin(a)) for a in angles]
        piece=poly(points,lo,hi)
        return cut(piece,cyl(x,lo-g,z,h['flange_inner_r'],hi-lo+2*g))
    def make_joint(y):
        ang=h['fixed_open_half_angle_deg']
        sweep=ang-h['hinge_limit_deg']
        moving=cyl(x,y-half,z,R,w)
        fixed=[]
        for sign in [-1,1]:
            def span(a,b):
                return sorted((y+sign*a,y+sign*b))
            a,b=span(reach,reach+w)
            bearing=cyl(x,a,z,R,w)
            join(bearing,box(x-R/2,x+R/2,a,b,top-lip,z))
            join(bearing,sector(ang,360-ang,*span(half+g,reach+lip)))
            join(moving,sector(-sweep,sweep,*span(half-lip,reach-g)))
            end=reach+h['pin_engagement']+r-h['tip_r']
            start=reach+h['pin_engagement']
            lo,hi=span(half-lip,start)
            axle=cyl(x,lo,z,r,hi-lo)
            lo,hi=span(start,end)
            radii=(r,h['tip_r']) if sign>0 else (h['tip_r'],r)
            join(axle,cone(x,lo,z,*radii,hi-lo))
            join(moving,axle)
            lo,hi=span(half,start+g)
            cut(bearing,cyl(x,lo,z,r+g,hi-lo))
            lo,hi=span(start+g,end+g)
            cut(bearing,cone(x,lo,z,radii[0]+g,radii[1]+g,hi-lo))
            fixed.append(bearing)
        return fixed,moving

    depth=h['deck_depth']/2
    def beam(width):
        return box(x-depth,x+depth,-width,width,top-H,top)
    deck=beam(h['deck_half_w'])
    for sign in (-1,1):
        y=sign*h['deck_y']
        join(deck,box(x-depth,x+depth,y-h['post_w']/2,y+h['post_w']/2,h['post_base_z'],top))
    if joint_only:
        assert n==3
        fixed,rotor=make_joint(0)
        join(deck,*fixed)
        base=beam(reach+w)
        join(base,*fixed)
        leaf=join(copy(rotor),box(x-h['coupon_length'],x,-half,half,z-h['coupon_pad_t']/2,z+h['coupon_pad_t']/2))
        return dict(deck=deck,rotor=rotor,coupon_base=base,coupon_leaf=leaf)
    panel=s['manufacturer_nominals']['solar_panel']
    L,W,_=panel['lwh_mm']
    left=h['panel_center_x']-L/2
    right=left+L
    rim=h['lip_w']
    gap_edge=h['edge_gap']
    margin=gap_edge+rim
    side=W/2+margin
    high=h['panel_bottom']
    bottom=high-h['frame_floor']
    rail=h['edge_depth']
    tray=box(left-margin,right+margin,-side,side,bottom,high)
    cut(tray,box(left+h['seat_w'],right-h['seat_w'],-side+rail,side-rail,bottom-g,high+g))
    for sign in (-1,1):
        a,b=sorted([sign*(side-rim),sign*side])
        join(tray,box(left-margin,right+margin,a,b,bottom,high+h['lip_h']))
    # Four cantilever hooks at the two short edges. Flex the front pair to remove the panel.
    throat=high+h['panel_cad_thickness']+g
    for x0,direction in ((left,-1),(right,1)):
        inner=x0+direction*gap_edge
        outer=x0+direction*margin
        tip=x0-direction*h['clip_overhang']
        for sign in (-1,1):
            center=sign*h['clip_y']
            arm=poly([(outer,bottom),(inner,bottom),(inner,throat),(tip,throat),
                      (outer,throat+h['clip_bevel'])],center-h['clip_w']/2,center+h['clip_w']/2)
            join(tray,arm)
    def neck(y):
        return box(right-h['seat_w'],x,y-half,y+half,z-r,high-g)
    for i in range(-(n//2-1),n//2,2):
        fixed,rotor=make_joint(i*pitch)
        for b in fixed:join(deck,b)
        join(tray,neck(i*pitch),rotor)
    # Coupon has the same bearings, conical tips, radial stops and webs as the assembly.
    fixed,rotor=make_joint(0)
    base=beam(reach+w)
    join(base,*fixed)
    leaf=join(rotor,box(x-h['coupon_length'],x,-half,half,z-h['coupon_pad_t']/2,z+h['coupon_pad_t']/2))
    feet=[]
    for sign in (-1,1):
        a,b=h['front_x']-h['front_w']/2,h['front_x']+h['front_w']/2
        y=h['deck_y']
        low=h['foot_z']
        def yz(near,far):
            return sorted([near*sign,far*sign])
        post=box(a,b,*yz(y-h['post_w']/2,y+h['post_w']/2),low,h['root_z'])
        outer=side+h['spring_free']+h['spring_t']
        join(post,box(a,b,*yz(y,outer),low,low+h['foot_h']))
        join(post,box(a,b,*yz(side-h['seat_post_w'],side),low,bottom-g))
        if sign<0:
            stop=high+h['lip_h']+g
            inner=outer-h['spring_t']
            join(post,box(a,b,*yz(inner,outer),low,stop+h['release_h']))
            join(post,endpoly([(-outer,stop),(-side+h['release_overhang'],stop),
                               (-inner,stop+h['clip_bevel']),(-outer,stop+h['clip_bevel'])],a,b))
            join(post,box(a,b,*yz(inner,outer+h['tab_projection']),stop+h['release_h']-rim,stop+h['release_h']))
        feet.append(post)
    return dict(deck=deck,tray=tray,coupon_base=base,coupon_leaf=leaf,latch=feet)
