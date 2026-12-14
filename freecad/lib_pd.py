"""
Helpers para montar Bodies PartDesign com cotas ligadas à planilha Params.

Toda cota pode ser um número ou uma expressão em texto que usa os aliases da
planilha sem prefixo, por exemplo "piv_Y - 20" ou "(hub_X0 + hub_X1) / 2".
X() troca os aliases por "Params.<alias>" e val() calcula o valor atual.
"""
import re
import FreeCAD as App
import Part
import Sketcher

V = App.Vector
DOC = None          # documento ativo (definido por init)
ALIASES = set()     # aliases da planilha

# rotação que leva o eixo Z local para cada direção
DIR_ROT = {
    (0, 0, 1): App.Rotation(),
    (0, 0, -1): App.Rotation(V(1, 0, 0), 180),
    (1, 0, 0): App.Rotation(V(0, 1, 0), 90),
    (-1, 0, 0): App.Rotation(V(0, 1, 0), -90),
    (0, 1, 0): App.Rotation(V(1, 0, 0), -90),
    (0, -1, 0): App.Rotation(V(1, 0, 0), 90),
}
# planos de esboço (mesma convenção do CadQuery)
#   XY: x->X, y->Y, normal +Z
#   YZ: x->Y, y->Z, normal +X
#   XZ: x->X, y->Z, normal -Y
PLANE_ROT = {
    "XY": App.Rotation(),
    "YZ": App.Rotation(App.Matrix(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)),
    "XZ": App.Rotation(App.Matrix(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1)),
}


def init(doc):
    global DOC, ALIASES
    DOC = doc
    sh = doc.getObject("Params")
    ALIASES = set()
    if sh:
        for c in sh.getUsedCells():
            a = sh.getAlias(c)
            if a:
                ALIASES.add(a)


def X(e):
    """Converte expressão com aliases nus em expressão do FreeCAD."""
    if isinstance(e, (int, float)):
        return repr(float(e))
    return re.sub(r"(?<![\w.])([A-Za-z_]\w*)\b(?!\s*\()",
                  lambda m: "Params." + m.group(1) if m.group(1) in ALIASES else m.group(1), e)


def val(e):
    if isinstance(e, (int, float)):
        return float(e)
    r = DOC.getObject("Params").evalExpression(X(e))
    return float(getattr(r, "Value", r))


def setp(obj, prop, e):
    """Atribui número ou liga expressão."""
    if isinstance(e, str):
        obj.setExpression(prop, X(e))
    else:
        setattr(obj, prop, e)


def set_base(obj, p):
    for comp, e in zip("xyz", p):
        if isinstance(e, str):
            obj.setExpression(f".Placement.Base.{comp}", X(e))


def body(name, label=None):
    b = DOC.getObject(name)
    if b is None:
        b = DOC.addObject("PartDesign::Body", name)
    b.Label = label or name
    return b


def _new(bd, typ, name):
    o = bd.newObject(typ, f"{bd.Name}_{name}")
    o.Label = f"{bd.Name}_{name}"
    if hasattr(o, "Refine"):
        o.Refine = True
    return o


def bx(bd, name, x0, x1, y0, y1, z0, z1, sub=False):
    """Caixa entre (x0,y0,z0) e (x1,y1,z1)."""
    o = _new(bd, "PartDesign::SubtractiveBox" if sub else "PartDesign::AdditiveBox", name)
    o.MapMode = "Deactivated"
    for prop, a, b in (("Length", x0, x1), ("Width", y0, y1), ("Height", z0, z1)):
        if isinstance(a, str) or isinstance(b, str):
            o.setExpression(prop, X(f"({b if isinstance(b, str) else repr(float(b))}) - ({a if isinstance(a, str) else repr(float(a))})"))
        else:
            setattr(o, prop, b - a)
    o.Placement = App.Placement(V(val(x0), val(y0), val(z0)), App.Rotation())
    set_base(o, (x0, y0, z0))
    return o


def cyl(bd, name, r, h, p, d=(0, 0, 1), sub=False):
    """Cilindro de raio r e altura h, base em p, eixo na direção d."""
    o = _new(bd, "PartDesign::SubtractiveCylinder" if sub else "PartDesign::AdditiveCylinder", name)
    o.MapMode = "Deactivated"
    setp(o, "Radius", r)
    setp(o, "Height", h)
    o.Placement = App.Placement(V(*[val(c) for c in p]), DIR_ROT[tuple(d)])
    set_base(o, p)
    return o


