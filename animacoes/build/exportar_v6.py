"""Demais peças das animações da v6 (analógico RS, motor, botões M12 e placas), no referencial do manche.
Rodar depois do exportar_rt.py:
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v6/animacoes/build/exportar_v6.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App
import Part, MeshPart
import params, lib_pd as L
import build_v6 as B
import build_manche as MC

V = App.Vector
OUT = "/home/will/workspace/anakin_v6/animacoes/build/malhas"
os.makedirs(OUT, exist_ok=True)
doc = App.openDocument("/home/will/workspace/anakin_v6/ControlePod.FCStd")
L.init(doc)


def salvar(nome, sh, pl=None, fino=0.1):
    s = sh.copy()
    if pl is not None:
        s.transformShape(pl.toMatrix())
    MeshPart.meshFromShape(Shape=s, LinearDeflection=fino, AngularDeflection=0.3).write(f"{OUT}/{nome}.stl")


# ---------- analógico RS
tipo, u, v = B.PAINEL_BOT["RS"]
h0 = MC.ANALOGICO["h0"]
Pc = B.painel_placement(u, v, -B.RS_REBAIXO[1])
P33 = B.painel_placement(u, v, -B.RS_REBAIXO[1] + h0)
salvar("R13", B.forma_painel_global())
salvar("R33", doc.getObject("R33_suporte_analogico").Shape, P33)
box = lambda x0, x1, y0, y1, z0, z1: Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
cyl = lambda r, h, z: Part.makeCylinder(r, h, V(0, 0, z))
salvar("rs_quadro", box(-6.55, 6.55, -6.55, 6.55, h0, h0 + 11.7).fuse(cyl(6, 1.1, h0 + 11.7)), Pc)
salvar("rs_sensorX", box(-10.2, -6.55, -4.8, 4.8, h0, h0 + 11.2), Pc)
salvar("rs_sensorY", box(-4.8, 4.8, -10.2, -6.55, h0, h0 + 11.2), Pc)
salvar("rs_clique", box(-4.5, 4.5, 6.55, 11.6, h0, h0 + 6.45), Pc)
salvar("rs_haste", cyl(2, 6.65, h0 + 12.8).fuse(cyl(4.5, 6, h0 + 14.45)).fuse(cyl(9.5, 2.5, h0 + 20.45)), Pc)
R = Pc.Rotation
info_rs = dict(piv=list(Pc.multVec(V(0, 0, h0 + 8.0))), ex=list(R.multVec(V(1, 0, 0))), ey=list(R.multVec(V(0, 1, 0))),
               n=list(R.multVec(V(0, 0, 1))), sx=list(Pc.multVec(V(-10.2, 0, h0 + 11.2))),
               sy=list(Pc.multVec(V(0, -10.2, h0 + 11.2))), sc=list(Pc.multVec(V(0, 11.6, h0 + 6.45))))
json.dump(info_rs, open(f"{OUT}/info_rs.json", "w"), indent=1)


# ---------- botões M12 (tampa, corpo, pinos e porca)
def m12():
    c = Part.makeCylinder(8, 2.3).fuse(Part.makeCylinder(6, 20, V(0, 0, -20)))
    return c.fuse(Part.makeBox(2.8, 6, 4, V(-1.4, -3, -24)))


for k, (tp, x, vv) in B.PAINEL_BOT.items():
    if tp == "M12":
        salvar(f"botao_{k}", m12(), B.painel_placement(x, vv, 0))
q, d = B.toco_topo()
salvar("botao_A", m12(), App.Placement(q, App.Rotation(V(0, 0, 1), d)))
salvar("botao_RB", m12(), B.rb_placement())

# ---------- motor 130 com peso excêntrico
m = MC.MOTOR
x, y = B.MOTOR_C
z0 = B.MOTOR_Z0
z1 = z0 + m["u1"] - m["u0"]
h = m["plano"] / 2
salvar("motor_corpo", Part.makeCylinder(m["D"] / 2, z1 - z0, V(x, y, z0)).common(Part.makeBox(2 * h, 40, z1 - z0, V(x - h, y - 20, z0))))
pz0, pz1 = z0 + m["peso"][0] - m["u0"], z0 + m["peso"][1] - m["u0"]
salvar("motor_eixo", Part.makeCylinder(1.0, pz1 - z1, V(x, y, z1)))
salvar("motor_peso", Part.makeCylinder(m["R_peso"] - 0.5, pz1 - pz0, V(x, y, pz0)).common(Part.makeBox(20, 20, pz1 - pz0, V(x - 10, y, pz0))))
salvar("motor_mais", Part.makeBox(2.5, 0.5, 4, V(x - 1.25, y + 4.5, z0 - 4)))
salvar("motor_menos", Part.makeBox(2.5, 0.5, 4, V(x - 1.25, y - 5.0, z0 - 4)))
json.dump(dict(eixo=[x, y], z=[z0, z1], peso=[pz0, pz1]), open(f"{OUT}/info_motor.json", "w"))

# ---------- MCP23017 (em cima, nas costas do cabo)
p = B.PLACAS["MCP23017"]
(y0, y1), (zz0, zz1), hx, px = p.get("y", B.PLACA_Y), p["z"], p["larg"] / 2, p.get("x", B.PLACA_X)
salvar("mcp_placa", Part.makeBox(2 * hx, y1 - y0, zz1 - zz0, V(px - hx, y0, zz0)))
salvar("mcp_chip", Part.makeBox(7.6, 2.0, 18.0, V(px - 3.8, y0 - 2.0, (zz0 + zz1) / 2 - 9)))
json.dump(dict(mcp=dict(x=[px - hx, px + hx], y=[y0, y1], z=[zz0, zz1])), open(f"{OUT}/info.json", "w"), indent=1)
print("ok")
