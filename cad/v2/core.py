"""Temporary Fusion BRep operations in fabrication coordinates, mm, +Z up."""
import math
tm = af.TemporaryBRepManager.get()
copy = tm.copy
vector = ac.Vector3D.create


def point(x, y, z):
    return ac.Point3D.create(x/10, y/10, z/10)


def transformed(body, transform):
    result = copy(body)
    assert tm.transform(result, transform)
    return result


def shift(body, dx, dy, dz):
    matrix = ac.Matrix3D.create()
    matrix.translation = vector(dx/10, dy/10, dz/10)
    return transformed(body, matrix)


def turn(body, degrees, center=(0, 0, 0), axis=(0, 1, 0)):
    matrix = ac.Matrix3D.create()
    assert matrix.setToRotation(math.radians(degrees), vector(*axis), point(*center))
    return transformed(body, matrix)


def box(x0, x1, y0, y1, z0, z1):
    assert x1 > x0 and y1 > y0 and z1 > z0, (x0,x1,y0,y1,z0,z1)
    center = point((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
    return tm.createBox(ac.OrientedBoundingBox3D.create(center, vector(1,0,0),
                        vector(0,1,0), (x1-x0)/10, (y1-y0)/10, (z1-z0)/10))


def cone(x, y, z, r0, r1, length, axis='y'):
    end = [x,y,z]
    end['xyz'.index(axis)] += length
    return tm.createCylinderOrCone(point(x,y,z), r0/10, point(*end), r1/10)


def cyl(x, y, z, r, length, axis='y'):
    return cone(x,y,z,r,r,length,axis)


def boolean(body, operation, operands):
    for tool in operands:
        assert tm.booleanOperation(body,tool,operation), operation
    return body


def join(a, *others):
    return boolean(a,af.BooleanTypes.UnionBooleanType,others)


def cut(a, *others):
    return boolean(a,af.BooleanTypes.DifferenceBooleanType,others)


def bounds(b):
    return mm_box(b.preciseBoundingBox)


def solid(b, name):
    assert b and b.isSolid and b.lumps.count == 1 and b.volume > 0, (name,b.lumps.count)
    return b


def poly(vertices, y0, y1):
    # Clip a bounding block along each edge. Split concave outlines at an ear first.
    pts = list(vertices)
    if pts[-1] == pts[0]:
        pts.pop()
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if sum(cross((0,0),p,q) for p,q in zip(pts,pts[1:]+pts[:1])) < 0:
        pts.reverse()
    turns = [cross(pts[i-1],p,pts[(i+1)%len(pts)]) for i,p in enumerate(pts)]
    if min(turns) < -1e-8:
        for i,t in enumerate(turns):
            if t <= 1e-8:
                continue
            a,b,c = pts[i-1],pts[i],pts[(i+1)%len(pts)]
            if any(min(cross(a,b,p),cross(b,c,p),cross(c,a,p)) >= -1e-8
                   for p in pts if p not in (a,b,c)):
                continue
            return join(poly(pts[:i]+pts[i+1:],y0,y1), poly([a,b,c],y0,y1))
        raise ValueError(pts)
    xs,zs = zip(*pts)
    body = box(min(xs),max(xs),y0,y1,min(zs),max(zs))
    reach = math.hypot(max(xs)-min(xs),max(zs)-min(zs))+1
    for a,b in zip(pts,pts[1:]+pts[:1]):
        dx,dz = b[0]-a[0],b[1]-a[1]
        if abs(dx*dz) < 1e-10:
            continue
        length = math.hypot(dx,dz)
        u,v = dx/length,dz/length
        p = point((a[0]+b[0])/2+v*reach,(y0+y1)/2,(a[1]+b[1])/2-u*reach)
        cut(body,tm.createBox(ac.OrientedBoundingBox3D.create(
            p,vector(u,0,v),vector(0,1,0),reach/5,(y1-y0+2)/10,reach/5)))
    return solid(body,'profile')


def plan(vertices, z0, z1):
    return turn(poly(vertices,-z1,-z0), -90, axis=(1,0,0))


def endpoly(vertices, x0, x1):
    return turn(poly(vertices,-x1,-x0), 90, axis=(0,0,1))


def distance(a,b):
    return 10*ac.Application.get().measureManager.measureMinimumDistance(a,b).value


def common(a,b):
    lo,hi = bounds(a)
    l,h = bounds(b)
    if any(min(i,j)-max(k,m) < 1e-6 for i,j,k,m in zip(hi,h,lo,l)):
        return 0.0
    overlap = copy(a)
    assert tm.booleanOperation(overlap,b,af.BooleanTypes.IntersectionBooleanType)
    return round(overlap.volume*1000,6) if overlap.isValid and overlap.isSolid else 0.0
