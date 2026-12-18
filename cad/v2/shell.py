"""One-piece snap skin. Coordinates are X along the rails, Y across, Z up."""


def shell(s):
    c = s['v2']['shell']
    t, half = c['wall'], c['half_width']
    tip, peak = tuple(c['tip']), tuple(c['peak'])
    x, z = tip
    xp, zp = peak
    bottom = c['fascia_bottom']
    low, high, lip = c['lamp']
    slope = (zp-z)/(xp-x)
    drop = t*(1+slope*slope)**0.5
    # One folded front profile maintains wall thickness normal to the windshield.
    span = half - t/2
    nose = poly([(x, bottom), (x, low), (x-lip, low+lip), (x-lip, high-lip),
                 (x, high), tip, peak, (xp, zp-drop),
                 (x+t, z+t*slope-drop), (x+t, bottom)], -span, span)
    a, b, w, d = c['windshield']
    opening = [(a, -w+d), (a+d, -w), (b, -w), (b, w), (a+d, w), (a, w-d)]
    cut(nose, plan(opening, bottom, zp+t))
    side = [tip, peak] + [tuple(p) for p in c['side_profile_tail']] + [(x, bottom)]
    ck = c['clips']
    for sign in (-1, 1):
        def across(inner, outer):
            return (inner, outer) if sign > 0 else (-outer, -inner)

        wall = poly(side, *across(half-t, half))
        for window in c['windows']:
            cut(wall, poly([tuple(p) for p in window], *across(half-2*t, half+t)))
        for center in ck['centers']:
            lo, hi = center-ck['width']/2, center+ck['width']/2
            top = ck['rest_z']
            # The unreinforced strip of skin below this rest is the spring.
            join(wall, box(lo, hi, *across(ck['rest_inner_y'], span),
                           top, top+ck['rest_thickness']))
            join(wall, box(lo, hi, *across(ck['shoulder_y'], span),
                           top-ck['shoulder_height'], top+t/2))
            y, height = ck['bead_center_yz']
            depth = ck['web_height']/2
            join(wall, box(lo, hi, *across(y, span), height-depth, height+depth))
            join(wall, cyl(lo, sign*y, height, ck['bead_radius'], hi-lo, 'x'))
        join(nose, wall)
    return {'Shell': nose}
