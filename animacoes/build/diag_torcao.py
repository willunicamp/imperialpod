import sys, math; sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App, Part
import build_alpha as BA
V = App.Vector
sh = BA.casca_cache(); t = BA.GAT_TORCAO; yp, zp = BA.GAT["piv"]
g0 = BA.forma_gatilho()
print("R17 válido", g0.isValid(), len(g0.Solids))
def perna(a, L, x=0.0):
    a = math.radians(a)
    return Part.makeCylinder(t["fio"] / 2, L - t["De"] / 2, V(x, yp + t["De"] / 2 * math.cos(a), zp + t["De"] / 2 * math.sin(a)), V(0, math.cos(a), math.sin(a)))
for ang in (0, -10, -19):
    g = BA.env_gatilho(ang)
    w = (t["espiras"] + 1) * t["fio"] / 2
    p1 = perna(t["perna1"][0] + ang, t["perna1"][1] - 0.6, -w)
    p2 = perna(t["perna2"][0], t["perna2"][1] - 0.6, w)
    print(ang, "perna1 x lâmina", round(p1.common(g).Volume, 3), "perna2 x lâmina", round(p2.common(g).Volume, 3),
          "perna2 x casca", round(p2.common(sh).Volume, 3), "ponta2 até casca", round(perna(t["perna2"][0], t["perna2"][1], w).distToShape(sh)[0], 2), "ponta2 na casca", round(perna(t["perna2"][0], t["perna2"][1] + 0.6, w).common(sh).Volume, 3))
ext = BA.externo()
w = (t["espiras"] + 1) * t["fio"] / 2
bob = Part.makeCylinder(t["De"] / 2, 2 * w, V(-w, yp, zp), V(1, 0, 0))
for nome, peca in (("bobina", bob), ("perna1", perna(t["perna1"][0], t["perna1"][1], -w)), ("perna2", perna(t["perna2"][0], t["perna2"][1], w))):
    print(nome, "fora do contorno do manche (mm3):", round(peca.cut(ext).Volume, 3))
print("pivô dentro do contorno:", ext.isInside(V(0, yp, zp), 0.01, True))
