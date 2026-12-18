"""Rear control beam. Both terminal groups face forward, with space below for leads."""


def controls(s):
    c = s['v2']['controls']
    xb, xe = c['deck_x']
    zl, zh = c['deck_z']
    deck = box(xb, xe, *c['deck_y'], zl, zh)
    move = c['button_shift_xyz_mm']
    by = c['button_axis_yz_before_shift'][0] - move[2]
    bz = c['button_axis_yz_before_shift'][1] + move[1]
    sx, sz, neg_sy = c['selector_to_xyz_mm']
    sy = -neg_sy
    eps = c['boolean_overlap']
    for y in (by, sy):
        w = c['strut_width'] / 2
        join(deck, poly([tuple(p) for p in c['strut_xz']], y-w, y+w))

    # The two open saddles straddle the switch flange. Leave the barrel top unobstructed.
    x0 = c['saddle_start_x_before_shift'] + move[0]
    for key, x in [('saddle', x0), ('lip', x0+c['lip_offset'])]:
        ro, ri, length, top = c[key]
        ring = cyl(x, by, bz, ro, length, 'x')
        cut(ring, cyl(x-eps, by, bz, ri, length+2*eps, 'x'),
            box(x-eps, x+length+eps, by-ro-eps, by+ro+eps, bz+top, bz+ro+eps))
        a = c['root_half_width']
        # Start below the deck top and extend up into the barrel seat only.
        foot = box(x, x+length, by-a, by+a, zh-eps, bz-ro+c['root_height'])
        join(foot, ring)
        join(deck, foot)

    # Use the flat on the selector body for adhesive. Its travel and lugs stay clear.
    half = c['selector_shelf_half_width']
    h = s['supplied_cad']['selector']['installed_xyz_size_mm'][1]
    shelf_top = sz - h/2 - c['selector_bond_gap']
    left, right = c['selector_shelf_x']
    join(deck, box(sx+left, sx+right, sy-half, sy+half, zh-eps, shelf_top))
    _control_legends(deck, c)
    return deck


def _control_legends(deck, c):
    # Rear-facing paint recesses on a 4-by-6 stroke grid.
    left, right = (0,1,0,6), (3,4,0,6)
    top, base = (0,4,5,6), (0,4,0,1)
    bars = {
        'G': [left, top, base, (3,4,0,3.5), (2,4,2.5,3.5)],
        'O': [left, top, base, right],
        'B': [left, (0,3.5,5,6), (0,3.5,0,1), (0,3.5,2.5,3.5),
              (3,4,0.5,3), (3,4,3,5.5)],
        'S': [top, base, (0,1,2.5,6), (3,4,0,3.5), (0,4,2.5,3.5)]
    }
    u = c['legend_unit']
    z = sum(c['deck_z'])/2 - 3*u
    face = c['deck_x'][1]
    for label, y in c['legend_y'].items():
        for a, b, low, high in bars[label]:
            cut(deck, box(face-c['legend_depth'], face+c['boolean_overlap'],
                          y+a*u, y+b*u, z+low*u, z+high*u))
