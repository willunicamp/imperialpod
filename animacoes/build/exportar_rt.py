"""Peças da animação do RT (gatilho analógico), no referencial do manche. Usa a casca em cache.
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v5/animacoes/build/exportar_rt.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v5/freecad")
import FreeCAD as App
import Part, MeshPart
import build_alpha as BA

V = App.Vector
OUT = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
os.makedirs(OUT, exist_ok=True)


def salvar(nome, sh, fino=0.1):
    MeshPart.meshFromShape(Shape=sh, LinearDeflection=fino, AngularDeflection=0.3).write(f"{OUT}/{nome}.stl")


yp, zp = BA.GAT["piv"]
xi, zi = BA.GAT_IMA
ca, ap = BA.GAT_CAUDA, BA.GAT_APOIO
yc = yp + ca["y"][1]                           # frente da cauda
salvar("ima", Part.makeCylinder(2.0, 2.0, V(xi, yc - 2.0, zp + zi), V(0, 1, 0)))
ys0 = yp + ap["y"][0] + 0.8                    # face do SS49E voltada para o ímã (atrás de 0,8 mm de pele)
salvar("ss49e", Part.makeBox(4.0, 1.5, 3.0, V(xi - 2.0, ys0, zp + zi - 1.5)))
PERNAS = {"VCC": 1.27, "GND": 0.0, "OUT": -1.27}
for k, dx in PERNAS.items():
    salvar(f"ss49e_{k}", Part.makeBox(0.45, 0.4, 12.0, V(xi + dx - 0.22, ys0 + 0.55, zp + zi + 1.5)))
salvar("R17", BA.forma_gatilho())
_m = BA.metades()
salvar("R12", _m[0], 0.2); salvar("R31", _m[1], 0.2)
salvar("eixo_R17", Part.makeCylinder(1.5, 16, V(-8, yp, zp), V(1, 0, 0)))

p = BA.PLACAS["ADS1115"]
(y0, y1), (z0, z1), hx = BA.PLACA_Y, p["z"], p["larg"] / 2
salvar("ads_placa", Part.makeBox(2 * hx, y1 - y0, z1 - z0, V(-hx, y0, z0)))
salvar("ads_chip", Part.makeBox(5.0, 1.2, 5.0, V(-2.5, y0 - 1.2, (z0 + z1) / 2 - 2.5)))

# batente: primeiro ângulo (apertando = negativo) em que a lâmina encosta na casca
sh = BA.casca_cache()
repouso = BA.env_gatilho(0).common(sh).Volume
print("R17 válido", BA.forma_gatilho().isValid(), "sólidos", len(BA.forma_gatilho().Solids), "casca", sh.isValid(), len(sh.Solids))
fim = None
for i in range(1, 61):
    ang = -0.5 * i
    if BA.env_gatilho(ang).common(sh).Volume > 0.01:
        fim = ang + 0.5
        break
info = dict(piv=[0, yp, zp], fim=fim, repouso_colisao=repouso,
            ima=dict(x=xi, y_face=yc, z=zp + zi, r=2.0, L=2.0),
            sensor=dict(x=xi, y_face=ys0, z=zp + zi, elem=ys0 + 0.5),
            torcao=BA.GAT_TORCAO,
            ads=dict(x=[-hx, hx], y=[y0, y1], z=[z0, z1]))
with open(f"{OUT}/info_rt.json", "w") as f:
    json.dump(info, f, indent=1)
print("RT fim de curso", fim, "colisão em repouso", round(repouso, 3))
