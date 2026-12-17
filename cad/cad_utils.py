"""Shared Fusion-side measurements and viewport management. Units in reports are mm and kg."""
import hashlib
import json
from pathlib import Path
import traceback

import adsk
import adsk.core as ac
import adsk.fusion as af


def digest(data):
    return hashlib.sha256(data).hexdigest()


def mm_box(box):
    return [[round(x * 10, 6) for x in p.asArray()] for p in (box.minPoint, box.maxPoint)]


def nullable(read):
    try:
        return read()
    except Exception:
        return None


def total(values):
    return None if None in values else round(sum(values), 9)


def body_label(body, candidates):
    """Some releases return native or temporary bodies for interference hits."""
    def path(b):
        return (b.assemblyContext.fullPathName if b.assemblyContext else '<root>') + '/' + b.name

    if body.assemblyContext:
        return path(body)
    matches = [b for b in candidates if b == body or b.nativeObject == body]
    if not matches:
        matches = [b for b in candidates if b.name == body.name]
    if len(matches) > 1:
        bounds = nullable(lambda: mm_box(body.preciseBoundingBox))
        placed = [b for b in matches if mm_box(b.preciseBoundingBox) == bounds]
        if len(placed) == 1:
            matches = placed
    if len(matches) == 1:
        return path(matches[0])
    return {'unresolved': body.name, 'possible_instances': [path(b) for b in matches]}


def measure(design, report):
    root = design.rootComponent
    occurrences = list(root.allOccurrences)
    groups = [(o.fullPathName, o.bRepBodies, o.isVisible) for o in occurrences]
    if root.bRepBodies.count:
        groups.append(('<root>', root.bRepBodies, True))
    bodies, installed, boxes, masses, volumes = [], {}, [], [], []
    for path, collection, visible in groups:
        rows = []
        for body in collection:
            if not body.isSolid:
                continue
            bodies.append(body)
            box = mm_box(body.preciseBoundingBox)
            mass = nullable(lambda: body.physicalProperties.mass)
            volume = nullable(lambda: body.volume * 1000)
            rows.append(dict(name=body.name, bounds_mm=box, volume_mm3=volume,
                             mass_kg=mass, material=nullable(lambda: body.material.name)))
            boxes.append(box)
            masses.append(mass)
            volumes.append(volume)
        installed[path] = dict(solids=len(rows), visible=visible, bodies=rows)
    if not boxes:
        raise ValueError('No installed solid bodies')
    bounds = [[op(axis) for axis in zip(*(b[i] for b in boxes))]
              for i, op in enumerate((min, max))]
    report.update(occurrence_count=len(occurrences), installed=installed,
                  solid_count=len(bodies), bounds_mm=bounds, volume_mm3=total(volumes),
                  modeled_mass_kg=total(masses),
                  material_basis='Fusion physical properties using each installed body material. '
                                 'Summed once per instance, including overlaps. No infill correction.')
    if None in masses or None in volumes:
        report['warnings'].append('Missing physical properties. Incomplete totals are null.')
    hidden = [p for p, row in installed.items() if not row['visible']]
    if hidden:
        report['warnings'].append('Included in checks but hidden in saved view: ' + ', '.join(hidden))
    return bodies


def static_check(design, bodies):
    check = dict(status='skipped', scope='all installed solid bodies, including hidden hardware',
                 bodies=len(bodies), coincident_faces=False, pairs=[])
    if len(bodies) < 2:
        check['reason'] = 'Fewer than two solids'
        return check
    objects = ac.ObjectCollection.create()
    for b in bodies:
        objects.add(b)
    inp = design.createInterferenceInput(objects)
    inp.areCoincidentFacesIncluded = False
    results = design.analyzeInterference(inp)
    if results is None:
        raise RuntimeError('Fusion returned no interference result')
    for hit in results:
        check['pairs'].append(dict(one=body_label(hit.entityOne, bodies),
                                   two=body_label(hit.entityTwo, bodies),
                                   volume_mm3=nullable(lambda: hit.interferenceBody.volume * 1000)))
    check['status'] = 'failed' if check['pairs'] else 'passed'
    return check


def capture(app, doc, folder, report, center, extent):
    vp = app.activeViewport
    original, style = vp.camera, vp.visualStyle
    views = report['views'] = {}
    orientations = {'iso': ((-4, 2.5, 5), (0, 1, 0)), 'top': ((0, 6, 0), (0, 0, -1)),
                    'front': ((-6, 0, 0), (0, 1, 0)), 'side': ((0, 0, 6), (0, 1, 0))}
    try:
        vp.visualStyle = ac.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
        for key, (direction, up) in orientations.items():
            cam = vp.camera
            cam.cameraType = ac.CameraTypes.OrthographicCameraType
            cam.target = ac.Point3D.create(*(c / 10 for c in center))
            cam.eye = ac.Point3D.create(*(c / 10 + v * 10 for c, v in zip(center, direction)))
            cam.upVector = ac.Vector3D.create(*up)
            cam.isSmoothTransition = False
            cam.viewExtents = extent / 10
            vp.camera = cam
            adsk.doEvents()
            vp.refresh()
            path = folder / (key + '.png')
            if app.activeDocument != doc or not vp.saveAsImageFile(str(path), 1550, 870):
                raise RuntimeError('Capture failed or active document changed at ' + key)
            views[key] = dict(path=str(path), sha256=digest(path.read_bytes()),
                              version=report['source']['version'])
    finally:
        original.isSmoothTransition = False
        vp.camera = original
        vp.visualStyle = style
        vp.refresh()


def run_job(job):
    app = ac.Application.get()
    initial = app.activeDocument
    before = list(app.documents)
    folder = Path(job['folder'])
    report = dict(status='error', warnings=[], checks={}, fusion_version=app.version)
    owned = []
    try:
        doc = acquire(app, job, owned, report)
        if app.activeDocument != doc:
            doc.activate()
        if app.activeDocument != doc:
            raise RuntimeError('Cannot activate target document')
        design = af.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies = measure(design, report)
        checks = report['checks']
        checks['static_interference'] = static_check(design, bodies)
        check_geometry(job, report)
        capture(app, doc, folder, report, *framing())
        check_source(doc, job, report)
        failed = (checks['static_interference']['status'] != 'passed'
                  or any(v['status'] == 'failed' for v in checks.values()))
        report['status'] = 'failed' if failed else 'passed'
    except Exception:
        report.update(status='error', traceback=traceback.format_exc())
    finally:
        try:
            for doc, scratch in owned:
                if doc in before or not doc.isValid or (not scratch and doc.isModified):
                    raise RuntimeError('Refusing to close pre-existing, unavailable or modified source')
                if scratch and doc.dataFile:
                    raise RuntimeError('Scratch was saved externally. Leaving it open.')
                doc.close(False)
        except Exception:
            report.update(status='error', traceback=report.get('traceback', '') + traceback.format_exc())
        try:
            if initial and initial.isValid and initial != app.activeDocument:
                initial.activate()
            report['session'] = dict(documents_before=len(before), documents_after=app.documents.count,
                                     active_restored=initial == app.activeDocument,
                                     owned_closed=all(not d.isValid for d, _ in owned))
            if not report['session']['owned_closed'] or initial != app.activeDocument:
                raise RuntimeError('Fusion session did not return to the starting state')
        except Exception:
            report.update(status='error', traceback=report.get('traceback', '') + traceback.format_exc())
        (folder / 'fusion.json').write_text(json.dumps(report, allow_nan=False))
