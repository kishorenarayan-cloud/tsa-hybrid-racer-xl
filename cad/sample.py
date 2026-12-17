"""Two simple installed solids. Only the disposable document created here is edited."""


def acquire(app, job, owned, report):
    doc = app.documents.add(ac.DocumentTypes.FusionDesignDocumentType)
    owned.append((doc, True))
    design = af.Design.cast(doc.products.itemByProductType('DesignProductType'))
    design.designType = af.DesignTypes.DirectDesignType
    manager = af.TemporaryBRepManager.get()
    x, y = ac.Vector3D.create(1, 0, 0), ac.Vector3D.create(0, 1, 0)
    for name, offset, size in [('Base', 0, (40, 12, 20)),
                               ('Block', 24 if job['overlap'] else 28, (12, 10, 16))]:
        transform = ac.Matrix3D.create()
        transform.translation = ac.Vector3D.create(offset / 10, 0, 0)
        occ = design.rootComponent.occurrences.addNewComponent(transform)
        occ.component.name = name
        box = ac.OrientedBoundingBox3D.create(ac.Point3D.create(), x, y, *(v / 10 for v in size))
        body = occ.component.bRepBodies.add(manager.createBox(box))
        body.name = name
    report.update(source=dict(name='Unsaved sample', version=None), overlap_requested=job['overlap'])
    return doc


def check_geometry(job, report):
    expected = [[-20, -6, -10], [30 if job['overlap'] else 34, 6, 10]]
    ok = (report['bounds_mm'] == expected and report['occurrence_count'] == 2
          and report['solid_count'] == 2 and report['volume_mm3'] == 11520)
    report['checks']['sample_geometry'] = dict(status='passed' if ok else 'failed',
                                               expected_bounds_mm=expected)


def check_source(doc, job, report):
    if doc.dataFile:
        raise RuntimeError('Scratch unexpectedly acquired a cloud file')


def framing():
    return (7, 0, 0), 42
