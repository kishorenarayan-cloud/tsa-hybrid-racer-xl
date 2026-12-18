"""Independent Fusion assembly. Read an immutable local v9 snapshot, never the active design."""
def orient(b,to_fusion=True):
    return turn(b,-90 if to_fusion else 90,axis=(1,0,0))


def around(b,source,target,angle,axis):
    return shift(turn(b,angle,source,axis),*(t-p for t,p in zip(target,source)))


def extent(rows):
    boxes=[bounds(b) for b in rows]
    return [[op(axis) for axis in zip(*(b[i] for b in boxes))] for i,op in enumerate((min,max))]


def kit(source,s):
    cfg=s['v2']
    c,h,k=cfg['chassis'],cfg['hinge'],cfg['controls']
    old=s['design_targets']
    groups={}
    refs={}
    original={}
    moved={}
    root=source.rootComponent
    assert root.allOccurrences.count==s['baseline']['occurrence_count']
    assert sum(o.bRepBodies.count for o in root.allOccurrences)==s['baseline']['solid_count']
    for o in root.allOccurrences:
        name=o.name.rsplit(':',1)[0]
        rows=list(o.bRepBodies)
        if name.startswith('Wedge - ') or name.startswith('Removable silicone'):
            for b in rows:
                if name.startswith('Wedge - '):
                    original[o.name]=[b.volume,b.physicalProperties.centerOfMass.x*10]
            continue
        refs[name]=rows
        old_rows=[orient(tm.copy(b),False) for b in rows]
        solids=old_rows
        if name.startswith('Ray Catcher'):
            axis=(old['pivot_axis_x_mm'],0,old['pivot_height_mm'])
            flat=[turn(b,-s['baseline']['tilted_rear_down_deg'],axis) for b in old_rows]
            l,u=extent(flat)
            solids=[shift(b,h['panel_center_x']-(l[0]+u[0])/2,-(u[1]+l[1])/2,
                          h['panel_bottom']-l[2]) for b in flat]
        elif name.startswith(('BH321','AA cell')):
            solids=[around(b,c['battery_old_center'],c['battery_center'],c['battery_turn_deg'],(0,0,1))
                    for b in old_rows]
        elif name.startswith('PBS110'):
            dx,dz,ny=k['button_shift_xyz_mm']
            solids=[shift(b,dx,-ny,dz) for b in old_rows]
        elif name.startswith('SPDT'):
            solids=[orient(around(tm.copy(b),k['selector_from_xyz_mm'],k['selector_to_xyz_mm'],
                                  k['selector_y_deg'],(0,1,0)),False) for b in rows]
        assert all(abs(a.volume-b.volume)*1000<s['tolerances']['volume_mm3']
                   for a,b in zip(rows,solids)),name
        assert name not in groups
        groups[name]=solids
        moved[name]=(extent(old_rows),extent(solids))
    return groups,refs,original,moved


def make_parts(s):
    frame=chassis(s)
    slide=motor_mount(s,frame)
    hitch(s,frame)
    guides(s,frame)
    join(frame,controls(s))
    h=hinge(s)
    before=frame.volume
    join(frame,h['deck'],*h['latch'])
    parts={'Backbone':solid(frame,'assembled frame'),'Solar tray':solid(h['tray'],'tray'),
           'Motor slide':slide,**shell(s)}
    return parts,h,frame.volume-before


def add_part(design,name,bodies,original=None):
    root=design.rootComponent
    occ=root.occurrences.addNewComponent(ac.Matrix3D.create())
    comp=occ.component
    comp.name=name
    base=comp.features.baseFeatures.add()
    base.name=name
    assert base.startEdit()
    try:
        for i,b in enumerate(bodies):
            body=comp.bRepBodies.add(orient(b),base)
    finally:
        base.finishEdit()
    available=list(comp.bRepBodies)
    assert len(available)==len(bodies)
    for i,b in enumerate(bodies):
        expected=mm_box(orient(b).preciseBoundingBox)
        body=min(available,key=lambda v:sum(abs(a-c) for q,r in zip(mm_box(v.preciseBoundingBox),expected) for a,c in zip(q,r)))
        available.remove(body)
        body.name=original[i].name if original else name
        if original:
            base_color=original[i].appearance
            if base_color:
                ap=design.appearances.itemByName(base_color.name)
                body.appearance=ap or design.appearances.addByCopy(base_color,base_color.name)
    return occ


