"""Atualização por parte, sem janela (FreeCADCmd). Refaz só os grupos cujos scripts mudaram desde a última vez.

Terminal (prioridade baixa, sem travar o PC):
    nice -n 19 flatpak run --command=FreeCADCmd org.freecad.FreeCAD -c \
        "exec(open('/home/will/workspace/anakin_v6/freecad/atualizar.py').read()); atualizar()"

atualizar(forcar=None, tudo=False, stl=False)
    forcar: lista de grupos para refazer mesmo sem mudança (ex.: ["manopla"])
    tudo:   documento novo com todos os grupos (como o rebuild antigo)
    stl:    exporta os STL só das peças dos grupos refeitos (e dos espelhos L delas)

O que cada grupo usa está em GRUPOS (ver também DEPENDENCIAS.md). params.py e lib_pd.py valem para todos.
O estado (hash dos scripts e nomes dos objetos de cada grupo) fica em freecad/.cache/estado.json.
"""
import sys, os, json, hashlib, importlib, time

PROJ = "/home/will/workspace/anakin_v6"
FC = PROJ + "/freecad"
if FC not in sys.path:
    sys.path.insert(0, FC)
import FreeCAD as App

ARQ = PROJ + "/ControlePod.FCStd"
CACHE = FC + "/.cache"
ESTADO = CACHE + "/estado.json"

# grupo -> scripts de que depende (além de COMUNS). Ordem de construção = ORDEM.
GRUPOS = {
    "base": ["build_base"],
    "mecanismo": ["build_mecanismo"],
    "alavanca": ["build_alavanca"],
    "manopla": ["build_v6", "build_alpha", "build_manche", "build_sela", "build_manopla"],
    "presilha": ["build_presilha"],
    "esquerda": ["build_esquerda", "build_base", "build_manche", "build_manopla"],
}
ORDEM = ["base", "mecanismo", "alavanca", "manopla", "presilha", "esquerda"]
COMUNS = ["params", "lib_pd"]
MONTAGEM = ["montagem", "build_v6", "build_alpha"]   # a montagem posiciona os botões com funções do build_v6
# a fenda da tampa (base) é varrida com a alavanca R03: muda se a base ou a alavanca mudarem
FENDA = {"base", "alavanca"}


