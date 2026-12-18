"""Audit binary Fusion STLs and cross-check the printed load moment without a slicer."""
from collections import defaultdict
from pathlib import Path
from struct import unpack_from, iter_unpack
import json
import math
import sys


def audit(path,expected):
    data=path.read_bytes()
    n=unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n and n>0
    links=defaultdict(list)
    parent=list(range(n))
    def find(p):
        while parent[p]!=p:
            parent[p]=parent[parent[p]]
            p=parent[p]
        return p
    degenerate=0
    terms=[]
    contact=0
    for i,row in enumerate(iter_unpack('<12fH',data[84:])):
        a,b,c=row[3:6],row[6:9],row[9:12]
        assert all(math.isfinite(x) for x in row[:12])
        for u,v in [(a,b),(b,c),(c,a)]:
            links[min(u,v),max(u,v)].append((i,1 if u<v else -1))
        p,q,r=[u-v for u,v in zip(b,a)]
        x,y,z=[u-v for u,v in zip(c,a)]
        normal=(q*z-r*y,r*x-p*z,p*y-q*x)
        if math.hypot(*normal)<1e-12:degenerate+=1
        vol=sum(u*v for u,v in zip(normal,a))/6
        terms.append((vol,(a[0]+b[0]+c[0])*vol/4))
        if max(a[2],b[2],c[2])<0.01:contact+=abs(normal[2])/2
    edges=0
    for pair in links.values():
        if len(pair)!=2 or pair[0][1]==pair[1][1]:
            edges+=1
        else:
            u,v=find(pair[0][0]),find(pair[1][0])
            parent[max(u,v)]=min(u,v)
    volumes=defaultdict(float)
    for i,(dv,_) in enumerate(terms):volumes[find(i)]+=dv
    volume=sum(volumes.values())
    delta=abs(volume/(expected['volume_cm3']*1000)-1)
    ok=(len(volumes)==expected['solids'] and min(volumes.values())>0 and
        not edges and not degenerate and delta<0.005)
    return dict(status='passed' if ok else 'failed',faces=n,shells=len(volumes),
                invalid_edges=edges,degenerate=degenerate,volume_delta_pct=round(100*delta,5),
                bed_contact_mm2=round(contact,2),centroid_x_mm=sum(v for _,v in terms)/volume)


def main(folder):
    summary=json.loads((folder/'result.json').read_text())
    spec=json.loads((Path(__file__).resolve().parents[1]/'cad/specs/wedge_xl.json').read_text())
    data={name:audit(folder/(name+'.stl'),e) for name,e in summary['files'].items()}
    loads=[]
    centers={}
    for name,parts in [('Motor_slide',['Motor slide']),('Chassis_with_captive_tray',['Backbone','Solar tray']),
                       ('Shell',['Shell'])]:
        minimum=min(summary['installed'][n+':1']['bodies'][0]['bounds_mm'][0][0] for n in parts)
        x=minimum+data[name]['centroid_x_mm']
        mass=sum(summary['parts_cm3'][n] for n in parts)
        installed_x=sum(summary['parts_cm3'][n]*summary['print_centers_x'][n] for n in parts)/mass
        centers[name]=dict(mesh_mm=round(x,4),fusion_mm=round(installed_x,4))
        loads.append((mass*spec['v2']['core']['pla_g_cm3'],x))
    for n,occ in summary['installed'].items():
        if n.rsplit(':',1)[0] in summary['parts_cm3']:continue
        m,=[v for k,v in spec['v2']['core']['mass_g'].items() if k.lower() in n.lower()]
        rows=occ['bodies']
        loads.append((m,(min(b['bounds_mm'][0][0] for b in rows)+max(b['bounds_mm'][1][0] for b in rows))/2))
    (front,_),(rear,_)=spec['v2']['chassis']['sleeve_stations']
    rear_pct=100*sum(m*(x-front) for m,x in loads)/(rear-front)/sum(m for m,x in loads)
    ok=all(d['status']=='passed' for d in data.values()) and abs(rear_pct-summary['balance']['v2']['rear_pct'])<0.1
    report=dict(meshes=data,printed_center_x=centers,rear_pct=round(rear_pct,3),
                status='passed' if ok else 'failed',slicer='INCOMPLETE')
    (folder/'mesh.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
    return 0 if ok else 1


if __name__=='__main__':
    sys.exit(main(Path(sys.argv[1])))
