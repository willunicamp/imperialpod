"""Reconstrói o documento ControlePod do zero. Uso dentro do FreeCAD:
    exec(open('/home/will/workspace/anakin/freecad/run.py').read()); rebuild(['base', ...])
"""
import sys, importlib
import FreeCAD as App
import Part

PROJ = "/home/will/workspace/anakin_v6"
sys.path.insert(0, PROJ + "/freecad")


def _reload():
    import lib_pd, params
    mods = [lib_pd, params]
    for n in ("build_base", "build_mecanismo", "build_alavanca", "build_manopla", "build_presilha", "build_manche", "build_sela", "build_alpha", "build_v6", "build_esquerda", "montagem"):
        try:
            mods.append(importlib.import_module(n))
        except ModuleNotFoundError:
            pass
    for m in mods:
        importlib.reload(m)
    return {m.__name__: m for m in mods}


def slot_from_shape(lever0, a0=-50, a1=10, step=5):
    """Varre a alavanca (posição 0°) e devolve o y mínimo e máximo no plano do topo (z 51–61)."""
    slab = Part.makeBox(400, 400, 10, App.Vector(-200, -200, 51))
    ys = []
    for a in range(a0, a1 + 1, step):
        s = lever0.copy()
        s.rotate(App.Vector(0, -40, 34), App.Vector(1, 0, 0), a)
        bb = s.common(slab).BoundBox
        if bb.YLength > 0:
            ys += [bb.YMin, bb.YMax]
    return min(ys), max(ys)


def rebuild(groups):
    M = _reload()
    L = M["lib_pd"]
    if "ControlePod" in App.listDocuments():
        App.closeDocument("ControlePod")
    doc = App.newDocument("ControlePod")
    sh = M["params"].criar_params(doc)
    # valores iniciais da fenda, da alavanca de referência (atualizar_fenda recalcula com R03)
    sh.set("slot_raw_Y0", "-55.3053"); sh.set("slot_raw_Y1", "12.656")
    doc.recompute()
    L.init(doc)
    out = {}
    if "base" in groups:
        bb = M["build_base"]
        c = bb.build_casca(); L.check(c)
        out["R01"] = bb.build_bandeja(c); L.check(out["R01"])
        out["R02"] = bb.build_tampa(c); L.check(out["R02"])
    for g, mod in (("mecanismo", "build_mecanismo"), ("alavanca", "build_alavanca"), ("manopla", "build_v6"), ("presilha", "build_presilha"), ("esquerda", "build_esquerda")):
        if g in groups:
            for b in M[mod].build_all():
                L.check(b)
            if g == "manopla":                       # referências compradas (botões) continuam em build_manopla
                for b in (M["build_manopla"].botao_m12(), M["build_manopla"].botao_m16()):
                    L.check(b)
    if "montagem" in groups:
        M["montagem"].montar(doc)
    doc.recompute()
    return doc


def atualizar_fenda(doc, step=5):
    """Recalcula slot_raw_Y0/Y1 varrendo R03 de fwd_ang a rest_ang (como no script) e recomputa a tampa."""
    sh = doc.Params
    lev = doc.getObject("R03_alavanca_braco").Shape
    # v5: só a faixa x da parte reta passa pela tampa (o topo, mais baixo e dobrado para dentro, varre por cima da
    # tampa inclinada; a varredura plana em z 51–61 o contaria como se a tampa fosse reta)
    x0, x1 = float(sh.get("arm_X0")) - 0.5, float(sh.get("arm_X1")) + 0.5
    lev = lev.common(Part.makeBox(x1 - x0, 1000, 1000, App.Vector(x0, -500, -500)))
    y0, y1 = slot_from_shape(lev, int(sh.get("fwd_ang")), int(sh.get("rest_ang")), step)
    sh.set("slot_raw_Y0", f"{y0:.4f}"); sh.set("slot_raw_Y1", f"{y1:.4f}")
    doc.recompute()
    return y0, y1


TODOS = ["base", "mecanismo", "alavanca", "manopla", "presilha", "esquerda", "montagem"]


# posição de impressão: giro que põe a face certa na mesa (as outras peças saem como modeladas)
VIRAR = {"13": ((1, 0, 0), 180), "12": ((1, 0, 0), 180), "14": ((1, 0, 0), 180), "33": ((1, 0, 0), 180)}


def _malha(shape, caminho):
    import MeshPart
    s = shape.copy()
    pts = [p.z for p in s.tessellate(0.1)[0]]
    s.translate(App.Vector(0, 0, -min(pts)))
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.25, Relative=False)
    m.write(caminho)
    b = m.BoundBox
    ok = m.isSolid() and not m.hasNonManifolds() and not m.hasSelfIntersections()
    return ok, tuple(round(x, 1) for x in (b.XLength, b.YLength, b.ZLength))


import math


