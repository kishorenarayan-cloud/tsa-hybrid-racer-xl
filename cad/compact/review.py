"""Check installed Wedge geometry in fabrication coordinates, +Z up."""
def review_compact(s,r,d,doc,app,out,joint):
    rows=installed(d)
    cfg=s['compact']['review']
    h=s['v2']['hinge']
    checks=r['checks']
    def test(label,ok,**data):
        checks[label]=dict(status='passed' if ok else 'failed',**data)
    def gap(q,collection):
        return round(min(distance(q,b) for b in collection),5)
    axis=(h['pivot_x'],0,h['pivot_z'])
    moving=['Open carrier:1','Ray Catcher solar panel:1']
    tray,panel=[rows[k] for k in moving]
    base=[b for k,bs in rows.items() if k not in moving for b in bs]
    prints=[b for k,bs in rows.items() if k.startswith(('Wedge -','Left skin','Right skin','Motor slide','Compact spine')) for b in bs]
    frame=rows['Compact spine:1'][0]
    lo,hi=extent(panel)
    nom=s['manufacturer_nominals']['solar_panel']['lwh_mm']
    test('panel',max(abs(hi[i]-lo[i]-nom[i]) for i in (0,1))<.01 and
         abs(lo[2]-h['panel_bottom'])<.01 and abs(lo[1]+hi[1])<.01,
         installed=[lo,hi],pivot_fraction=(axis[0]-lo[0])/(hi[0]-lo[0]))
    button=cyl(*cfg['approach'],'x')
    lift=h['hinge_limit_deg']
    poses={}
    for angle in range(0,lift+1):
        raised=[turn(b,angle,axis) for b in tray+panel]
        # The flexible hook must be pulled out until the carrier is above it.
        others=base if angle>=4 or not angle else [b for b in base if b!=frame]
        if 0<angle<4:
            other=cut(copy(frame),box(90,96,-72,-63.8,58,70))
            others.append(other)
        vol=sum(common(a,b) for a in raised for b in others)
        p,q=extent(base+raised)
        poses[angle]=dict(overlap_mm3=round(vol,5),button_gap=gap(button,prints+raised),
                          size_mm=[round(v-u,4) for u,v in zip(p,q)])
    test('motion',all(t['overlap_mm3']<cfg['tolerance'] and t['button_gap']>0 and
         all(a<b for a,b in zip(t['size_mm'],s['national_limits']['vehicle_max_lwh_mm'])) for t in poses.values()),
         poses=poses,assumption='Pull catch outward through initial 3 degrees. 1 degree samples, not a flex simulation.')
    # Full rectangular AA paths, +Y cell first. No credit for spring compression.
    paths=[]
    for key in ['AA cell B:1','AA cell A:1']:
        p,q=extent(rows[key])
        lift_z=cfg['cell_lift']
        up=box(p[0],q[0],p[1],q[1],p[2],q[2]+lift_z)
        dx=cfg['cell_rearward']
        back=box(p[0],q[0]+dx,p[1],q[1],p[2]+lift_z,q[2]+lift_z)
        across=box(p[0]+dx,q[0]+dx,p[1],q[1]+cfg['cell_shift'],p[2]+lift_z,q[2]+lift_z)
        paths.extend([gap(up,prints+raised),gap(back,prints+raised),gap(across,prints+raised)])
    test('battery',min(paths)>0,up_back_right_mm=paths,scope='Both cell sweeps against prints and raised panel only. Check spring release and fingers by hand.')
    lever=gap(box(*cfg['lever']),prints)
    test('selector',lever>0,gap_mm=lever)
    # Full rotating tire and tooth tip cylinders (gears tested against prints, not one another).
    wheel={}
    for sign in [-1,1]:
        for x,z,radius,y in ((25,17.625,17.125,58.35),(185,20.1,20.1,54.45)):
            a,b=sides(sign,y,69.85)
            t=cyl(x,a,z,radius,b-a)
            wheel[str((sign,x))]=[gap(t,prints),gap(shift(t,0,-.2*sign,0),prints)]
    gears=[gap(cyl(x,cfg['gear_y'],z,radius,6.35),prints) for x,z,radius in cfg['gear_envelopes']]
    test('rotation',min(gears+[min(q) for q in wheel.values()])>0,wheel_nominal_and_inward_float_mm=wheel,gear_print_mm=gears)
    mount=s['v2']['motor-mount']
    tie=[]
    for shift_x in mount['slide_x']:
        for sign in (-1,1):
            x=mount['axis'][0]+sign*mount['tie_offset']+shift_x
            tie.append(gap(box(x-.5,x+.5,-1.25,1.25,16.6,19.8),[frame]))
    test('motor_strap',min(tie)>0,frame_gaps_mm=tie)
    a,b=-.02,.02
    for i in range(45):
        m=(a+b)/2
        if -160*math.sin(m)+2.475*math.cos(m)>20.1-17.125:a=m
        else:b=m
    ground=[turn(body,math.degrees(m),(185,0,20.1)) for body in base]
    xx,xe=cfg['wire_x']
    wire={ht:gap(cyl(xx,0,ht,s['provisional']['guide_probe_od_mm']/2,xe-xx,'x'),ground)
          for ht in [3,3.5,4,5,7.5,10,12.5,15]}
    test('wire',min(wire.values())>0,gaps_mm=wire,pitch_deg=math.degrees(m))
    x,y,z=cfg['tow_start_x'],s['v2']['hitch']['offset'],cfg['tow_start_z']
    radius=cfg['tow_r']/10
    length=s['national_limits']['challenge_2027']['tow_line_in']*25.4
    lead=tm.createCylinderOrCone(point(x,y,z),radius,point(x+math.sqrt(length**2-z*z),y,0),radius)
    free=gap(lead,base+panel+tray+raised)
    test('tow',free>0,gap_mm=free,offset=y,scope='Free line beyond lip, flat and raised. Knot, yaw and loaded contact require track tests.')
    motion=af.RevoluteJointMotion.cast(joint.jointMotion)
    try:
        motion.rotationValue=math.radians(lift)
        adsk.doEvents()
        moved=installed(d)
        err=max(abs(a-b) for p,q in zip(extent([b for k in moving for b in moved[k]]),extent(raised)) for a,b in zip(p,q))
        test('joint',err<cfg['tolerance'],max_error=err)
        info={'source':r['source']}
        (out/'open').mkdir()
        capture(app,doc,out/'open',info,cfg['open_center'],cfg['open_frame'])
        r['open_views']=info['views']
    finally:
        motion.rotationValue=0
        adsk.doEvents()
