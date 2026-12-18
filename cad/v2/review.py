"""Installed checks and assumptions for the Wedge V2. Lengths mm, mass grams."""
def weigh(s,r,parts,original,moved,hardware):
    cfg=s['v2']['core']
    rho=cfg['pla_g_cm3']
    (front,_),(rear,_)=s['v2']['chassis']['sleeve_stations']
    splits={}
    for idx,k in enumerate(['v9','v2']):
        masses=[]
        for n,pair in moved.items():
            matches=[v for word,v in cfg['mass_g'].items() if word.lower() in n.lower()]
            assert len(matches)==1,(n,matches)
            masses.append((matches[0],sum(p[0] for p in pair[idx])/2))
        if idx==0:
            printed=[(v*rho,x) for v,x in original.values()]
        else:
            printed=[(b.volume*rho,r['print_centers_x'][n]) for n,b in parts.items()]
        masses+=printed
        weight=sum(m for m,x in masses)
        fraction=sum(m*(x-front) for m,x in masses)/weight/(rear-front)
        splits[k]=dict(grams=round(weight,2),printed_g=round(sum(m for m,x in printed),2),
                       rear_pct=round(100*fraction,2),front_pct=round(100*(1-fraction),2))
    r['balance']=splits
    r['solid_pla_g']={n:round(b.volume*rho,3) for n,b in parts.items()}
    r['old_prints_g']={n:round(a*rho,3) for n,(a,_) in original.items()}
    r['printed_usd']=round(splits['v2']['printed_g']*cfg['pla_usd_kg']/1000,2)
    r['warnings'].append('Solid PLA and assumed purchased masses at envelope centers. No fasteners, wires, glue, supports or infill correction.')
    # Compare against the same edge tray with simple fixed posts, no knuckles.
    h=s['v2']['hinge']
    post=h['deck_depth']*h['post_w']*(h['panel_bottom']-s['v2']['chassis']['rail_z'][1])*2/1000
    fixed_front=h['front_w']*h['seat_post_w']*(h['panel_bottom']-s['v2']['chassis']['rail_z'][1])*2/1000
    r['hinge_delta_g']=round(rho*(hardware+hinge_rotor_volume(s)-post-fixed_front),2)


def hinge_rotor_volume(s):
    h=s['v2']['hinge']
    # Conservative solid cylinder around the moving barrel and integral tips.
    return math.pi*h['flange_outer_r']**2*(h['knuckle_width']+2*(h['flange_gap']+
           h['pin_engagement']+h['pin_d']/2))/1000


def review_v2(s,r,parts,groups,h,original,moved,hardware):
    weigh(s,r,parts,original,moved,hardware)
    v=s['v2']
    lim=s['national_limits']['vehicle_max_lwh_mm']
    hinge_cfg=v['hinge']
    axis=(hinge_cfg['pivot_x'],0,hinge_cfg['pivot_z'])
    panel='Ray Catcher solar panel'
    static={n:[b] for n,b in parts.items() if n!='Solar tray'}
    static.update({n:bs for n,bs in groups.items() if n!=panel})
    fixed=[b for rows in static.values() for b in rows]
    mobile=[parts['Solar tray']]+groups[panel]
    fixed_lo,fixed_hi=extent(fixed)
    poses={}
    for a in v['core']['poses_deg']:
        moved_parts=[turn(b,a,axis) for b in mobile]
        lo,hi=extent(moved_parts)
        size=[round(max(j,b)-min(i,c),4) for i,j,c,b in zip(fixed_lo,fixed_hi,lo,hi)]
        pairs={}
        if a!=0:
            for name,rows in static.items():
                intrusion=sum(common(b,ob) for b in moved_parts for ob in rows)
                if intrusion>v['core']['test']['overlap_mm3']:pairs[name]=round(intrusion,5)
        poses[str(a)]={'size_lwh_mm':size,'below_track_mm':max(0,-lo[2]),
                       'interference_mm3':pairs,'within_limits':all(m<=n for m,n in zip(size,lim))}
    r['poses']=poses
    assert all(p['within_limits'] for p in poses.values()),poses
    checks=r['checks']
    checks['three_envelopes']=dict(status='passed')
    checks['travel']=dict(status='failed' if poses['30']['interference_mm3'] else 'passed',
                          negative_blocked=bool(poses['-30']['interference_mm3'] or poses['-30']['below_track_mm']),
                          negative_limit_deg=0,reason='Flat seat. Release the front tab to lift.')
    # The farthest point of the moving envelope bounds every intermediate rotation.
    lo,hi=extent(mobile)
    R=max(math.hypot(x-axis[0],z-axis[2]) for x in (lo[0],hi[0]) for z in (lo[2],hi[2]))
    angle=math.radians(hinge_cfg['hinge_limit_deg'])
    dz=max(abs(z-axis[2]) for z in (lo[2],hi[2]))
    x_end=max(fixed_hi[0],hi[0]+dz)
    span=R*math.sin(angle)+dz
    conservative=[x_end-min(fixed_lo[0],axis[0]-R),max(fixed_hi[1],hi[1])-min(fixed_lo[1],lo[1]),
                  max(fixed_hi[2],axis[2]+span)-min(fixed_lo[2],axis[2]-span)]
    assert all(n<=m for n,m in zip(conservative,lim)),conservative
    checks['continuous_envelope']=dict(status='passed',upper_lwh_mm=conservative)
    frame=parts['Backbone']
    spec=s['provisional']
    line_gaps={}
    for z in spec['guide_probe_heights_mm']:
        wire=cyl(fixed_lo[0],0,z,spec['guide_probe_od_mm']/2,fixed_hi[0]-fixed_lo[0],'x')
        line_gaps[z]=round(min(distance(wire,b) for b in fixed if
                          bounds(b)[0][1]<=0<=bounds(b)[1][1]),5)
    checks['wire']=dict(status='passed' if min(line_gaps.values())>0 else 'failed',gaps_mm=line_gaps)
    clearances={}
    for name,rows in groups.items():
        if any(k in name for k in ('Wheel','tread','gear','pinion','Mabuchi','nylon sleeve','Axle')):
            clearances[name]=round(min(distance(b,p) for b in rows for p in
                              [frame,parts['Shell'],parts['Motor slide']]),4)
    r['running_gaps_mm']=clearances
    checks['service']=dict(status='incomplete',reason='Need physical latch, lead slack, full switch stroke, loaded towing and cell extraction.')


