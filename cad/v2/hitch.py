def hitch(s,frame):
    c=s['v2']['hitch']
    y=c['offset']
    assert 30<=abs(y)<=40
    x=c['tip_x']
    a,b=y-c['width']/2,y+c['width']/2
    r=c['bevel']
    # Outside opening and inward return. Rear pull seats the loop in the closed bend.
    outer=plan([(c['root_x'],a),(x-r,a),(x,a+r),(x,b-r),(x-r,b),(c['root_x'],b)],*c['z'])
    h=c['lip']
    gap=c['throat']
    center=x-h-gap/2
    tool=cyl(center,y,c['z'][0]-r,gap/2,c['z'][1]-c['z'][0]+2*r,'z')
    join(tool,box(center-gap/2,center-gap/2+c['mouth'],y,b+r,c['z'][0]-r,c['z'][1]+r))
    return join(frame,cut(outer,tool))
