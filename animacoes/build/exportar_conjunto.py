"""Malhas do conjunto inteiro (as duas unidades) para a animação de movimentos, separadas pelo que se move junto:
base (fixa), alavanca (gira no eixo M8 da base), cotovelo + manche (gira no eixo do garfo: inclinação) e manche
(gira no colar). Calcula também os limites da inclinação por colisão.
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v6/animacoes/build/exportar_conjunto.py').read())"
"""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App
import Part, MeshPart
import lib_pd as L

V = App.Vector
OUT = "/home/will/workspace/anakin_v6/animacoes/build/malhas_conj"
os.makedirs(OUT, exist_ok=True)
doc = App.openDocument("/home/will/workspace/anakin_v6/ControlePod.FCStd")
L.init(doc)
import build_v6 as B
import build_alpha as BA
sp = doc.Params
orig = (sp.get("lever_ang"), sp.get("lever_ang_E"))
sp.set("lever_ang", "0"); sp.set("lever_ang_E", "0"); doc.recompute()


def forma_global(obj):
    s = obj.Shape.copy()
    o = obj
    while True:
        pais = [p for p in o.InList if p.TypeId == "App::Part"]
        if not pais:
            return s
        o = pais[0]
        s.Placement = o.Placement.multiply(s.Placement)


MANCHE = ("12", "31", "17", "13", "33", "C03", "C01_B", "C01_X", "C01_A", "C01_RB", "C01_E1", "C01_E2", "C01_Y", "C01_LB", "C10")
grupos = {}
for o in doc.Objects:
    if o.TypeId != "App::Link" or not o.Name.startswith("M_"):
        continue
    pais = [p.Name for p in o.InList if p.TypeId == "App::Part"]
    E = "Unidade_Esquerda" in pais or "Conjunto_Alavanca_E" in pais
    lado = "E" if (E or o.Name.startswith("M_L")) else "D"
    if o.Name in ("M_C01_SELECT", "M_C04_DPAD", "M_L27", "M_C02_GUIA", "M_C05_MODO", "M_L25", "M_L26"):
        lado = "E"
    movel = any(p.startswith("Conjunto_Alavanca") for p in pais)
    nome = o.Name[2:]
    if not movel:
        g = "base"
    elif nome[1:] in ("03", "40", "43"):
        g = "alavanca"
    elif nome[1:] in ("41", "42"):  # R44 (aba) vai com o manche
        g = "cotovelo"
    else:
        g = "manche"
    if nome[1:] in ("17",):
        g = "gatilho"
    try:
        s = forma_global(o)
        if s.isNull() or s.Volume < 1e-3:
            continue
    except Exception as e:
        print("pulou", o.Name, e)
        continue
    grupos.setdefault(f"{g}_{lado}", []).append((o.Name, s))

for k, lst in (grupos.items() if not os.environ.get("SO_LIMITES") else []):
    for n, s in lst:
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.25, AngularDeflection=0.4).write(f"{OUT}/{k}__{n}.stl")
print({k: len(v) for k, v in grupos.items()})

# eixos (lado direito; o esquerdo é o espelho em x da unidade deslocada de -unit_dx)
P = V(L.val("arm_X0 + arm_dX - grip_L"), L.val("piv_Y + head_Y"), L.val("piv_Z + head_Z"))
ep = BA.ext_para_manopla()
cot = P + ep.Base + BA.cotovelo_c()
pm = BA.manche_para_manopla()
m_o = P + pm.Base
m_d = pm.Rotation.multVec(V(0, 0, 1))
info = dict(piv=[0, L.val("piv_Y"), L.val("piv_Z")], unit_dx=L.val("unit_dx"), cot=list(cot), manche_o=list(m_o),
            manche_d=list(m_d), inclina=BA.EXT["inclina"], passo=360.0 / BA.EXT["dentes"], frente=L.val("fwd_ang"), tras=10.0)

# limites da inclinação: manche + cotovelo girando no eixo do garfo, contra alavanca/braço e base (alavanca a 0, -50 e +10)
mov = [s for k in ("cotovelo_D", "manche_D", "gatilho_D") for _, s in grupos.get(k, [])]
fix_alav = [s for _, s in grupos["alavanca_D"]]
fix_base = [s for _, s in grupos["base_D"]]
movel = Part.makeCompound(mov)
res = {}
for incl in (range(-60, 91, 10) if not os.environ.get("SO_LIMITES") else (-60, -50, -40, -30, 35, 40)):
    d = incl - BA.EXT["inclina"]
    m = movel.copy()
    m.rotate(cot, V(0, 1, 0), -d)
    col = 0.0
    for f in fix_alav:
        if m.BoundBox.intersect(f.BoundBox):
            col += sum(so.common(f).Volume for so in m.Solids if so.BoundBox.intersect(f.BoundBox))
    colb = {}
    for la in (0, L.val("fwd_ang"), 10):
        mm = m.copy(); mm.rotate(V(0, L.val("piv_Y"), L.val("piv_Z")), V(1, 0, 0), la)
        colb[la] = round(sum(so.common(f).Volume for so in mm.Solids for f in fix_base if so.BoundBox.intersect(f.BoundBox)), 1)
    zt = max(so.BoundBox.ZMax for so in m.Solids)
    res[incl] = dict(alavanca=round(col, 1), base=colb, topo=round(zt, 1))
    print("inclina", incl, res[incl])
info["varredura"] = res
json.dump(info, open(f"{OUT}/info{os.environ.get('SO_LIMITES', '')}.json", "w"), indent=1)
sp.set("lever_ang", str(orig[0])); sp.set("lever_ang_E", str(orig[1])); doc.recompute()
print("ok")