def _orientar(cod, shape):
    """Peça (código de 2 dígitos) -> posição de impressão. v5: as peças do manche estão no referencial da manopla
    (inclinadas); voltam ao referencial do manche e deitam na face de corte / na face plana."""
    import build_v6 as A
    V = App.Vector
    s = shape.copy()
    if cod in ("12", "31", "17", "18", "42", "44"):
        s.transformShape(A.manche_para_manopla().inverse().toMatrix())
    if cod == "18":
        s.rotate(V(), V(1, 0, 0), 90)            # tampinha do RB: aba na mesa
    elif cod in ("12", "17"):
        s.rotate(V(), V(0, 1, 0), 90)            # face de corte (x = 0) para baixo; gatilhos deitados de lado
    elif cod == "31":
        s.rotate(V(), V(0, 1, 0), -90)
    elif cod == "40":
        s.rotate(V(), V(1, 0, 0), 90)            # deitado na face de fora da bochecha de trás
    elif cod == "41":
        s.rotate(V(), A._ext_dir().cross(V(0, 0, -1)).normalize(), 180 - math.degrees(math.acos(A._ext_dir().z)))   # rosca na vertical, topo na mesa
    elif cod == "43":
        s.rotate(V(), V(1, 0, 0), -90)           # face que encosta no garfo para baixo
    elif cod in VIRAR:
        eixo, ang = VIRAR[cod]
        s.rotate(V(), V(*eixo), ang)
    return s


def _virada(o):
    if o.TypeId == "Part::Mirroring":            # orienta a peça de origem e espelha em x (z continua igual)
        s = _orientar(o.Name[1:3], o.Source.Shape)
        return s.mirror(App.Vector(), App.Vector(1, 0, 0))
    return _orientar(o.Name[1:3], o.Shape)


# material e cor de cada peça (código de 2 dígitos) -> pasta stl/<material>/<cor>/
FILAMENTO = {
    "PETG/cinza_chumbo": ("03",),                                            # alavancas
    "PETG/preto": ("07", "11", "12", "19", "20", "21", "22", "31",          # manches, presilhas, knobs
                   "40", "41", "42", "43", "44"),                           # v5: extensão em Z (o cinza chumbo não dá)
    "PETG/branco": ("04", "05", "06", "08", "09", "10", "16", "33"),         # mecânica escondida
    "PLA/preto": ("01", "02"),                                               # bandejas e tampas das bases
    "PLA/cinza_escuro": ("13", "14", "18", "25", "27"),                      # painéis, console, moldura, chapéu, tampinha do RB
    "PLA/vermelho": ("17", "26"),                                            # gatilho, tampa de ignição
}


def pasta_filamento(nome):
    for sub, cods in FILAMENTO.items():
        if nome[1:3] in cods:
            return sub
    return "sem_cor"


def exportar_stl(doc, pasta=PROJ + "/stl"):
    """Um STL por peça impressa: Bodies R (menos R00) e as peças L espelhadas, apoiados em z = 0. C* são compradas.
    Cada uma vai para stl/<material>/<cor>/ conforme FILAMENTO."""
    import os, glob
    for f in glob.glob(pasta + "/*.stl") + glob.glob(pasta + "/P*/*/*.stl") + glob.glob(pasta + "/sem_cor/*.stl"):
        os.remove(f)
    n = {}
    for o in doc.Objects:
        nome = o.Name
        if (o.TypeId == "PartDesign::Body" and nome[0] == "R" and not nome.startswith("R00")) or \
                (o.TypeId == "Part::Mirroring" and nome[0] == "L"):
            sub = f"{pasta}/{pasta_filamento(nome)}"
            os.makedirs(sub, exist_ok=True)
            n[nome] = _malha(_virada(o), f"{sub}/{nome}.stl")
    return n


def exportar_teste(doc, pasta=PROJ + "/stl/teste_gatilho"):
    """Pedaço da cabeça em volta do gatilho (as duas metades), para testar mola, pino, sensor e folgas."""
    import os
    os.makedirs(pasta, exist_ok=True)
    caixa = Part.makeBox(45, 48, 120, App.Vector(-40, 20, -60))       # u 95..140, f 20..68
    n = {}
    for nome in ("R12_manopla", "R31_manopla_cima"):
        s = doc.getObject(nome).Shape.common(caixa)
        s = max(s.Solids, key=lambda x: x.Volume).copy()
        if nome[1:3] in VIRAR:
            s.rotate(App.Vector(), App.Vector(1, 0, 0), 180)
        n[nome] = _malha(s, f"{pasta}/teste_{nome}.stl") + (round(s.Volume / 1000, 1),)
    o = doc.getObject("R17_gatilho")
    s = o.Shape.copy()
    n["R17"] = _malha(s, f"{pasta}/teste_R17_gatilho.stl") + (round(s.Volume / 1000, 1),)
    return n