def sphere(bd, name, r, p, half=True, sub=False):
    o = _new(bd, "PartDesign::SubtractiveSphere" if sub else "PartDesign::AdditiveSphere", name)
    o.MapMode = "Deactivated"
    setp(o, "Radius", r)
    if half:
        o.Angle1 = 0
    o.Placement = App.Placement(V(*[val(c) for c in p]), App.Rotation())
    set_base(o, p)
    return o


def sketch(bd, name, plane="XY", origin=(0, 0, 0)):
    sk = _new(bd, "Sketcher::SketchObject", name)
    sk.MapMode = "Deactivated"
    sk.Placement = App.Placement(V(*[val(c) for c in origin]), PLANE_ROT[plane])
    set_base(sk, origin)
    return sk


def _fixpt(sk, g, pos, ex, ey):
    for typ, e in (("DistanceX", ex), ("DistanceY", ey)):
        i = sk.addConstraint(Sketcher.Constraint(typ, g, pos, val(e)))
        if isinstance(e, str):
            sk.setExpression(f"Constraints[{i}]", X(e))


def poly(sk, pts):
    """Polígono fechado; cada vértice tem as coordenadas presas por expressão."""
    n = len(pts)
    vs = [(val(a), val(b)) for a, b in pts]
    g0 = sk.GeometryCount
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)))
    for i in range(n):
        sk.addConstraint(Sketcher.Constraint("Coincident", g0 + i, 2, g0 + (i + 1) % n, 1))
    for i in range(n):
        _fixpt(sk, g0 + i, 1, *pts[i])


def corner_neg(sk, cx, cy, r, sx, sy):
    """Região entre o canto vivo e o arredondamento de raio r (centro cx, cy).
    sx, sy = sinal do canto (+1/-1). Usada para arredondar arestas verticais."""
    import math
    c = (val(cx), val(cy)); rv = val(r)
    k = (c[0] + sx * rv, c[1] + sy * rv)                         # canto vivo
    pa = (c[0] + sx * rv, c[1]); pb = (c[0], c[1] + sy * rv)
    a0 = math.atan2(0, sx); a1 = math.atan2(sy, 0)
    lo, hi = (a0, a1) if (sx * sy) > 0 else (a1, a0)
    if hi < lo:
        hi += 2 * math.pi
    g0 = sk.GeometryCount
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(*c, 0), V(0, 0, 1), rv), lo, hi))
    sk.addGeometry(Part.LineSegment(V(*k, 0), V(*pa, 0)))
    sk.addGeometry(Part.LineSegment(V(*pb, 0), V(*k, 0)))
    arc_pa = 1 if lo == a0 or abs(lo - a0) < 1e-9 else 2
    arc_pb = 3 - arc_pa
    sk.addConstraint(Sketcher.Constraint("Tangent", g0 + 1, 2, g0, arc_pa))
    sk.addConstraint(Sketcher.Constraint("Tangent", g0 + 2, 1, g0, arc_pb))
    sk.addConstraint(Sketcher.Constraint("Coincident", g0 + 2, 2, g0 + 1, 1))
    i = sk.addConstraint(Sketcher.Constraint("Radius", g0, rv))
    if isinstance(r, str):
        sk.setExpression(f"Constraints[{i}]", X(r))
    _fixpt(sk, g0, 3, cx, cy)
    _fixpt(sk, g0 + 1, 1, f"({cx}) + ({sx}) * ({r})", f"({cy}) + ({sy}) * ({r})")


def hexagon(sk, cx, cy, flats):
    """Hexágono regular (primeiro vértice no eixo x, como cq.polygon)."""
    import math
    pts = []
    for i in range(6):
        a = 60 * i
        rr = f"({flats}) / 2 / cos(30)"
        pts.append((f"({cx}) + {rr} * cos({a})", f"({cy}) + {rr} * sin({a})"))
    poly(sk, pts)


def extrude(bd, name, sk, length, sub=False, sym=False, rev=False, through=False):
    o = _new(bd, "PartDesign::Pocket" if sub else "PartDesign::Pad", name)
    o.Profile = sk
    if through:
        o.Type = "ThroughAll"
    else:
        setp(o, "Length", length)
    if sym:
        o.SideType = "Symmetric"
    o.Reversed = rev
    sk.Visibility = False
    return o


