"""Replace only the identified occurrences in the timeline of the main Wedge assembly."""
def compact_install(d,s,parts):
    root=d.rootComponent
    old=originals(d,s)
    h=s['v2']['hinge']
    config=s['compact']
    # Obtain document-local appearances before removing linked predecessors.
    targets={'Silver body':('Wedge - Side Left:1',None),'Reference Chassis':('Wedge - Chassis:1',None),
             'Reference Hinge Blue':('Wedge - Pivot Pin:1',None),
             'Dark glass':('Wedge - Side Left:1','Dark glass'),
             'Wheel arch graphite':('Wedge - Side Right:1','Wheel arch graphite')}
    colors={}
    for key,(n,face_name) in targets.items():
        ob=old[n].component.bRepBodies.item(0)
        ap=ob.appearance if not face_name else next(f.appearance for f in ob.faces if f.appearance.name==face_name)
        colors[key]=d.appearances.itemByName(key) or d.appearances.addByCopy(ap,'Compact '+key)
    # The rigid group and both original pitch constraints terminate at the outgoing parts.
    assert root.rigidGroups.item(0).occurrences.count==29
    assert root.rigidGroups.item(0).deleteMe()
    joints=list(root.asBuiltJoints)
    assert sorted(j.jointMotion.jointType for j in joints)==[0,1]
    for j in reversed(joints):assert j.deleteMe()
    for label in config['old_parts']:
        item=old[label+':1']
        assert item.isValid and item.component.name==label
        removal=root.features.removeFeatures.add(item)
        assert removal
    panel=old['Ray Catcher solar panel:1']
    assert panel.isValid and panel.bRepBodies.count==7
    tr=ac.Matrix3D.create()
    assert tr.setToRotation(-math.pi/2,vector(1,0,0),point(0,0,0))
    boxes=extent([transformed(tm.copy(b),tr) for b in panel.component.bRepBodies])
    p,q=boxes
    tr.translation=vector((h['panel_center_x']-(p[0]+q[0])/2)/10,
                           (h['panel_bottom']-p[1])/10,-(p[2]+q[2])/20)
    panel.transform2=tr
    panel.isLightBulbOn=True
    if d.snapshots.hasPendingSnapshot:d.snapshots.add()
    new={}
    for name,b in parts.items():
        o=add_part(d,name,[b])
        new[name]=o
    spine,carrier=new['Compact spine'],new['Open carrier']
    spine.isGrounded=True
    static=ac.ObjectCollection.create()
    for o in root.occurrences:
        if o!=panel and o!=carrier:static.add(o)
    root.rigidGroups.add(static,False).name='Installed chassis, guides, body and drive'
    sk=root.sketches.add(root.xYConstructionPlane)
    sk.name='Compact carrier pivot axis'
    pt=sk.sketchPoints.add(point(h['pivot_x'],h['pivot_z'],0))
    sk.isVisible=False
    ji=root.asBuiltJoints.createInput(spine,carrier,af.JointGeometry.createByPoint(pt))
    assert ji.setAsRevoluteJointMotion(af.JointDirections.ZAxisJointDirection)
    joint=root.asBuiltJoints.add(ji)
    joint.name='Roof lift after releasing tab'
    m=af.RevoluteJointMotion.cast(joint.jointMotion)
    m.rotationLimits.maximumValue=math.radians(h['hinge_limit_deg'])
    m.rotationLimits.minimumValue=0
    m.rotationLimits.isMinimumValueEnabled=True
    m.rotationLimits.isMaximumValueEnabled=True
    root.asBuiltJoints.add(root.asBuiltJoints.createInput(carrier,panel,None)).name='Four panel edge clips'
    for j in root.asBuiltJoints:j.isLightBulbOn=False
    root.isSketchFolderLightBulbOn=False
    root.isJointsFolderLightBulbOn=False
    for key,value,units in [('roofAxisX',h['pivot_x'],'mm'),('roofAxisHeight',h['pivot_z'],'mm'),
                            ('roofLift',h['hinge_limit_deg'],'deg'),('recoveryOffset',s['v2']['hitch']['offset'],'mm'),
                            ('captiveFit',h['clearance'],'mm'),('integralPin',h['pin_d'],'mm')]:
        if not d.userParameters.itemByName(key):
            d.userParameters.add(key,ac.ValueInput.createByString(str(value)+' '+units),units,
                                 'Compact revision. Regenerate the solid using the JSON spec to change this dimension.')
    assert d.computeAll()
    adsk.doEvents()
    assert root.occurrences.count==30,root.occurrences.count
    # Compute the timeline before painting faces so that downstream joints do not reset overrides.
    for name,o in new.items():
        body=o.component.bRepBodies.item(0)
        paint=colors['Reference Chassis' if name=='Compact spine' else
                     'Reference Hinge Blue' if name=='Motor slide' else 'Silver body']
        body.appearance=paint
        for face in body.faces:
            color=paint
            if name.endswith('skin'):
                lo,hi=mm_box(face.preciseBoundingBox if hasattr(face,'preciseBoundingBox') else face.boundingBox)
                if lo[0]>44.18 and hi[0]<158.52 and lo[1]>37.23 and hi[1]<48.22:
                    color=colors['Dark glass']
                elif max(abs(lo[2]),abs(hi[2]))>55.31:
                    color=colors['Wheel arch graphite']
            elif name=='Compact spine':
                p=face.pointOnFace
                if (p.x>21 and p.z<-2.8) or (p.y>6 and p.z>6.2):
                    color=colors['Reference Hinge Blue']
            if face.appearance.name!=color.name:face.appearance=color
    return joint
