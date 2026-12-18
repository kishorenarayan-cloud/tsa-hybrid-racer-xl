def guides(s,frame):
    c=s['v2']['guides']
    w=c['width']/2
    edge=w+c['wall']
    low=c['bottom']
    roof=low+c['height']
    throat=c['entry']/2
    assert edge>s['v2']['chassis']['guide_notch_half']>=w
    assert c['entry']>s['provisional']['guide_probe_od_mm']
    for a,b in c['depth']:
        # Cut the entry in the feet only. A full-width bridge ties the two rail halves.
        body=box(a,b,-edge,edge,roof,roof+c['crown'])
        for sign in (-1,1):
            tip=throat+sign*c['entry_offset']
            outline=[(edge,low),(edge,roof+c['crown']),(w,roof+c['crown']),
                     (w,low+c['funnel']+c['lip_height']),(tip,low+c['funnel']),
                     (tip+c['funnel'],low)]
            join(body,endpoly([(sign*y,z) for y,z in outline],a,b))
        join(frame,solid(body,'open guide'))
    return frame
