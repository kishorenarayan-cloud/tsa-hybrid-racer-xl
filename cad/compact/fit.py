"""Fabrication-space checks on a compact Wedge revision. X points rearward and Z up."""
def originals(d,s):
    root=d.rootComponent
    names={o.name:o for o in root.occurrences}
    assert len(names)==s['baseline']['occurrence_count']
    assert sum(o.bRepBodies.count for o in names.values())==s['baseline']['solid_count']
    assert root.asBuiltJoints.count==2 and root.rigidGroups.count==1
    assert set(o.component.name for o in names.values())>=set(s['compact']['old_parts'])
    assert all(n in names for n in ('Wedge - Guide Follower:1','Wedge - Guide Follower:2'))
    return names


def generate(d,s):
    old=originals(d,s)
    def old_part(key):
        return orient(tm.copy(old['Wedge - '+key+':1'].bRepBodies.item(0)),False)
    frame,slide=frame_and_slide(s,old_part('Chassis'))
    holder,coupon=cradle(s,frame)
    solids={'Compact spine':solid(frame,'frame'),'Open carrier':holder,'Motor slide':slide,
            'Left skin':compact_door(s,old_part('Side Left'),-1),
            'Right skin':compact_door(s,old_part('Side Right'),1)}
    return solids,coupon


def installed(d):
    return {o.name:[orient(tm.copy(b),False) for b in o.bRepBodies] for o in d.rootComponent.occurrences}


def flat_panel(rows,s):
    h=s['v2']['hinge']
    dx=h['panel_center_x']-s['design_targets']['pivot_axis_x_mm']
    dz=h['panel_bottom']-66.5
    p=(s['design_targets']['pivot_axis_x_mm'],0,s['design_targets']['pivot_height_mm'])
    return [shift(turn(b,-s['baseline']['tilted_rear_down_deg'],p),dx,0,dz) for b in rows]


def preview_set(d,s,parts):
    rows=installed(d)
    for name in s['compact']['old_parts']:del rows[name+':1']
    key='Ray Catcher solar panel:1'
    rows[key]=flat_panel(rows[key],s)
    rows.update({k+':1':[v] for k,v in parts.items()})
    return rows