def service_v2(s,r,parts,groups,out,app,doc,joint):
    v=s['v2']
    cfg=v['core']['test']
    h=v['hinge']
    axis=(h['pivot_x'],0,h['pivot_z'])
    tray=parts['Solar tray']
    panel=groups['Ray Catcher solar panel']
    frame=parts['Backbone']
    checks=r['checks']
    # Sweep the released mechanism. The only elastic part is the front hook.
    # Only sample above the vertical latch tab once the tab has been deflected.
    samples={}
    step=cfg['opening_step_deg']
    for i in range(1,round(h['hinge_limit_deg']/step)+1):
        angle=i*step
        raised=turn(tray,angle,axis)
        samples[angle]=round(common(raised,frame)+common(raised,parts['Shell']),5)
    checks['lift_after_release']=dict(status='passed' if not any(samples.values()) else 'failed',
        tray_frame_shell_overlap_mm3=samples,
        exclusion='First step requires manual tab flex. Verify elastic travel on the print.')
    open_tray=[turn(b,h['hinge_limit_deg'],axis) for b in [tray]+panel]
    # Exact swept prism of each cell bounding box is conservative through an open exit.
    removal={}
    for name,rows in groups.items():
        if not name.startswith('AA cell'):continue
        lo,hi=extent(rows)
        pr=box(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]+cfg['cell_lift'])
        exit_pr=box(lo[0],hi[0],lo[1]-cfg['cell_shift'],hi[1],
                    lo[2]+cfg['cell_lift'],hi[2]+cfg['cell_lift'])
        removal[name]=round(min(distance(a,b) for a in [pr,exit_pr] for b in
                            [frame,parts['Shell'],parts['Motor slide']]+open_tray),4)
    checks['battery_opening']=dict(status='passed' if min(removal.values())>0 else 'failed',
        gaps_mm=removal,scope='Printed parts and opened roof. Holder spring and lead travel require a bench test.')
    # Horizontal hand approaches, deliberately stopping at the actuator contact face.
    controls={}
    for name,target in [('PBS110 Start Button','button_yz'),('SPDT SS12F15','selector_probe_yz')]:
        x=extent(groups[name])[1][0]
        probe=cyl(x,*cfg[target],s['design_targets']['button_access_probe_od_mm']/2,cfg['cable_probe_length'],'x')
        controls[name]=round(min(distance(probe,b) for b in [frame,tray,parts['Shell']]+panel),4)
    checks['rear_probes']=dict(status='passed' if min(controls.values())>0 else 'failed',gaps_mm=controls)
    x,y,z=cfg['tow_origin']
    y=v['hitch']['offset']
    length=s['national_limits']['challenge_2027']['tow_line_in']*25.4
    dz=cfg['tow_target_height']-z
    end=point(x+math.sqrt(length**2-dz**2),y,z+dz)
    probe=tm.createCylinderOrCone(point(x,y,z),cfg['tow_r']/10,end,cfg['tow_r']/10)
    # Only the knot/loop is allowed to contact the hook at the first few mm.
    free=cut(probe,box(x-1,v['hitch']['tip_x']+cfg['tow_r'],y-2,y+2,z-2,z+2))
    checks['tow_exit']=dict(status='passed' if distance(free,frame)>0 else 'failed',
      straight_free_span_mm=round(distance(free,frame),4),
      nominal_weight_to_line_lateral_gap_mm=abs(y)-cfg['weight_assumed_radius']-s['provisional']['guide_probe_od_mm']/2,
      scope='Straight exit after the hook only. Loop retention, yaw, swing and continuous track contact unverified.')
    # Demonstrate motion using the actual assembly joint. Return to the seated position for export.
    motion=af.RevoluteJointMotion.cast(joint.jointMotion)
    design=af.Design.cast(doc.products.itemByProductType('DesignProductType'))
    roof=next(o for o in design.rootComponent.allOccurrences if o.component.name=='Solar tray')
    try:
        motion.rotationValue=-math.radians(h['hinge_limit_deg'])
        adsk.doEvents()
        measured=mm_box(roof.preciseBoundingBox)
        expected=mm_box(orient(open_tray[0]).preciseBoundingBox)
        err=max(abs(a-b) for p,q in zip(measured,expected) for a,b in zip(p,q))
        checks['joint']=dict(status='passed' if err<s['tolerances']['bounds_mm'] else 'failed',bounds_delta_mm=err)
        if err<s['tolerances']['bounds_mm']:
            folder=out/'open'
            folder.mkdir()
            info={'source':r['source']}
            capture(app,doc,folder,info,v['core']['open_center'],v['core']['open_frame_mm'])
            r['open_views']=info['views']
    finally:
        motion.rotationValue=0
        adsk.doEvents()
