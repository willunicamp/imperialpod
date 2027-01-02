"""Montagem com App::Link das duas unidades.
Direita: peças R no referencial do documento; a alavanca e o que gira com ela ficam no App::Part
'Conjunto_Alavanca' (giro em torno de (piv_Y, piv_Z) por Params.lever_ang).
Esquerda: App::Part 'Unidade_Esquerda' em x = -unit_dx. As peças L são Part::Mirroring (espelho em X)
das peças R, ou das variantes E quando a esquerda é diferente; as posições usam x -> -x e os giros em
torno de Y e Z trocam de sinal (giros em torno de X não mudam)."""
import FreeCAD as App
import lib_pd as L

V = App.Vector
import build_v6 as MC            # v6: manche imperial (corpo octogonal + cabeça compacta) + extensão em Z da v5

COLORS = {
    "R01": (0.55, 0.60, 0.65), "R02": (0.80, 0.78, 0.72), "R03": (0.85, 0.45, 0.15),
    "R04": (0.25, 0.55, 0.80), "R05": (0.25, 0.55, 0.80), "R06": (0.9, 0.9, 0.2),
    "R07": (0.6, 0.2, 0.7), "R08": (0.6, 0.2, 0.7), "R09": (0.2, 0.7, 0.4),
    "R10": (0.9, 0.2, 0.2), "R11": (0.2, 0.7, 0.4), "R12": (0.20, 0.36, 0.62),
    "R13": (0.12, 0.12, 0.13),
    "C01": (0.85, 0.85, 0.88), "C02": (0.85, 0.15, 0.15), "R19": (0.2, 0.45, 0.75), "R20": (0.2, 0.7, 0.4),
    "R21": (0.15, 0.15, 0.15), "R22": (0.2, 0.45, 0.75), "R17": (0.85, 0.15, 0.15), "R18": (0.25, 0.25, 0.28),
    "R25": (0.25, 0.25, 0.28), "R26": (0.85, 0.15, 0.15), "R27": (0.25, 0.25, 0.28),
    "C03": (0.15, 0.15, 0.15), "C04": (0.15, 0.15, 0.15), "C05": (0.75, 0.75, 0.78),
    # v2 - paleta "império" no manche: preto, cinza, detalhes em vermelho/verde/azul
    "R14": (0.50, 0.51, 0.53), "C06": (0.90, 0.12, 0.10), "C07": (0.15, 0.80, 0.30), "C08": (0.15, 0.40, 0.95),
}
COLORS.update({"R18": (0.36, 0.37, 0.39), "R40": (0.36, 0.37, 0.39), "R41": (0.36, 0.37, 0.39), "R42": (0.17, 0.18, 0.19), "R44": (0.17, 0.18, 0.19), "R43": (0.06, 0.06, 0.07)})
COLORS.update({"R12": (0.06, 0.06, 0.07), "R31": (0.06, 0.06, 0.07), "R33": (0.36, 0.37, 0.39), "R13": (0.45, 0.46, 0.48), "R17": (0.75, 0.10, 0.10),
               "C01": (0.62, 0.63, 0.66), "C03": (0.08, 0.08, 0.09), "R27": (0.30, 0.31, 0.33)})
# v2 - paleta "império" no conjunto todo: preto e cinzas, acentos vermelho/verde/azul
_PRETO, _GRAFITE, _CINZA, _CINZA_CL, _METAL = (0.06, 0.06, 0.07), (0.17, 0.18, 0.19), (0.36, 0.37, 0.39), \
    (0.55, 0.56, 0.58), (0.72, 0.73, 0.75)
COLORS.update({
    "R01": _PRETO, "R02": _GRAFITE, "R03": _CINZA, "R04": _CINZA_CL, "R05": _CINZA_CL, "R06": _METAL,
    "R16": _METAL, "R07": _PRETO, "R08": _CINZA, "R09": _CINZA, "R10": (0.10, 0.35, 0.80), "R11": _PRETO,
    "C09": _METAL, "R19": _PRETO, "R20": _CINZA, "R21": _GRAFITE, "R22": _CINZA, "R25": _CINZA, "R26": (0.75, 0.10, 0.10),
    "C02": (0.80, 0.12, 0.10), "C05": _METAL,
})
# cor própria por link (botões de face com acento colorido)
COR_LINK = {"M_C01_A": (0.15, 0.70, 0.30), "M_C01_B": (0.85, 0.12, 0.10), "M_C01_POL": (0.85, 0.12, 0.10),
            "M_C01_X": (0.15, 0.40, 0.90), "M_C01_Y": (0.95, 0.75, 0.10)}

