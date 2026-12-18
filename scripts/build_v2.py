"""One Fusion call per independent V2 build. No active-document targeting."""
from pathlib import Path
import argparse
import datetime as dt
import hashlib
import json
import sys
import traceback
import uuid

from run_fusion_build import ROOT, SPEC, provenance, submit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish',action='store_true',help='Save a new standalone Fusion design after validation')
    parser.add_argument('--reopen',type=Path,help='Validate and finish a generated V2 copy without rebuilding the solids')
    args=parser.parse_args()
    run_id=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-v2-'+uuid.uuid4().hex[:6]
    out=ROOT/'renders'/run_id
    out.mkdir(parents=True)
    archive=ROOT/'output/wedge_v9/Wedge_XL_v9.f3d'
    report={'status':'error','git':provenance(),'folder':str(out)}
    try:
        s=json.loads(SPEC.read_text())
        assert hashlib.sha256(archive.read_bytes()).hexdigest()==s['v2']['core']['archive_sha256']
        modules=['core','hinge','chassis','motor','hitch','guides','shell','controls','fixtures','assembly','review','build']
        code=(ROOT/'cad/cad_utils.py').read_text()+'\n'
        code+='\n'.join((ROOT/'cad/v2'/f'{m}.py').read_text() for m in modules)
        job=dict(spec=s, folder=str(out), archive=str(archive), run_id=run_id,
                 publish=args.publish, reopen=str(args.reopen.resolve()) if args.reopen else None)
        if args.reopen:
            source=args.reopen.resolve()
            previous=json.loads((source.parent/'result.json').read_text())
            assert source.name=='Wedge_XL_V2.f3d' and previous['source']['hardware_archive']==s['v2']['core']['archive_sha256']
            assert previous['checks']['static_interference']['status']=='passed'
            assert all(value['status']!='failed' for k,value in previous['checks'].items() if k!='joint')
            assert json.loads((source.parent/'mesh.json').read_text())['status']=='passed'
            job.update(expected=previous['parts_cm3'],prior=previous['git'],origin_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        if args.publish:
            assert args.reopen
            release=json.loads((ROOT/'output/wedge_v9/checks/cloud_reopened.json').read_text())
            job['lineage']=release['assembly']['id']
        code+='\ndef run(_context: str):\n    build_v2('+repr(job)+')\n'
        compile(code,'v2','exec')
        submit(code,out)
        report.update(json.loads((out/'fusion.json').read_text()))
        for name,view in report.get('views',{}).items():
            assert hashlib.sha256((out/(name+'.png')).read_bytes()).hexdigest()==view['sha256']
    except Exception:
        report.update(status='error',traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    if report.get('traceback'):print(report['traceback'],file=sys.stderr)
    print(json.dumps(report))
    return {'passed':0,'failed':1,'error':2}[report['status']]


if __name__=='__main__':
    sys.exit(main())
