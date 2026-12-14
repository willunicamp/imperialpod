"""Reconstrói o documento ControlePod do zero. Uso dentro do FreeCAD:
    exec(open('/home/will/workspace/anakin/freecad/run.py').read()); rebuild(['base', ...])
"""
import sys, importlib
import FreeCAD as App
import Part

PROJ = "/home/will/workspace/anakin_v2"
sys.path.insert(0, PROJ + "/freecad")


def _reload():
    import lib_pd, params
    mods = [lib_pd, params]
    for n in ("build_base", "build_mecanismo", "build_alavanca", "build_manopla", "build_freio", "build_presilha", "build_manche", "build_esquerda", "montagem"):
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
    for g, mod in (("mecanismo", "build_mecanismo"), ("alavanca", "build_alavanca"), ("manopla", "build_manche"), ("freio", "build_freio"), ("presilha", "build_presilha"), ("esquerda", "build_esquerda")):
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
    y0, y1 = slot_from_shape(lev, int(sh.get("fwd_ang")), int(sh.get("rest_ang")), step)
    sh.set("slot_raw_Y0", f"{y0:.4f}"); sh.set("slot_raw_Y1", f"{y1:.4f}")
    doc.recompute()
    return y0, y1


TODOS = ["base", "mecanismo", "alavanca", "manopla", "presilha", "esquerda", "montagem"]


def exportar_stl(doc, pasta=PROJ + "/stl"):
    """Um STL por peça impressa: Bodies R (menos R00) e as peças L espelhadas. C* são compradas."""
    import Mesh, os, glob
    for f in glob.glob(pasta + "/*.stl"):
        os.remove(f)
    n = 0
    for o in doc.Objects:
        nome = o.Name
        if (o.TypeId == "PartDesign::Body" and nome[0] == "R" and not nome.startswith("R00")) or \
                (o.TypeId == "Part::Mirroring" and nome[0] == "L"):
            Mesh.export([o], f"{pasta}/{nome}.stl")
            n += 1
    return n
