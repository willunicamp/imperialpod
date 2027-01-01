"""Peças da animação do analógico RS (no referencial do manche). Lê R13 e R33 do ControlePod.FCStd e refaz o analógico
(mesmas medidas da referência C03) separando a parte que inclina (haste + capa) da parte fixa.
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v6/animacoes/build/exportar_rs.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App
import Part, MeshPart
import build_alpha as BA
import build_manche as MC

V = App.Vector
OUT = "/home/will/workspace/anakin_v6/animacoes/build/malhas"
os.makedirs(OUT, exist_ok=True)


def salvar(nome, sh, pl=None, fino=0.1):
    s = sh.copy()
    if pl is not None:
        s.transformShape(pl.toMatrix())
    MeshPart.meshFromShape(Shape=s, LinearDeflection=fino, AngularDeflection=0.3).write(f"{OUT}/{nome}.stl")


doc = App.openDocument("/home/will/workspace/anakin_v6/ControlePod.FCStd")
tipo, u, v = BA.PAINEL["RS"]
h0 = MC.ANALOGICO["h0"]
P13 = BA.painel_placement()
Pc = BA.painel_placement(u, v, -BA.RS_REBAIXO[1])
P33 = BA.painel_placement(u, v, -BA.RS_REBAIXO[1] + h0)
salvar("R13", doc.getObject("R13_painel").Shape, P13)
salvar("R33", doc.getObject("R33_suporte_analogico").Shape, P33)

box = lambda x0, x1, y0, y1, z0, z1: Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
cyl = lambda r, h, z: Part.makeCylinder(r, h, V(0, 0, z))
salvar("rs_quadro", box(-6.55, 6.55, -6.55, 6.55, h0, h0 + 11.7).fuse(cyl(6, 1.1, h0 + 11.7)), Pc)
salvar("rs_sensorX", box(-10.2, -6.55, -4.8, 4.8, h0, h0 + 11.2), Pc)
salvar("rs_sensorY", box(-4.8, 4.8, -10.2, -6.55, h0, h0 + 11.2), Pc)
salvar("rs_clique", box(-4.5, 4.5, 6.55, 11.6, h0, h0 + 6.45), Pc)
salvar("rs_haste", cyl(2, 6.65, h0 + 12.8).fuse(cyl(4.5, 6, h0 + 14.45)).fuse(cyl(9.5, 2.5, h0 + 20.45)), Pc)

piv = Pc.multVec(V(0, 0, h0 + 8.0))                  # centro do giro (cardã) aproximado
R = Pc.Rotation
info = dict(piv=list(piv), ex=list(R.multVec(V(1, 0, 0))), ey=list(R.multVec(V(0, 1, 0))),
            n=list(R.multVec(V(0, 0, 1))), topo=list(Pc.multVec(V(0, 0, h0 + 23))),
            sx=list(Pc.multVec(V(-10.2, 0, h0 + 11.2))), sy=list(Pc.multVec(V(0, -10.2, h0 + 11.2))),
            sc=list(Pc.multVec(V(0, 11.6, h0 + 6.45))))
with open(f"{OUT}/info_rs.json", "w") as f:
    json.dump(info, f, indent=1)
print("ok", info["piv"])
