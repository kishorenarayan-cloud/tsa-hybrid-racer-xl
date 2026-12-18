"""Use a portable trial first. Apply only validated geometry to the pinned clean cloud head."""
def compact_run(job):
    app=ac.Application.get()
    initial=app.activeDocument
    owned=[]
    s=compact_config(job['spec'])
    base=s['baseline']
    cfg=s['compact']['review']
    live=job['apply']
    out=Path(job['folder'])
    r=dict(status='error',checks={},warnings=[],source=dict(name=base['name'],version=None))
    def stage(label):
        r['stage']=label
        (out/'fusion.json').write_text(json.dumps(r,indent=2))
    try:
        stage('acquire')
        if live:
            require_clean(app,base)
            doc=next(v for v in app.documents if v.dataFile and identity(v.dataFile)==base['lineage_sha256'])
            doc.activate()
            d=af.Design.cast(doc.products.itemByProductType('DesignProductType'))
            f=doc.dataFile
            assert f.isComplete and not doc.isModified
            r['source']=snap=snapshot(doc)
            assert snap['name']==base['name'] and snap['version']==snap['latest_version']==s['compact']['checkpoint']
            assert all(snap[k]==base[k] for k in ['linked_versions','linked_lineages_sha256'])
        else:
            doc,d=import_copy(app,job['archive'],owned)
            r['source']['archive_sha256']=s['v2']['core']['archive_sha256']
        prev=originals(d,s)
        old={k:sum(b.volume for b in o.bRepBodies) for k,o in prev.items()}
        for k,o in prev.items():
            ref=job['original'][k]
            assert abs(old[k]-ref['volume_cm3'])<.0001,k
            if not k.startswith(('Ray Catcher','Wedge - Carrier')):
                assert same_bounds(mm_box(o.preciseBoundingBox),ref['bounds_mm'],.002),k
        stage('geometry')
        parts,coupon=generate(d,s)
        r['volumes_cm3']={k:b.volume for k,b in parts.items()}
        if live:
            assert all(abs(job['volumes'][k]-b.volume)<.0001 for k,b in parts.items())
            assert app.activeDocument==doc and not doc.isModified
        stage('install')
        joint=compact_install(d,s,parts)
        stage('installed')
        bodies=measure(d,r)
        assert r['solid_count']==41,r['solid_count']
        for k,piece in r['installed'].items():
            if k in old:
                assert abs(sum(b['volume_mm3'] for b in piece['bodies'])/1000-old[k])<.0001,k
                if not k.startswith('Ray Catcher'):
                    assert same_bounds(extent([b for b in prev[k].bRepBodies]),job['original'][k]['bounds_mm'],.002),k
        r['checks']['static']=static_check(d,bodies)
        rho=s['v2']['core']['pla_g_cm3']
        r['printed_g']={k:rho*v for k,v in r['volumes_cm3'].items()}
        r['printed_g'].update({k:rho*v for k,v in old.items() if k.startswith(('Wedge - Guide','Wedge - Nose'))})
        r.update(total_pla_g=sum(r['printed_g'].values()),old_pla_g=rho*sum(v for k,v in old.items() if k.startswith('Wedge - ')))
        stage('views')
        capture(app,doc,out,r,cfg['views_center'],cfg['views_frame'])
        r['finishes']={k:sorted({f.appearance.name for f in o.component.bRepBodies.item(0).faces})
                     for o in d.rootComponent.occurrences for k in [o.component.name] if k in parts}
        if not live:
            roof=prev['Ray Catcher solar panel:1']
            roof.isLightBulbOn=False
            try:
                (out/'inside').mkdir()
                info={'source':r['source']}
                capture(app,doc,out/'inside',info,cfg['views_center'],cfg['views_frame'])
                r['inside_views']=info['views']
            finally:roof.isLightBulbOn=True
        stage('review')
        review_compact(s,r,d,doc,app,out,joint)
        stage('verified')
        assert app.activeDocument==doc
        passed=all(c['status']=='passed' for c in r['checks'].values())
        if not live and r['checks']['static']['status']=='passed':
            stage('export')
            target=out/'Wedge_XL_compact.f3d'
            assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(target)))
            jobs={'Chassis_with_captive_carrier':[parts['Compact spine'],parts['Open carrier']],
                  'Motor_slide':[parts['Motor slide']], 'Test_hinge':[coupon['coupon_base'],coupon['coupon_leaf']],
                  'Side_Left':[turn(parts['Left skin'],-90,axis=(1,0,0))],
                  'Side_Right':[turn(parts['Right skin'],90,axis=(1,0,0))]}
            r['files']=export_stls(app,owned,out,jobs)
            for label in ['Guide_Follower','Nose']:
                r['files'][label]=dict(solids=1,volume_cm3=old['Wedge - '+label.replace('_',' ')+':1'])
        elif live and passed:
            stage('saving')
            assert all(same_bounds([b['bounds_mm'][0],b['bounds_mm'][1]],ref['bounds_mm'],.002)
                       for k,row in r['installed'].items() for b,ref in zip(row['bodies'],job['trial'][k]['bodies']))
            assert app.activeDocument==doc and doc.dataFile.latestVersionNumber==s['compact']['checkpoint']
            if d.snapshots.hasPendingSnapshot:d.snapshots.add()
            assert doc.save('Wedge XL compact. 75 percent open carrier, side recovery hook, adjustable motor saddle. Retain filled windows and wire guides.')
            r['saved']=snapshot(doc)
        r['status']='passed' if passed else 'failed'
        stage('done')
    except Exception:
        r.update(status='error',traceback=traceback.format_exc())
    finally:
        for item in reversed(owned):
            if item.isValid and not item.dataFile:item.close(False)
        if not live and initial and initial.isValid and initial!=app.activeDocument:initial.activate()
        stage(r['stage'])
