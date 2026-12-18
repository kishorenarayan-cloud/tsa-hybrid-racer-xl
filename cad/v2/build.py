"""Create a fresh archive and printable sets without altering any open document."""
def import_copy(app,path,owned):
    before=list(app.documents)
    manager=app.importManager
    doc=manager.importToNewDocument(manager.createFusionArchiveImportOptions(str(path)))
    assert doc and doc not in before and not doc.dataFile
    owned.append(doc)
    return doc,af.Design.cast(doc.products.itemByProductType('DesignProductType'))


def new_design(app,owned):
    doc=app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    owned.append(doc)
    d=af.Design.cast(doc.products.itemByProductType('DesignProductType'))
    af.FusionUnitsManager.cast(d.unitsManager).distanceDisplayUnits=af.DistanceUnits.MillimeterDistanceUnits
    return doc,d


def print_sets(app,owned,out,parts,h,s):
    jobs={'Chassis_with_captive_tray':[parts['Backbone'],parts['Solar tray']],
          'Shell':[parts['Shell']],'Motor_slide':[parts['Motor slide']],
          'Test_hinge':[h['coupon_base'],h['coupon_leaf']]}
    jobs.update({n:[v] for n,v in fixtures(s).items()})
    return export_stls(app,owned,out,jobs)


def export_stls(app,owned,out,jobs):
    doc,d=new_design(app,owned)
    d.designType=af.DesignTypes.DirectDesignType
    files={}
    for n,rows in jobs.items():
        comp=d.rootComponent.occurrences.addNewComponent(ac.Matrix3D.create()).component
        comp.name=n
        lower,upper=extent(rows)
        for i,b in enumerate(rows):
            part=comp.bRepBodies.add(shift(b,*[-v for v in lower]))
            part.name=n+str(i+1)
        filename=out/(n+'.stl')
        opt=d.exportManager.createSTLExportOptions(comp,str(filename))
        opt.sendToPrintUtility=False
        opt.isBinaryFormat=True
        opt.unitType=af.DistanceUnits.MillimeterDistanceUnits
        opt.meshRefinement=af.MeshRefinementSettings.MeshRefinementHigh
        opt.surfaceDeviation=.0008
        assert d.exportManager.execute(opt) and filename.stat().st_size>84
        files[n]=dict(size_mm=[round(b-a,3) for a,b in zip(lower,upper)],
                      volume_cm3=sum(b.volume for b in rows),solids=len(rows))
    doc.close(False)
    owned.remove(doc)
    return files


def build_v2(job):
    s=job['spec']
    app=ac.Application.get()
    initial=app.activeDocument
    before=[(d,d.isModified) for d in app.documents]
    owned=[]
    out=Path(job['folder'])
    cfg=s['v2']['core']
    r={'status':'error','checks':{},'warnings':[], 'source':dict(name='Wedge XL V2',version=None,
       hardware_archive=cfg['archive_sha256'],baseline_version=s['baseline']['version'])}
    def checkpoint(step):
        r['stage']=step
        (out/'fusion.json').write_text(json.dumps(r,indent=2))
    try:
        if job['reopen']:
            checkpoint('reopen')
            doc,d=import_copy(app,job['reopen'],owned)
            assert not doc.documentReferences.count
            assert digest(Path(job['reopen']).read_bytes())==job['origin_sha256']
            r['previous_geometry_git']=job['prior']
            palette_doc,source=import_copy(app,job['archive'],owned)
            doc.activate()
            finish_v2(d,source,s,r,job,app,doc,out)
        else:
            checkpoint('source')
            src,source=import_copy(app,job['archive'],owned)
            groups,refs,original,moved=kit(source,s)
            r['kit_count']=len(groups)
            checkpoint('solids')
            parts,h,hardware=make_parts(s)
            r['parts_cm3']={n:b.volume for n,b in parts.items()}
            checkpoint('assembly')
            doc,d=new_design(app,owned)
            occ,joint=assemble(d,parts,groups,refs,s)
            r['print_centers_x']={n:occ[n].bRepBodies.item(0).physicalProperties.centerOfMass.x*10 for n in parts}
            appearance_v2(d,source,s)
            checkpoint('assembled')
        assert doc==app.activeDocument and not doc.dataFile
        bodies=measure(d,r)
        r['checks']['static_interference']=static_check(d,bodies)
        checkpoint('static')
        capture(app,doc,out,r,cfg['assembly_center'],cfg['frame_mm'])
        if job['reopen']:
            assert not r['checks']['static_interference']['pairs']
            target=out/'Wedge_XL_V2.f3d'
            assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(target)))
        if not job['reopen']:
            checkpoint('motion')
            review_v2(s,r,parts,groups,h,original,moved,hardware)
            checkpoint('access')
            service_v2(s,r,parts,groups,out,app,doc,joint)
            checkpoint('export')
            if not r['checks']['static_interference']['pairs']:
                target=out/'Wedge_XL_V2.f3d'
                assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(target)))
                r['files']=print_sets(app,owned,out,parts,h,s)
        r['status']='failed' if any(v['status']=='failed' for v in r['checks'].values()) else 'passed'
        if job['publish'] and r['status']=='passed':
            assert job['reopen'] and r['occurrence_count']==26 and r['solid_count']==37
            assert digest(job['lineage'].encode())==s['baseline']['lineage_sha256']
            parent=app.data.findFileById(job['lineage']).parentFolder
            assert parent.name=='Wedge XL'
            name='Wedge XL V2 - '+job['run_id'][-6:]
            assert doc.saveAs(name,parent,'Standalone V2 prototype, rear captive hinge. 0 to +30 degrees.','')
            owned.remove(doc)
            r['cloud_name']=name
        checkpoint('done')
    except Exception:
        r.update(status='error',traceback=traceback.format_exc())
    finally:
        for item in reversed(owned):
            try:
                if item.isValid and not item.dataFile:
                    item.close(False)
            except Exception:
                r.update(status='error',cleanup=traceback.format_exc())
        if initial and initial.isValid and initial!=app.activeDocument:initial.activate()
        r['originals_unchanged']=all(d.isValid and d.isModified==v for d,v in before)
        if not r['originals_unchanged']:r['status']='error'
        checkpoint(r['stage'])
