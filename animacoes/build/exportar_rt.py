"""Peças da animação do RT (gatilho analógico da v6), no referencial do manche. Usa a casca em cache.
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v6/animacoes/build/exportar_rt.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App
import Part, MeshPart
import params, lib_pd as L
import build_v6 as B

V = App.Vector
OUT = "/home/will/workspace/anakin_v6/animacoes/build/malhas"
os.makedirs(OUT, exist_ok=True)
doc = App.newDocument("anim_rt"); params.criar_params(doc); doc.recompute(); L.init(doc)


def salvar(nome, sh, fino=0.1):
    MeshPart.meshFromShape(Shape=sh, LinearDeflection=fino, AngularDeflection=0.3).write(f"{OUT}/{nome}.stl")


yp, zp = B.GAT["piv"]
zi = zp + B.GAT_IMA
y_ima = yp + 3.0                                   # face da frente da cauda (o ímã fica rente a ela)
salvar("ima", Part.makeCylinder(2.0, 2.0, V(0, y_ima - 2.0, zi), V(0, 1, 0)))
ss = B.env_ss49e()
salvar("ss49e", ss)
bb = ss.BoundBox
PERNAS = {"VCC": -1.27, "GND": 0.0, "OUT": 1.27}
for k, dx in PERNAS.items():
    salvar(f"ss49e_{k}", Part.makeBox(0.45, 0.4, 12.0, V(dx - 0.22, bb.YMin + 0.7, bb.ZMax)))
salvar("R17", B.forma_gatilho())
m = B.metades()
salvar("R12", m[0], 0.2); salvar("R31", m[1], 0.2)
salvar("eixo_R17", Part.makeCylinder(1.5, 26, V(-13, yp, zp), V(1, 0, 0)))
ya, za = B.TORRES[0][0], B.TORRES[0][1]
salvar("ancora", Part.makeCylinder(1.5, 18, V(-9, ya, za), V(1, 0, 0)))

# ADS1115: a placa de verdade fica na cabeça (ads_real, para a vista em corte); para o quadro dos pinos usa-se uma
# placa plana ilustrativa logo abaixo do MCP23017
salvar("ads_real", B.env_ads_cab())
a = B.ADS_CAB
hx = a["larg"] / 2
(y0, y1), (z0, z1), px = B.PLACA_Y, (61.0, 61.0 + a["alt"]), 0.0
salvar("ads_placa", Part.makeBox(2 * hx, y1 - y0, z1 - z0, V(px - hx, y0, z0)))
salvar("ads_chip", Part.makeBox(5.0, 1.2, 5.0, V(px - 2.5, y0 - 1.2, (z0 + z1) / 2 - 2.5)))

sh = B.casca_cache()
fim = None
for i in range(1, 81):
    ang = -0.5 * i
    if B.env_gatilho(ang).common(sh).Volume > 0.01:
        fim = ang + 0.5
        break
g0, a0 = B.mola_pontos(0.0)
info = dict(piv=[0, yp, zp], fim=fim, gancho=list(B.GAT_GANCHO[:2]), ancora=[0, ya, za],
            ima=dict(x=0.0, y_face=y_ima, z=zi, r=2.0, L=2.0),
            sensor=dict(x=0.0, y_face=bb.YMin, z=zi, elem=bb.YMin + 0.5, topo=bb.ZMax),
            ads=dict(x=[px - hx, px + hx], y=[y0, y1], z=[z0, z1]))
json.dump(info, open(f"{OUT}/info_rt.json", "w"), indent=1)
print("RT fim de curso", fim)