# peça da esquerda -> origem (variante E se existir, senão a peça R)
ESQUERDA = {
    "L01_base_bandeja": "E01_base_bandeja", "L02_base_tampa": "E02_base_tampa",
    "L03_alavanca_braco": "R03_alavanca_braco", "L04_mancal_externo": "R04_mancal_externo",
    "L05_mancal_interno": "R05_mancal_interno", "L06_bucha_interna": "R06_bucha_interna",
    "L16_bucha_externa": "R16_bucha_externa",
    "L07_tampa_do_ima": "R07_tampa_do_ima", "L08_suporte_sensor": "R08_suporte_sensor",
    "L09_bloco_friccao": "R09_bloco_friccao", "L10_pastilha_friccao": "R10_pastilha_friccao",
    "L11_knob_friccao": "R11_knob_friccao", "L12_manopla": "R12_manopla", "L31_manopla_cima": "R31_manopla_cima",
    "L13_painel": "R13_painel",
    "L17_gatilho": "R17_gatilho",
    "L40_ext_braco": "R40_ext_braco", "L41_ext_cotovelo": "R41_ext_cotovelo",
    "L42_ext_colar": "R42_ext_colar", "L43_ext_manipulo": "R43_ext_manipulo",
    "L44_aba_pe": "R44_aba_pe",
    "L19_presilha": "R19_presilha", "L20_presilha_manipulo": "R20_presilha_manipulo",
    "L21_presilha_sapata": "R21_presilha_sapata", "L22_calco_pe_x3": "R22_calco_pe_x3",
    "L25_ignicao_moldura": "E25_ignicao_moldura", "L26_ignicao_tampa": "E26_ignicao_tampa",
    "L27_chapeu_dpad": "E27_chapeu_dpad",
}


def cor(name, link=None):
    if link in COR_LINK:
        return COR_LINK[link]
    k = name[:3]
    if k[0] in "LE":
        k = "R" + k[1:]
    return COLORS.get(k, (0.7, 0.7, 0.7))


def _link(doc, parent, name, target, base=(0, 0, 0), rot=None):
    if target is None:
        return None
    lk = doc.addObject("App::Link", name)
    lk.LinkedObject = target
    lk.Placement = App.Placement(V(*[L.val(c) for c in base]), rot or App.Rotation())
    L.set_base(lk, base)
    parent.addObject(lk)
    if App.GuiUp:
        vo = lk.ViewObject
        vo.OverrideMaterial = True
        m = vo.ShapeAppearance[0]
        m.DiffuseColor = cor(target.Name, name)
        vo.ShapeAppearance = [m]
    return lk


def _limpar(doc):
    for nome in ("Montagem", "Pecas_esquerda"):
        old = doc.getObject(nome)
        if not old:
            continue
        todos, pilha = [], [old]
        while pilha:
            o = pilha.pop()
            todos.append(o)
            if hasattr(o, "Group"):
                pilha += list(o.Group)
        for o in reversed(todos):
            if o.TypeId in ("App::Link", "App::Part", "App::DocumentObjectGroup", "Part::Box", "Part::Mirroring"):
                doc.removeObject(o.Name)


def espelhar(doc):
    """Cria as peças L (Part::Mirroring) a partir das R/E."""
    grp = doc.addObject("App::DocumentObjectGroup", "Pecas_esquerda")
    for nome, src in ESQUERDA.items():
        s = doc.getObject(src)
        if s is None:
            continue
        m = doc.addObject("Part::Mirroring", nome)
        m.Label = nome
        m.Source = s
        m.Normal = V(1, 0, 0)
        m.Base = V(0, 0, 0)
        grp.addObject(m)
        if App.GuiUp:
            m.ViewObject.Visibility = False
    return grp


