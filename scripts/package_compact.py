"""Package a matched trial and saved version locally. No CAD is submitted to Git."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
from run_fusion_build import ROOT


def package(trial,live,version):
    def read(folder):
        record=json.loads((folder/'result.json').read_text())
        assert record['status']=='passed'
        return record
    a=read(trial)
    r=read(live)
    cloud=json.loads((live/'cloud.json').read_text())
    assert cloud['complete'] and cloud['version']==cloud['cloud']==version and not cloud['modified']
    assert a['workflow']==r['workflow'] and r['source']['version']+1==version
    assert 'saved' in r and a['mesh'] and all(x['status']=='passed' for x in a['mesh'].values())
    dest=ROOT/'output'/('Wedge_XL_v'+str(version))
    dest.mkdir(parents=True,exist_ok=True)
    for name in ('print','views','checks'):(dest/name).mkdir(exist_ok=True)
    for n in a['mesh']:shutil.copyfile(trial/(n+'.stl'),dest/'print'/(n+'.stl'))
    shutil.copyfile(trial/'Wedge_XL_compact.f3d',dest/'Wedge_XL_compact.f3d')
    shutil.copyfile(ROOT/'cad/compact/PRINT.md',dest/'README.md')
    for folder,prefix in [(live,''),(live/'open','raised-'),(trial/'inside','panel-hidden-')]:
        for name in ('iso','top','front','side'):
            shutil.copyfile(folder/(name+'.png'),dest/'views'/(prefix+name+'.png'))
    clean={k:r[k] for k in ['git','occurrence_count','solid_count','workflow','bounds_mm','checks',
                            'warnings','printed_g','old_pla_g','total_pla_g','finishes']}
    clean.update(balance=json.loads((live/'balance.json').read_text()),assembly=r['source']['name'],version=version,original=r['source']['version'],
                 files=a['files'],mesh=a['mesh'],mass_basis='solid PLA, 1.24 g/cm3, no hardware',
                 archive='Portable Fusion trial with internalized references. Cloud assembly retains linked nose and guides.',
                 review='Closed and open views from assembly. Panel-hidden views from geometrically matched trial.')
    clean['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.rglob('*')
                     if p.suffix in ('.f3d','.stl','.png')}
    (dest/'checks/verification.json').write_text(json.dumps(clean,indent=2)+'\n')
    (ROOT/'cad/baselines/wedge_compact.json').write_text(json.dumps(clean,indent=2)+'\n')
    print(shutil.make_archive(str(dest),'zip',dest.parent,dest.name))


if __name__=='__main__':package(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
