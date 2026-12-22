"""Interferência da alavanca com a base em vários ângulos, usando a própria montagem
(muda Params.lever_ang e lê as formas dos Links)."""
import FreeCAD as App

FIXAS = ["M_R02", "M_R04", "M_R05", "M_R09", "M_R10", "M_R06a", "M_R06b", "M_R01", "M_R08", "M_R07", "M_R19", "M_R20", "M_R21", "M_R22_0", "M_R22_1", "M_R22_2", "M_C01_RESET"]
MOVEIS = ["M_R03", "M_R12", "M_R31", "M_R13", "M_C03_RS", "M_C01_Y", "M_C01_B", "M_C01_X", "M_C01_A", "M_C02_RB", "M_C01_MENU", "M_R17", "M_R33", "M_C10_D"]


def forma_global(obj):
    """Forma do objeto no referencial do documento (inclui o Placement de todos os App::Part pais)."""
    s = obj.Shape.copy()
    o = obj
    while True:
        pais = [p for p in o.InList if p.TypeId == "App::Part"]
        if not pais:
            return s
        o = pais[0]
        s.Placement = o.Placement.multiply(s.Placement)


FIXAS_E = [n.replace("M_R", "M_L") for n in FIXAS if n != "M_C01_RESET"] + ["M_L25", "M_L26", "M_C02_GUIA", "M_C05_MODO"]
MOVEIS_E = ["M_L03", "M_L12", "M_L31", "M_L13", "M_C03_LS", "M_C04_DPAD", "M_L27", "M_C01_E1", "M_C01_E2", "M_C02_LB", "M_C01_VIEW", "M_L17", "M_L33", "M_C10_E"]


def varrer(doc, angulos, moveis=MOVEIS, fixas=FIXAS, tol=1e-3, param="lever_ang"):
    sh = doc.Params
    orig = sh.get(param)
    fixed = {n: forma_global(doc.getObject(n)) for n in fixas if doc.getObject(n)}
    moveis = [m for m in moveis if doc.getObject(m)]
    linhas = []
    try:
        for a in angulos:
            sh.set(param, str(a))
            doc.recompute()
            for m in moveis:
                ms = forma_global(doc.getObject(m))
                for n, fs in fixed.items():
                    if not ms.BoundBox.intersect(fs.BoundBox):
                        continue
                    vol = ms.common(fs).Volume
                    dist = ms.distToShape(fs)[0] if vol < tol else 0.0
                    linhas.append((a, m, n, vol, dist))
    finally:
        sh.set(param, str(orig))
        doc.recompute()
    return linhas
