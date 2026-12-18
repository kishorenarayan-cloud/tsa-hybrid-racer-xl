"""Compact Wedge. Trial on a local copy, then opt in to applying the same geometry on v11."""
from run_fusion_build import ROOT, SPEC, RELEASE, provenance, submit
from check_v2_mesh import audit
from pathlib import Path
import argparse, datetime, hashlib, json, shutil, sys, uuid


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--apply',type=Path,help='Path to the verified local trial folder')
    args=cli.parse_args()
    s=json.loads(SPEC.read_text())
    rel=json.loads(RELEASE.read_text())
    archive=RELEASE.parents[1]/'Wedge_XL_v9.f3d'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==s['v2']['core']['archive_sha256']
    out=ROOT/'renders'/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-compact-'+uuid.uuid4().hex[:6])
    out.mkdir()
    print(str(out),flush=True)
    sources=['cad_utils','inspect_wedge']+['v2/'+n for n in 'core hinge hitch motor assembly build'.split()]
    sources+=['compact/'+n for n in 'geometry fit install review run'.split()]
    code='\n'.join((ROOT/'cad'/(n+'.py')).read_text() for n in sources)
    key=hashlib.sha256((code+SPEC.read_text()).encode()).hexdigest()
    job=dict(folder=str(out),archive=str(archive),spec=s,original=rel['occurrences'],apply=bool(args.apply))
    if args.apply:
        prior=json.loads((args.apply/'result.json').read_text())
        assert prior['status']=='passed' and prior['workflow']==key and prior['mesh']
        job.update(volumes=prior['volumes_cm3'],trial=prior['installed'])
    code+='\ndef run(_context: str):\n    compact_run('+repr(job)+')\n'
    compile(code,'compact','exec')
    submit(code,out)
    r=json.loads((out/'fusion.json').read_text())
    r.update(git=provenance(),workflow=key)
    for group in ['views','open_views']:
        for v in r.get(group,{}).values():
            assert hashlib.sha256(Path(v['path']).read_bytes()).hexdigest()==v['sha256']
    if 'files' in r:
        for file in ['Guide_Follower.stl','Nose.stl']:shutil.copyfile(archive.parent/'print'/file,out/file)
        r['mesh']={k:audit(out/(k+'.stl'),f) for k,f in r['files'].items()}
        if any(t['status']!='passed' for t in r['mesh'].values()):r['status']='failed'
    (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r['status'],r['stage'],r.get('traceback',''),r.get('total_pla_g'))
    for name,v in {**r['checks'],**r.get('mesh',{})}.items():
        if v['status']!='passed':print(name,str(v)[:600])
    return int(r['status']!='passed')


if __name__=='__main__':sys.exit(main())
