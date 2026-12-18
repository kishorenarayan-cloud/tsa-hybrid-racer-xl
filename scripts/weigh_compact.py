"""Approximate static axle reactions from measured printed solid moments and assumed kit masses."""
from run_fusion_build import ROOT, SPEC, submit
from pathlib import Path
import json
import sys


def weigh(folder):
    s=json.loads(SPEC.read_text())
    live=json.loads((folder/'cloud.json').read_text())
    trial=json.loads((folder/'result.json').read_text())
    weights={k if ':' in k else k+':1':m for k,m in trial['printed_g'].items()}
    out=folder/'moments.json'
    code=(ROOT/'cad/cad_utils.py').read_text()+f'''
def run(_context: str):
    app=ac.Application.get()
    doc=next(v for v in app.documents if v.dataFile and digest(v.dataFile.id.encode())=={s["baseline"]["lineage_sha256"]!r})
    assert doc.dataFile.versionNumber=={live['version']} and not doc.isModified
    d=af.Design.cast(doc.products.itemByProductType("DesignProductType"))
    printed={list(weights)!r}
    x={{o.name:o.bRepBodies.item(0).physicalProperties.centerOfMass.x*10
       for o in d.rootComponent.occurrences if o.name in printed}}
    Path({str(out)!r}).write_text(json.dumps(x))
'''
    submit(code,folder)
    cx=json.loads(out.read_text())
    assert set(cx)==set(weights)
    m=s['v2']['core']['mass_g']
    rows={}
    for key,(p,q) in live['installed'].items():
        if key in cx:
            rows[key]=[weights[key],cx[key]]
            assert p[0]-.001<=cx[key]<=q[0]+.001
        else:
            matches=[v for k,v in m.items() if k.lower() in key.lower()]
            assert len(matches)==1
            rows[key]=[matches[0],(p[0]+q[0])/2]
    total=sum(g for g,_ in rows.values())
    (front,_),(rear,_)=s['v2']['chassis']['sleeve_stations']
    rear_pct=100*sum(g*(x-front) for g,x in rows.values())/(total*(rear-front))
    results=dict(grams=round(total,2),front_pct=round(100-rear_pct,2),rear_pct=round(rear_pct,2))
    print(results)
    results.update(assumptions='Flat. Solid PLA moments and kit mass estimates at envelope centers. No wires, hardware, adhesive or infill correction.',grams_x_mm=rows)
    (folder/'balance.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':weigh(Path(sys.argv[1]).resolve())
