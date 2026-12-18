"""Print flat. Use one inline drag link and two identical, level axle stands."""


def fixtures(s):
    cfg = s['v2']['fixtures']
    d = cfg['drag_link']
    x = d['eye_spacing']/2
    r = d['outer_d']/2
    t = d['thickness']
    link = box(-x, x, -r, r, 0, t)
    for center, hole in [(-x, d['scale_hole_d']), (x, d['line_hole_d'])]:
        assert 0 < hole < 2*r
        join(link, cyl(center, 0, 0, r, t, 'z'))
        cut(link, cyl(center, 0, -t, hole/2, 3*t, 'z'))

    q = cfg['weigh_stand']
    tires = s['provisional']
    edges = [(s['design_targets'][axle+'_track_mm']/2,
              tires[axle+'_wheel']['overall_width_mm']/2) for axle in ('front', 'rear')]
    inner = min(c-w for c,w in edges) - q['wheel_margin']
    outer = max(c+w for c,w in edges) + q['wheel_margin']
    a = q['chock_x']
    b = a + q['chock_depth']
    h = q['beam_t']
    z = h + q['pad_rise']
    # The chocks catch rolling tires without supporting a centered wheel.
    radius = max(tires['front_wheel']['od_mm']/2,
                 tires['rear_wheel']['bare_od_mm']/2 + tires['rear_wheel']['radial_tread_mm'])
    assert 0 < inner < outer and 0 < a < radius
    assert q['chock_height'] < radius - math.sqrt(radius**2-a**2)
    stand = box(-b, b, -outer, outer, 0, h)
    for lo, hi in [(-outer, -inner), (inner, outer)]:
        join(stand, box(-b, b, lo, hi, h/2, z))
        for left, right in [(-b, -a), (a, b)]:
            join(stand, box(left, right, lo, hi, h, z+q['chock_height']))
    return {'Drag_link': solid(link, 'Drag link'), 'Weigh_stand': solid(stand, 'Weigh stand')}
