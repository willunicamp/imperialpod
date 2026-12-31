"""Exporta (sem janela) as peças usadas nas animações, no referencial do manche (x para fora, y para a frente, z para cima).
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v5/animacoes/build/exportar_pecas.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v5/freecad")
import FreeCAD as App
import Part, MeshPart
import build_alpha as BA

V = App.Vector
OUT = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
os.makedirs(OUT, exist_ok=True)


def salvar(nome, sh, fino=0.15):
    m = MeshPart.meshFromShape(Shape=sh, LinearDeflection=fino, AngularDeflection=0.3)
    m.write(f"{OUT}/{nome}.stl")


r12, r31 = BA.metades()
salvar("R12", r12, 0.25)
salvar("R31", r31, 0.25)
salvar("R18", BA.forma_gatilho_frente())
salvar("R17", BA.forma_gatilho())

# micro de mouse: corpo, pino (embaixo, no meio) e 3 terminais em cima
(x, y, z), (a, b, c) = BA.KW11["c"], BA.KW11["corpo"]
salvar("micro_corpo", Part.makeBox(a, b, c, V(x - a / 2, y - b / 2, z - c / 2)))
PINO = dict(lx=1.8, ly=2.4, saida=0.6)
pino = Part.makeBox(PINO["lx"], PINO["ly"], PINO["saida"] + 1.0,
                    V(x - PINO["lx"] / 2, y - PINO["ly"] / 2, z - c / 2 - PINO["saida"]))
salvar("micro_pino", pino)
TERM = {"COM": -5.1, "NF": 0.0, "NA": 5.1}           # ordem a conferir com o multímetro
for k, dx in TERM.items():
    salvar(f"micro_{k}", Part.makeBox(0.6, 3.2, 3.5, V(x + dx - 0.3, y - 1.6, z + c / 2)))

# eixo M3 do gatilho da frente
yp, zp = BA.GAT_F["piv"]
salvar("eixo_R18", Part.makeCylinder(1.5, 16, V(-8, yp, zp), V(1, 0, 0)))

# MCP23017 em pé nas costas do cabo (face dos componentes para trás)
p = BA.PLACAS["MCP23017"]
(y0, y1), (z0, z1), hx = BA.PLACA_Y, p["z"], p["larg"] / 2
salvar("mcp_placa", Part.makeBox(2 * hx, y1 - y0, z1 - z0, V(-hx, y0, z0)))
salvar("mcp_chip", Part.makeBox(7.6, 2.0, 18.0, V(-3.8, y0 - 2.0, (z0 + z1) / 2 - 9)))

# ângulo em que o braço encosta no pino, e quanto o pino entra no corpo no fim do curso
contato = None
for i in range(0, 61):
    ang = -0.5 * i
    g = BA.env_gatilho_frente(ang)
    if g.common(pino).Volume > 1e-4:
        contato = ang
        break
info = dict(piv=[0, yp, zp], contato=contato, pino=PINO, corpo=[x, y, z, a, b, c], term=TERM,
            mcp=dict(x=[-hx, hx], y=[y0, y1], z=[z0, z1]))
with open(f"{OUT}/info.json", "w") as f:
    json.dump(info, f, indent=1)
print("contato", contato)