def _unidade(doc, g, lado):
    """Monta uma unidade. lado 'R' (direita) ou 'L' (esquerda, espelhada)."""
    E = lado == "L"
    gb = doc.getObject

    def src(nome):                       # peça R/E -> objeto do lado certo (L pelo número)
        if not E:
            return gb(nome)
        ln = next((k for k in ESQUERDA if k[1:3] == nome[1:3]), None)
        return gb(ln) if ln else None

    def X(e):                            # coordenada x do lado certo
        return f"-({e})" if E else e

    def P(x, y=0, z=0):
        return (X(x), y, z)

    def rot(axis, ang):                  # espelho em X: giros em Y e Z trocam de sinal
        if E and axis != (1, 0, 0):
            ang = -ang
        return App.Rotation(V(*axis), ang)

    t = "M_L" if E else "M_R"
    if E:
        cont = doc.addObject("App::Part", "Unidade_Esquerda")
        g.addObject(cont)
        cont.Placement = App.Placement(V(-L.val("unit_dx"), 0, 0), App.Rotation())
        cont.setExpression(".Placement.Base.x", "-Params.unit_dx")
    else:
        cont = g

    for n in ("01", "02", "04", "05", "08", "09", "10"):
        nome = {"01": "R01_base_bandeja", "02": "R02_base_tampa", "04": "R04_mancal_externo",
                "05": "R05_mancal_interno", "08": "R08_suporte_sensor", "09": "R09_bloco_friccao",
                "10": "R10_pastilha_friccao"}[n]
        _link(doc, cont, t + n, src(nome))
    _link(doc, cont, t + "06a", src("R06_bucha_interna"), P("hub_X0 - spacer_T", "piv_Y", "piv_Z"), rot((0, 1, 0), 90))
    _link(doc, cont, t + "06b", src("R16_bucha_externa"), P("hub_X1", "piv_Y", "piv_Z"), rot((0, 1, 0), 90))
    # rolamentos 6802 (2 no mancal externo, 1 no interno)
    for i, x in enumerate(("brgR_x1 - brg_W", "brgR_x1 - 2 * brg_W", "brgL_x0")):
        _link(doc, cont, f"M_C09_{t[-1]}{i}", gb("C09_rolamento_6802"), P(x, "piv_Y", "piv_Z"), rot((0, 1, 0), 90))
    _link(doc, cont, t + "07", src("R07_tampa_do_ima"), P(12, "piv_Y", "piv_Z"), rot((0, 1, 0), 90))
    _link(doc, cont, t + "11", src("R11_knob_friccao"), P("fric_X", "-base_D / 2 - 1", "piv_Z"), rot((1, 0, 0), 90))

    # presilha de mesa e calços (a base fica clamp_tp acima da mesa)
    _link(doc, cont, t + "19", src("R19_presilha"))
    _link(doc, cont, t + "21", src("R21_presilha_sapata"), P("clamp_cx", "clamp_pad_y", "-clamp_tp - desk_T - clamp_pad_H"))
    _link(doc, cont, t + "20", src("R20_presilha_manipulo"),
          P("clamp_cx", "clamp_pad_y", "-clamp_tp - desk_T - clamp_pad_H + 4 - clamp_screw_L - clamp_knob_H"))
    for i, (x, y) in enumerate((("-feet_XY", "feet_XY"), ("feet_XY", "feet_XY"), ("-feet_XY", "-feet_XY"))):
        _link(doc, cont, f"{t}22_{i}", src("R22_calco_pe_x3"), P(x, y, "-clamp_tp"))

    if not E:                                             # reset do Pro Micro: M12 na lateral direita
        _link(doc, cont, "M_C01_RESET", gb("C01_botao_M12"), P("base_W / 2", "reset_Y", "reset_Z"), rot((0, 1, 0), 90))
        _link(doc, cont, "M_C01_START", gb("C01_botao_M12"), P("bs_X", "bs_Y", "base_H"))
    else:                                                 # v5: SELECT e D-pad no topo da base esquerda
        _link(doc, cont, "M_C01_SELECT", gb("C01_botao_M12"), P("bs_X", "bs_Y", "base_H"))
        _link(doc, cont, "M_C04_DPAD", gb("C04_chave_5vias"), P("bd_X", "bd_Y", "base_H"))
        _link(doc, cont, "M_L27", src("E27_chapeu_dpad"), P("bd_X", "bd_Y", "base_H"))
    if E:
        # botão Xbox (M16 vermelho) sob a tampa de ignição, View (M12) e chave de modo
        _link(doc, cont, "M_C02_GUIA", gb("C02_botao_M16"), P("stick_X", "stick_Y", "base_H"))
        _link(doc, cont, "M_C05_MODO", gb("C05_chave_modo"), P("mode_X", "mode_Y", "base_H"))
        _link(doc, cont, "M_L25", src("E25_ignicao_moldura"))
        a = "Params.ign_ang"
        y0, z0 = "(stick_Y + 14)", "(base_H + 7)"
        lk = _link(doc, cont, "M_L26", src("E26_ignicao_tampa"), (0, 0, 0), App.Rotation(V(1, 0, 0), L.val("ign_ang")))
        if lk:
            lk.setExpression(".Placement.Rotation.Angle", a)
            lk.setExpression(".Placement.Base.y", L.X(f"{y0} - ({y0} * cos({a}) - {z0} * sin({a}))"))
            lk.setExpression(".Placement.Base.z", L.X(f"{z0} - ({y0} * sin({a}) + {z0} * cos({a}))"))

    import math
    # conjunto que gira com a alavanca
    p = doc.addObject("App::Part", "Conjunto_Alavanca_E" if E else "Conjunto_Alavanca")
    cont.addObject(p)
    a = "Params.lever_ang_E" if E else "Params.lever_ang"
    p.Placement = App.Placement(V(), App.Rotation(V(1, 0, 0), L.val(a[7:])))
    p.setExpression(".Placement.Rotation.Angle", a)
    p.setExpression(".Placement.Base.y", f"Params.piv_Y - (Params.piv_Y * cos({a}) - Params.piv_Z * sin({a}))")
    p.setExpression(".Placement.Base.z", f"Params.piv_Z - (Params.piv_Y * sin({a}) + Params.piv_Z * cos({a}))")
    _link(doc, p, t + "03", src("R03_alavanca_braco"))
    # referencial da manopla -> referencial da alavanca (a 0°)
    gx, gy, gz = "(arm_X0 + arm_dX - grip_L)", "(piv_Y + head_Y)", "(piv_Z + head_Z)"   # v2: braço dobrado
    _link(doc, p, t + "12", src("R12_manopla"), P(gx, gy, gz))
    _link(doc, p, t + "31", src("R31_manopla_cima"), P(gx, gy, gz))
    M = App.Matrix(-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)

    def no_manche(nome, alvo, pl):
        """Link num Placement do referencial da manopla (espelhado na esquerda)."""
        if alvo is None:
            return None
        b, r = pl.Base, pl.Rotation
        if E:
            r = App.Rotation(M.multiply(r.toMatrix()).multiply(M))
        return _link(doc, p, nome, alvo, P(f"{gx} + ({b.x:.5f})", f"{gy} + ({b.y:.5f})", f"{gz} + ({b.z:.5f})"), r)

    if getattr(MC, "SELA", False) or getattr(MC, "ALPHA", False):   # v4/v5: só o manche direito está desenhado
        MC.montar(no_manche, src, gb, t, E)
        return cont
    no_manche(t + "13", src("R13_painel"), MC.painel_placement(0, 0, 0))
    if True:
        # painel: placa (link acima) + componentes no topo de cada ressalto (z = MC.altura(tipo))
        lay = MC.PAINEL_ESQ if E else MC.PAINEL_DIR
        ref = {"stick": "C03_analogico_hall", "M12": "C01_botao_M12"}
        for k, (tipo, u, w) in lay.items():
            if tipo == "hat":
                giro = App.Placement(App.Vector(), App.Rotation(App.Vector(0, 0, 1), MC.DPAD["giro"]))
                no_manche("M_C04_DPAD", gb("C04_chave_5vias"), MC.painel_placement(u, w, MC.altura(tipo)).multiply(giro))
                no_manche(t + "27", src("E27_chapeu_dpad"), MC.painel_placement(u, w, MC.altura(tipo)))
            elif tipo == "stick" and E:                   # o espelho troca o lado livre do analógico: gira 180°
                pl = MC.painel_placement(u, w, MC.altura(tipo)).multiply(App.Placement(App.Vector(), App.Rotation(App.Vector(0, 0, 1), 180)))
                no_manche(f"M_{ref[tipo][:3]}_{k}", gb(ref[tipo]), pl)
            else:
                no_manche(f"M_{ref[tipo][:3]}_{k}", gb(ref[tipo]), MC.painel_placement(u, w, MC.altura(tipo)))
        # botões laterais: ombro (RB/LB, M16) e baixo (Menu/View, M12)
        for lat, kd, ke, alvo in (("ombro", "RB", "LB", "C02_botao_M16"), ("colar", "MENU", "VIEW", "C01_botao_M12")):
            no_manche(f"M_{alvo[:3]}_{ke if E else kd}", gb(alvo), MC.lateral_placement(lat))
    # placa de console e luzes no topo da cabeça (mesmo lado +r nas duas unidades)
    no_manche(t + "14", gb("R14_placa_console"), MC.console_placement())
    for nome, x in MC.LUZES:
        no_manche(f"M_{nome[:3]}_{'E' if E else 'D'}", gb(nome), MC.console_placement(x, 0, 0.3))
    # suporte do analógico (o mesmo nos dois lados) e motor de vibração 130
    ku, kw = [(u, w) for tipo, u, w in lay.values() if tipo == "stick"][0]
    no_manche(t + "33", gb("R33_suporte_analogico"), MC.painel_placement(ku, kw, MC.altura("stick") + MC.ANALOGICO["h0"]))
    no_manche("M_C10_" + ("E" if E else "D"), gb("C10_motor_130"), MC.motor_placement())
    # gatilho: gira em torno do eixo vertical (brake_px, brake_py) da manopla
    alvo = src("R17_gatilho")
    if alvo:
        b = "Params.brake_ang_E" if E else "Params.brake_ang"
        bs = f"(-{b})" if E else b                      # giro em Z troca de sinal no espelho
        px = f"(-(brake_px))" if E else "brake_px"
        lk = _link(doc, p, t + "17", alvo, P(gx, gy, gz), App.Rotation(V(0, 0, 1), L.val(bs.replace("Params.", ""))))
        lk.setExpression(".Placement.Rotation.Angle", L.X(bs))
        lk.setExpression(".Placement.Base.x", L.X(f"{X(gx)} + {px} - ({px} * cos({bs}) - brake_py * sin({bs}))"))
        lk.setExpression(".Placement.Base.y", L.X(f"{gy} + brake_py - ({px} * sin({bs}) + brake_py * cos({bs}))"))
    return cont


def montar(doc):
    _limpar(doc)
    g = doc.addObject("App::DocumentObjectGroup", "Montagem")
    _unidade(doc, g, "R")
    if doc.getObject("E01_base_bandeja"):
        espelhar(doc)
        _unidade(doc, g, "L")
    if doc.getObject("R19_presilha"):
        mesa = doc.addObject("Part::Box", "Mesa_referencia")
        mesa.Width = 400
        mesa.setExpression("Length", "Params.unit_dx + 500")
        mesa.setExpression("Height", "Params.desk_T")
        mesa.Placement = App.Placement(V(-250 - L.val("unit_dx"), L.val("-base_D / 2"), 0), App.Rotation())
        mesa.setExpression(".Placement.Base.x", "-250 - Params.unit_dx")
        mesa.setExpression(".Placement.Base.y", L.X("-base_D / 2"))
        mesa.setExpression(".Placement.Base.z", L.X("-clamp_tp - desk_T"))
        g.addObject(mesa)
        if App.GuiUp:
            mesa.ViewObject.ShapeColor = (0.55, 0.38, 0.22)
            mesa.ViewObject.Transparency = 60
    doc.recompute()
    return g