def _hash(mods):
    h = hashlib.sha1()
    for m in mods:
        if m == "params":                            # só os valores contam (mudar a função não refaz nada)
            import params
            importlib.reload(params)
            h.update(repr(params.PARAMS).encode())
            continue
        with open(f"{FC}/{m}.py", "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:16]


def _ler_estado():
    try:
        with open(ESTADO) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _gravar_estado(e):
    os.makedirs(CACHE, exist_ok=True)
    with open(ESTADO, "w") as f:
        json.dump(e, f, indent=1, ensure_ascii=False)


def _recarregar():
    mods = {}
    for n in COMUNS + sorted({m for g in GRUPOS.values() for m in g}) + ["montagem"]:
        m = importlib.import_module(n)
        importlib.reload(m)
        mods[n] = m
    return mods


def _remover(doc, nomes):
    """Remove objetos (em ordem inversa à de criação); ignora os que já não existem."""
    for n in reversed(nomes):
        o = doc.getObject(n)
        if o is None:
            continue
        try:
            doc.removeObject(n)
        except Exception as ex:                     # noqa: BLE001 - segue removendo o resto
            print("  não removeu", n, ex)


def _construir(M, doc, g):
    """Constrói um grupo e devolve os nomes de todos os objetos criados."""
    L = M["lib_pd"]
    antes = {o.Name for o in doc.Objects}
    if g == "base":
        bb = M["build_base"]
        c = bb.build_casca(); L.check(c)
        L.check(bb.build_bandeja(c)); L.check(bb.build_tampa(c))
    else:
        mod = {"mecanismo": "build_mecanismo", "alavanca": "build_alavanca", "manopla": "build_v6",
               "presilha": "build_presilha", "esquerda": "build_esquerda"}[g]
        for b in M[mod].build_all():
            L.check(b)
        if g == "manopla":                           # referências compradas (botões)
            for b in (M["build_manopla"].botao_m12(), M["build_manopla"].botao_m16()):
                L.check(b)
    return [o.Name for o in doc.Objects if o.Name not in antes]


def atualizar(forcar=None, tudo=False, stl=False):
    t0 = time.time()
    exec(open(FC + "/run.py").read(), globals())     # slot_from_shape, atualizar_fenda, exportar_stl, ...
    M = _recarregar()
    L = M["lib_pd"]
    est = _ler_estado()
    novo = tudo or not os.path.exists(ARQ) or "grupos" not in est
    hashes = {g: _hash(COMUNS + GRUPOS[g]) for g in ORDEM}
    h_mont = _hash(COMUNS + MONTAGEM)
    if novo:
        refazer = list(ORDEM)
        doc = App.newDocument("ControlePod")
        est = {"grupos": {}}
    else:
        refazer = [g for g in ORDEM if est["grupos"].get(g, {}).get("hash") != hashes[g] or g in (forcar or [])]
        doc = App.openDocument(ARQ)
    mont = novo or bool(refazer) or est.get("montagem") != h_mont
    print("grupos a refazer:", refazer or "nenhum", "| montagem:", "sim" if mont else "não")
    if not refazer and not mont:
        return doc

    sh = M["params"].criar_params(doc)
    if novo:
        sh.set("slot_raw_Y0", "-55.3053"); sh.set("slot_raw_Y1", "12.656")
    doc.recompute()
    L.init(doc)
    if mont:
        M["montagem"]._limpar(doc)
    for g in refazer:
        t = time.time()
        _remover(doc, est["grupos"].get(g, {}).get("nomes", []))
        nomes = _construir(M, doc, g)
        est["grupos"][g] = {"hash": hashes[g], "nomes": nomes}
        print(f"  {g}: {len(nomes)} objetos, {time.time() - t:.0f} s")
    doc.recompute()
    if mont:
        M["montagem"].montar(doc)
        est["montagem"] = h_mont
    if novo or FENDA & set(refazer) or "params" in (forcar or []):
        atualizar_fenda(doc)
    doc.recompute()
    _visibilidade(doc)
    doc.saveAs(ARQ)
    _gravar_estado(est)
    print(f"salvo {ARQ} em {time.time() - t0:.0f} s")
    if stl and refazer:
        nomes = {n for g in refazer for n in est["grupos"][g]["nomes"]}
        print("STL:", exportar_stl_parcial(doc, nomes))
    return doc


def _visibilidade(doc):
    """Sem janela as cores não são salvas, mas a visibilidade é: mostra só a montagem (as cores vêm da macro
    ImperialPod_cores, no menu Macro do FreeCAD)."""
    for o in doc.Objects:
        esconder = o.TypeId in ("PartDesign::Body", "Part::Mirroring", "Part::Feature", "App::Origin", "App::Line",
                                "App::Plane", "App::Point", "PartDesign::SubShapeBinder") \
            or o.TypeId.startswith("Sketcher") or o.TypeId.startswith("PartDesign::") or o.Label.startswith("txt_")
        if o.TypeId == "App::Link" or o.TypeId == "Part::Box":
            esconder = False
        o.Visibility = not esconder
    for o in doc.Objects:                            # o link de um Body mostra a ponta (Tip): ela fica visível
        if o.TypeId == "PartDesign::Body" and o.Tip:
            o.Tip.Visibility = True


def exportar_stl_parcial(doc, nomes, pasta=PROJ + "/stl"):
    """Como exportar_stl, mas só as peças R em `nomes` e os espelhos L delas (sem apagar os outros STL)."""
    import montagem
    alvo = {n for n in nomes if n[0] == "R" and not n.startswith("R00")}
    alvo |= {ln for ln, src in montagem.ESQUERDA.items() if src in nomes}
    feitos = {}
    for o in doc.Objects:
        if o.Name in alvo and o.TypeId in ("PartDesign::Body", "Part::Mirroring"):
            sub = f"{pasta}/{pasta_filamento(o.Name)}"
            os.makedirs(sub, exist_ok=True)
            feitos[o.Name] = _malha(_virada(o), f"{sub}/{o.Name}.stl")
    return feitos