def edges_where(shape, pred):
    return [f"Edge{i + 1}" for i, e in enumerate(shape.Edges) if pred(e)]


def check(bd):
    DOC.recompute()
    s = bd.Shape
    bad = [o.Name for o in bd.Group if hasattr(o, "isValid") and not o.isValid()]
    ok = s.isValid() and len(s.Solids) == 1 and not bad
    print(f"{bd.Name}: {'ok' if ok else 'ERRO'} solids={len(s.Solids)} vol={s.Volume:.1f}",
          [round(v, 2) for v in (s.BoundBox.XMin, s.BoundBox.XMax, s.BoundBox.YMin,
                                 s.BoundBox.YMax, s.BoundBox.ZMin, s.BoundBox.ZMax)],
          ("falhas: " + ", ".join(bad)) if bad else "")
    return ok


def rrect(sk, hx, hy, r, cx=0, cy=0):
    """Retângulo de cantos arredondados centrado em (cx, cy), meias medidas hx, hy."""
    import math
    hxv, hyv, rv, cxv, cyv = val(hx), val(hy), val(r), val(cx), val(cy)
    signs = [(1, 1), (-1, 1), (-1, -1), (1, -1)]            # anti-horário
    g0 = sk.GeometryCount
    arcs = []
    for k, (sx, sy) in enumerate(signs):
        c = V(cxv + sx * (hxv - rv), cyv + sy * (hyv - rv), 0)
        a0 = math.radians(90 * k)
        sk.addGeometry(Part.ArcOfCircle(Part.Circle(c, V(0, 0, 1), rv), a0, a0 + math.pi / 2))
        arcs.append(g0 + 2 * k)
        nx, ny = signs[(k + 1) % 4]
        cn = V(cxv + nx * (hxv - rv), cyv + ny * (hyv - rv), 0)
        p0 = c + V(math.cos(a0 + math.pi / 2), math.sin(a0 + math.pi / 2), 0) * rv
        p1 = cn + V(math.cos(a0 + math.pi / 2), math.sin(a0 + math.pi / 2), 0) * rv
        sk.addGeometry(Part.LineSegment(p0, p1))
    for k in range(4):
        a, ln, an = g0 + 2 * k, g0 + 2 * k + 1, g0 + (2 * k + 2) % 8
        sk.addConstraint(Sketcher.Constraint("Tangent", a, 2, ln, 1))
        sk.addConstraint(Sketcher.Constraint("Tangent", ln, 2, an, 1))
    for k, (sx, sy) in enumerate(signs):
        a = g0 + 2 * k
        i = sk.addConstraint(Sketcher.Constraint("Radius", a, rv))
        if isinstance(r, str):
            sk.setExpression(f"Constraints[{i}]", X(r))
        _fixpt(sk, a, 3, f"({cx}) + ({sx}) * (({hx}) - ({r}))", f"({cy}) + ({sy}) * (({hy}) - ({r}))")


def rbox(bd, name, l, w, h, base, axis, ang, sub=False):
    """Caixa com rotação (ang em graus, expressão) em torno de axis; base = canto já girado."""
    o = _new(bd, "PartDesign::SubtractiveBox" if sub else "PartDesign::AdditiveBox", name)
    o.MapMode = "Deactivated"
    setp(o, "Length", l); setp(o, "Width", w); setp(o, "Height", h)
    o.Placement = App.Placement(V(*[val(c) for c in base]), App.Rotation(V(*axis), val(ang)))
    set_base(o, base)
    if isinstance(ang, str):
        o.setExpression(".Placement.Rotation.Angle", X(ang))
    return o


def octagon(sk, x0, x1, y0, y1, c):
    """Octógono inscrito no retângulo [x0,x1]x[y0,y1], cantos chanfrados de c (medido nos eixos)."""
    def f(a, op, b):
        return f"({a}) {op} ({b})"
    poly(sk, [(f(x0, "+", c), y0), (f(x1, "-", c), y0), (x1, f(y0, "+", c)), (x1, f(y1, "-", c)),
              (f(x1, "-", c), y1), (f(x0, "+", c), y1), (x0, f(y1, "-", c)), (x0, f(y0, "+", c))])
