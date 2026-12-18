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
        else:
            rgb={'Shell':(184,190,197),'Backbone':(41,50,58),'Motor slide':(34,100,163),
                 'Solar tray':(151,162,172)}[name]
            ap=design.appearances.addByCopy(design.appearances.itemByName('V2 Backbone') or body.appearance,'V2 '+name)
            for prop in ap.appearanceProperties:
                if prop.objectType==ac.ColorProperty.classType() and 'color' in prop.id.lower():
                    prop.value=ac.Color.create(*rgb,255)
            body.appearance=ap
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
    lim.minimumValue=-math.radians(h['hinge_limit_deg'])
    lim.maximumValue=0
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
