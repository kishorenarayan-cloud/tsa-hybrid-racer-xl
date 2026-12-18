"""All axle loads pass into closed rails. The shell has no bearing or hinge duty."""
def chassis(s):
    c=s['v2']['chassis']
    x0,x1=c['rail_x']
    z0,z1=c['rail_z']
    y=c['rail_y']
    w=c['rail_width']/2
    t=c['wall']
    e=c['boolean_mm']
    bore=s['design_targets']['axle_seat_bore_mm']/2
    rails=[]
    for side in [-1,1]:
        a,b=side*y-w,side*y+w
        rail=box(x0,x1,a,b,z0,z1)
        # Closed bearing lands isolate the bores from the hollow rail chambers.
        left=x0+t
        for x,z in c['sleeve_stations']:
            r=c['boss_r']
            span=c['web_half_length']
            cut(rail,box(left,x-r,a+t,b-t,z0+t,z1-t))
            cut(rail,cyl(left+c['vent_from_left'],side*y,z0-e,c['drain_d']/2,t+2*e,'z'))
            left=x+r
            join(rail,cyl(x,a,z,r,b-a),
                 poly([(x-span,z0),(x+span,z0),(x+span,z1),
                       (x+r/2,z+r-t),(x-r/2,z+r-t),(x-span,z1)],a,b))
            cut(rail,cyl(x,a-e,z,bore,b-a+2*e))
        cut(rail,box(left,x1-t,a+t,b-t,z0+t,z1-t))
        cut(rail,cyl(left+c['vent_from_left'],side*y,z0-e,c['drain_d']/2,t+2*e,'z'))
        rails.append(rail)
    cx,cy,cz=c['battery_center']
    width=c['shelf_width']/2
    base=cz-c['bond_gap']
    a,b=c['tray_rail_x']
    frame=join(rails[0],box(a-width,a+width,-y,y,base-c['shelf_thickness'],base),rails[1])
    join(frame,box(b-width,b+width,-y,y,base-c['shelf_thickness'],base))
    extent=s['supplied_cad']['battery_holder']['lwh_mm'][0]/2+c['endi_gap']
    for side in [-1,1]:
        for pos in [a,b]:
            lo,hi=sorted([side*extent,side*(extent+c['keeper_w'])])
            join(frame,box(pos-width,pos+width,lo,hi,base-t,base+c['keeper_h']))
        for key in ['front_cross','rear_cross']:
            p,q,l,h=c[key]
            lo,hi=sorted([side*c['guide_notch_half'],side*c['cross_half']])
            join(frame,box(p,q,lo,hi,l,h))
    # Two flat diagonals prevent the front bay racking without a floor.
    u,v,width,height,low=c['brace']
    for sign in [-1,1]:
        dy=(y-t)*sign
        join(frame,plan([(u,-dy),(u+width,-dy),(v+width,dy),(v,dy)],low,low+height))
    return solid(frame,'backbone')
