"""Confirm the pinned live Wedge cloud head and match it to the measured, installed trial."""
from run_fusion_build import ROOT,SPEC,submit
from pathlib import Path
import json,sys


def verify(folder):
    s=json.loads(SPEC.read_text())
    spec=s['baseline']
    source=json.loads((folder/'result.json').read_text())
    assert 'saved' in source and source['status']=='passed'
    expected=s['compact']['checkpoint']+1
    out=folder/'cloud.json'
    script=(ROOT/'cad/cad_utils.py').read_text()+f'''
def run(_context: str):
    app=ac.Application.get()
    doc=next(v for v in app.documents if v.dataFile and digest(v.dataFile.id.encode())=={spec["lineage_sha256"]!r})
    d=af.Design.cast(doc.products.itemByProductType('DesignProductType'))
    f=doc.dataFile
    roof=next(o for o in d.rootComponent.occurrences if o.name.startswith('Ray Catcher'))
    fresh=app.data.findFileById(f.id)
    check=dict(name=f.name,version=f.versionNumber,cloud=fresh.latestVersionNumber,complete=fresh.isComplete,
        modified=doc.isModified,url=nullable(lambda:f.fusionWebURL),revolute=[j.name for j in d.rootComponent.asBuiltJoints if j.jointMotion.jointType==1],
        installed={{o.name:mm_box(o.preciseBoundingBox) for o in d.rootComponent.occurrences}},
        solids=sum(o.bRepBodies.count for o in d.rootComponent.allOccurrences),panel_visible=roof.isVisible,
        linked={{o.component.name:o.isReferencedComponent for o in d.rootComponent.occurrences if o.name.startswith('Wedge - ')}})
    Path({str(out)!r}).write_text(json.dumps(check,indent=2))
'''
    submit(script,folder)
    x=json.loads(out.read_text())
    print({k:v for k,v in x.items() if k!='installed'})
    assert x['name']==spec['name'] and x['version']==x['cloud']==expected and x['complete'] and not x['modified']
    assert x['panel_visible'] and x['revolute'] and x['solids']==source['solid_count']
    assert set(x['installed'])==set(source['installed'])
    for key,record in source['installed'].items():
        rows=[b['bounds_mm'] for b in record['bodies']]
        for i,fn in enumerate([min,max]):
            assert all(abs(a-fn(vals))<.002 for a,vals in zip(x['installed'][key][i],zip(*(p[i] for p in rows)))),key


if __name__=='__main__':verify(Path(sys.argv[1]).resolve())
