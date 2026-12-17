"""Read-only Wedge XL inspection. Never resolve a source by display name alone."""


def identity(file):
    return digest(file.id.encode())


def snapshot(doc):
    file = doc.dataFile
    refs = list(doc.documentReferences)
    return dict(name=file.name, lineage_sha256=identity(file), version=file.versionNumber,
                latest_version=file.latestVersionNumber, modified=doc.isModified,
                reference_count=len(refs),
                linked_versions={r.dataFile.name: r.version for r in refs},
                linked_lineages_sha256={r.dataFile.name: identity(r.dataFile) for r in refs},
                linked_latest={r.dataFile.name: r.dataFile.latestVersionNumber for r in refs})


def require_clean(app, base):
    protected = set(base['linked_lineages_sha256'].values()) | {base['lineage_sha256']}
    for doc in app.documents:
        if doc.isModified and doc.dataFile and identity(doc.dataFile) in protected:
            raise RuntimeError('Unsaved Wedge or linked edits. Inspection requires a clean source.')


def acquire(app, job, owned, report):
    base = job['baseline']
    version = job['version']
    require_clean(app, base)
    existing = [d for d in app.documents if d.dataFile and identity(d.dataFile) == base['lineage_sha256']]
    doc = next((d for d in existing if d.dataFile.versionNumber == version), None)
    if doc is None:
        if existing:
            raise RuntimeError('Another Wedge revision is open. Close it before inspecting v' + str(version))
        if 'lineage' not in job:
            raise RuntimeError('Open the pinned Wedge revision in Fusion or supply the local v9 release record.')
        if digest(job['lineage'].encode()) != base['lineage_sha256']:
            raise RuntimeError('Local release identity does not match the pinned assembly')
        latest = app.data.findFileById(job['lineage'])
        target = latest if latest.versionNumber == version else next(
            (v for v in latest.versions if v.versionNumber == version), None)
        if not target or identity(target) != base['lineage_sha256'] or not target.isComplete:
            raise RuntimeError('Requested cloud revision unavailable or incomplete')
        doc = app.documents.open(target, True)
        if not doc:
            raise RuntimeError('Fusion could not open the requested revision')
        owned.append((doc, False))
    source = report['source'] = snapshot(doc)
    if (source['name'] != base['name'] or source['lineage_sha256'] != base['lineage_sha256']
            or source['version'] != version or source['modified']
            or source['reference_count'] != len(base['linked_versions'])
            or source['linked_versions'] != base['linked_versions']
            or source['linked_lineages_sha256'] != base['linked_lineages_sha256']):
        raise RuntimeError('Assembly or installed reference identity/version mismatch')
    report['verified_release_version'] = base['version']
    if version != base['version']:
        report['warnings'].append('Comparison revision only. Full fit is verified separately on v9.')
    if source['latest_version'] != version:
        report['warnings'].append('Inspecting pinned history. Cloud head is v' + str(source['latest_version']))
    report['warnings'].append('Modeled material mass is not the weight of printed parts or real hardware.')
    return doc


def same_bounds(a, b, tol):
    return all(abs(x-y) <= tol for lo, ref in zip(a, b) for x, y in zip(lo, ref))


def check_geometry(job, report):
    base, tol = job['baseline'], job['tolerances']
    checks = report['checks']
    differences = []
    for key in ('solid_count', 'occurrence_count'):
        if report[key] != base[key]:
            differences.append(key)
    if not same_bounds(report['bounds_mm'], base['bounds_mm'], tol['bounds_mm']):
        differences.append('bounds_mm')
    if report['volume_mm3'] is None or abs(report['volume_mm3'] - base['volume_mm3']) > tol['volume_mm3']:
        differences.append('volume_mm3')
    checks['release_geometry'] = dict(status='failed' if differences else 'passed', differences=differences)
    if 'installed' in job:
        changed = []
        for name in sorted(set(job['installed']) | set(report['installed'])):
            expected = job['installed'].get(name)
            current = report['installed'].get(name)
            if not current or not expected or current['solids'] != expected['count']:
                changed.append(name)
                continue
            rows = current['bodies']
            volume = total([row['volume_mm3'] for row in rows])
            if rows:
                bounds = [[op(axis) for axis in zip(*(r['bounds_mm'][i] for r in rows))]
                          for i, op in enumerate((min, max))]
                if (not same_bounds(bounds, expected['bounds_mm'], tol['bounds_mm'])
                        or volume is None or abs(volume-expected['volume_cm3']*1000) > tol['volume_mm3']):
                    changed.append(name)
        checks['installed_vs_v9'] = dict(status='failed' if changed else 'passed', differences=changed)
    else:
        checks['installed_vs_v9'] = dict(status='skipped', reason='No local cloud_reopened.json')
    checks['dynamic_fit'] = dict(status='skipped', reason='Separate Wedge release checks in cad/wedge_v9.py',
                                 scope=['panel sweep', 'wheels and gears', 'guide wire',
                                        'switches and battery service', 'tow-line exit'])


def check_source(doc, job, report):
    require_clean(ac.Application.get(), job['baseline'])
    if snapshot(doc) != report['source']:
        raise RuntimeError('Source state or cloud versions changed during inspection')
    report['checks']['source_unchanged'] = dict(status='passed', modified_after=doc.isModified)


def framing():
    return (122, 51, 0), 196