def assemble(design,parts,groups,refs,s):
    root=design.rootComponent
    h=s['v2']['hinge']
    for name in ['pivot_x','pivot_z','pin_d','clearance','knuckle_width','knuckle_count','hinge_limit_deg']:
        unit='deg' if name.endswith('_deg') else ('' if name=='knuckle_count' else 'mm')
        design.userParameters.add(name,ac.ValueInput.createByString(str(h[name])+' '+unit),unit,
                                  'V2 reference. Edit the JSON and rebuild to change geometry.')
    occ={n:add_part(design,n,[b]) for n,b in parts.items()}
    for name,rows in groups.items():
        occ[name]=add_part(design,name,rows,refs[name])
    base,tray,panel=(occ[n] for n in ['Backbone','Solar tray','Ray Catcher solar panel'])
    base.isGrounded=True
    sk=root.sketches.add(root.xYConstructionPlane)
    sk.name='Rear pivot'
    p=sk.sketchPoints.add(point(h['pivot_x'],h['pivot_z'],0))
    sk.isVisible=False
    ji=root.asBuiltJoints.createInput(base,tray,af.JointGeometry.createByPoint(p))
    assert ji.setAsRevoluteJointMotion(af.JointDirections.ZAxisJointDirection)
    hinge_joint=root.asBuiltJoints.add(ji)
    hinge_joint.name='Rear lift, release side tab before opening'
    lim=af.RevoluteJointMotion.cast(hinge_joint.jointMotion).rotationLimits
    lim.maximumValue=math.radians(h['hinge_limit_deg'])
    lim.minimumValue=0
    lim.isMinimumValueEnabled=True
    lim.isMaximumValueEnabled=True
    root.asBuiltJoints.add(root.asBuiltJoints.createInput(tray,panel,None)).name='Releasable panel edge clips'
    fixed=ac.ObjectCollection.create()
    for item in occ.values():
        if item not in [tray,panel]:fixed.add(item)
    root.rigidGroups.add(fixed,False)
    root.isJointsFolderLightBulbOn=False
    root.isSketchFolderLightBulbOn=False
    for j in root.asBuiltJoints:j.isLightBulbOn=False
    assert design.computeAll()
    adsk.doEvents()
    return occ,hinge_joint


def appearance_v2(d,source,s):
    palette={}
    for item in ['Silver body','Light bar','Reference Chassis','Reference Hinge Blue','Wheel arch graphite']:
        ap=source.appearances.itemByName(item)
        if ap:
            palette[item]=d.appearances.itemByName(item) or d.appearances.addByCopy(ap,item)
    colors={'Shell':'Silver body','Solar tray':'Silver body','Backbone':'Reference Chassis',
            'Motor slide':'Reference Hinge Blue'}
    for o in d.rootComponent.allOccurrences:
        name=o.component.name
        if name not in colors:continue
        b=o.component.bRepBodies.item(0)
        if colors[name] in palette:b.appearance=palette[colors[name]]
        if name not in ('Shell','Backbone'):continue
        for face in b.faces:
            loc=face.pointOnFace
            x,z,y=loc.x*10,loc.y*10,-loc.z*10
            key=None
            if name=='Shell':
                if x<s['v2']['shell']['tip'][0]-0.01:key='Light bar'
                if z<s['v2']['shell']['fascia_bottom'] and x<0:key='Wheel arch graphite'
            if name=='Backbone':
                if x>s['v2']['hitch']['root_x'] and y>0 and z<=s['v2']['hitch']['z'][1]:
                    key='Reference Hinge Blue'
                if x<0 and y<-s['v2']['shell']['half_width'] and z>s['v2']['hinge']['panel_bottom']:
                    key='Reference Hinge Blue'
            if key in palette:face.appearance=palette[key]


def finish_v2(d,source,s,r,job,app,doc,out):
    cfg=s['v2']['core']
    h=s['v2']['hinge']
    root=d.rootComponent
    parts={o.component.name:o for o in root.allOccurrences}
    assert len(parts)==26 and root.asBuiltJoints.count==2
    for name,volume in job['expected'].items():
        assert abs(parts[name].bRepBodies.item(0).volume-volume)*1000<s['tolerances']['volume_mm3']
    appearance_v2(d,source,s)
    r['appearances']={n:parts[n].component.bRepBodies.item(0).appearance.name for n in job['expected']}
    joint=root.asBuiltJoints.item(0)
    motion=af.RevoluteJointMotion.cast(joint.jointMotion)
    lim=motion.rotationLimits
    lim.maximumValue=math.radians(h['hinge_limit_deg'])
    lim.minimumValue=0
    lim.isMinimumValueEnabled=True
    lim.isMaximumValueEnabled=True
    panel=parts['Ray Catcher solar panel']
    tray=parts['Solar tray']
    leaf=orient(tm.copy(tray.bRepBodies.item(0)),False)
    saved=mm_box(panel.preciseBoundingBox)
    axis=(h['pivot_x'],0,h['pivot_z'])
    errors={}
    for angle in (h['hinge_limit_deg']/2,h['hinge_limit_deg'],0):
        motion.rotationValue=math.radians(angle)
        adsk.doEvents()
        app.activeViewport.refresh()
        measured=mm_box(tray.preciseBoundingBox)
        expected=mm_box(orient(turn(leaf,angle,axis)).preciseBoundingBox)
        errors[angle]=max(abs(a-b) for p,q in zip(measured,expected) for a,b in zip(p,q))
        assert errors[angle]<s['tolerances']['bounds_mm'],(angle,measured,expected)
        if angle==h['hinge_limit_deg']:
            assert mm_box(panel.preciseBoundingBox)[1][1]>saved[1][1]
            folder=out/'open'
            folder.mkdir()
            info={'source':r['source']}
            capture(app,doc,folder,info,cfg['open_center'],cfg['open_frame_mm'])
            r['open_views']=info['views']
            r['checks']['open_interference']=static_check(d,[b for o in root.allOccurrences for b in o.bRepBodies])
    assert mm_box(panel.preciseBoundingBox)==saved
    r['checks']['joint']=dict(status='passed',bounds_error_mm=errors,range_deg=[0,h['hinge_limit_deg']])
    vp=app.activeViewport
    cam=vp.camera
    cam.cameraType=ac.CameraTypes.OrthographicCameraType
    cam.target=point(*cfg['assembly_center'])
    cam.eye=point(-276,288,500)
    cam.upVector=vector(0,1,0)
    cam.isSmoothTransition=False
    cam.viewExtents=cfg['frame_mm']/10
    vp.camera=cam
    vp.refresh()
