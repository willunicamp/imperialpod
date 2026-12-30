"""Grupo 1 - base: R00_casca (auxiliar), R01_base_bandeja, R02_base_tampa.
lado="E" gera as variantes da unidade esquerda (E00/E01/E02), ainda no referencial da direita;
a montagem espelha em X."""
import FreeCAD as App
import lib_pd as L
from lib_pd import bx, cyl, sphere, sketch, poly, extrude, rrect, rbox, corner_neg

SIGNS = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
# fechamento magnético da tampa: ímãs de neodímio Ø4 x 2, dois empilhados em cada lado de cada canto (colados com CA)
IMA_R, IMA_H = 2.1, 4.2


def build_casca(lado="R"):
    n = "R00_casca" if lado == "R" else "E00_casca"
    b = L.body(n, n + " (auxiliar)")
    # perfil lateral extrudado em X
    sk = sketch(b, "perfil", "YZ", ("-base_W / 2", 0, 0))
    poly(sk, [("-base_D / 2", 0), ("base_D / 2", 0), ("base_D / 2", "base_H_front"),
              ("base_Y_slope", "base_H"), ("-base_D / 2", "base_H")])
    extrude(b, "perfil_pad", sk, "base_W")
    # cavidade interna (cantos com raio base_R - wall_T), aberta em cima
    bx(b, "cav1", "-base_W / 2 + wall_T", "base_W / 2 - wall_T", "-base_D / 2 + base_R", "base_D / 2 - base_R",
       "wall_T", "base_H + 20", sub=True)
    bx(b, "cav2", "-base_W / 2 + base_R", "base_W / 2 - base_R", "-base_D / 2 + wall_T", "base_D / 2 - wall_T",
       "wall_T", "base_H + 20", sub=True)
    for i, (sx, sy) in enumerate(SIGNS):
        cyl(b, f"cav_c{i}", "base_R - wall_T", "base_H + 20",
            (f"{sx} * (base_W / 2 - base_R)", f"{sy} * (base_D / 2 - base_R)", "wall_T"), sub=True)
    # teto (faixa entre o perfil externo e o perfil interno)
    sk = sketch(b, "teto", "YZ", ("-base_W / 2", 0, 0))
    poly(sk, [("-base_D / 2", "base_H"), ("base_Y_slope", "base_H"), ("base_D / 2", "base_H_front"),
              ("base_D / 2", "roof_zf"), ("roof_yi", "base_H - wall_T"), ("-base_D / 2", "base_H - wall_T")])
    extrude(b, "teto_pad", sk, "base_W")
    # colunas dos parafusos da tampa (aparadas pelo perfil logo abaixo)
    for i, (sx, sy) in enumerate(SIGNS):
        cyl(b, f"coluna{i}", "boss_R", "base_H + 20", (f"{sx} * corner_XY", f"{sy} * corner_XY", "wall_T"))
    sk = sketch(b, "acima", "YZ", (0, 0, 0))
    poly(sk, [("-base_D / 2 - 10", "base_H"), ("base_Y_slope", "base_H"), ("base_D / 2", "base_H_front"),
              ("base_D / 2 + 10", "base_H_front"), ("base_D / 2 + 10", "base_H + 50"), ("-base_D / 2 - 10", "base_H + 50")])
    extrude(b, "acima_pocket", sk, None, sub=True, sym=True, through=True)
    # cantos verticais arredondados
    sk = sketch(b, "cantos", "XY", (0, 0, "base_H / 2"))
    for sx, sy in SIGNS:
        corner_neg(sk, f"{sx} * (base_W / 2 - base_R)", f"{sy} * (base_D / 2 - base_R)", "base_R", sx, sy)
    extrude(b, "cantos_pocket", sk, None, sub=True, sym=True, through=True)
    L.DOC.recompute()
    # chanfro na borda do topo plano
    last = b.Tip
    H = L.val("base_H")
    top = [f for f in last.Shape.Faces if abs(f.normalAt(0, 0).z - 1) < 1e-6 and abs(f.CenterOfMass.z - H) < 1e-6]
    names = L.edges_where(last.Shape, lambda e: any(e.isSame(t) for t in top[0].Edges))
    ch = L._new(b, "PartDesign::Chamfer", "chanfro_topo")
    ch.Base = (last, names)
    L.setp(ch, "Size", "base_chamfer")
    # recortes nas paredes
    cyl(b, "furo_friccao", 3.6, 20, ("fric_X", "-base_D / 2 - 5", "piv_Z"), (0, 1, 0), sub=True)
    if lado == "R":                       # Pro Micro só na direita
        bx(b, "usb", -63, -47, "-base_D / 2 - 5", "-base_D / 2 + 5", 4, 16, sub=True)
        # reset: botão metálico M12 na lateral direita (+x), na metade da frente (atrás fica o mancal externo)
        cyl(b, "reset", "btn12_hole / 2", 12, ("base_W / 2 - 6", "reset_Y", "reset_Z"), (1, 0, 0), sub=True)
    # conector aviação GX20 de 4 pinos (rosca 19 mm, flange Ø22 por fora, porca por dentro) na parede interna
    cyl(b, "gx20", 9.75, 12, ("-base_W / 2 - 6", -20, 32), (1, 0, 0), sub=True)
    b.Visibility = False
    return b


def build_bandeja(casca, lado="R"):
    b = L.body("R01_base_bandeja" if lado == "R" else "E01_base_bandeja")
    b.BaseFeature = casca
    bx(b, "corte_tampa", -200, 200, -200, 200, "split_Z", 200, sub=True)
    for i, (sx, sy) in enumerate(SIGNS):                 # ímãs no topo das colunas (no lugar dos parafusos)
        cyl(b, f"ima{i}", IMA_R, IMA_H + 0.01, (f"{sx} * corner_XY", f"{sy} * corner_XY", f"split_Z - {IMA_H}"), sub=True)
    # lábio de alinhamento
    sk = sketch(b, "labio", "XY", (0, 0, "split_Z"))
    rrect(sk, "base_W / 2 - wall_T - clr_lip", "base_D / 2 - wall_T - clr_lip", "base_R - wall_T - clr_lip")
    rrect(sk, "base_W / 2 - wall_T - clr_lip - lip_t", "base_D / 2 - wall_T - clr_lip - lip_t",
          "base_R - wall_T - clr_lip - lip_t")
    extrude(b, "labio_pad", sk, "lip_H")
    # correção v1.1: anel que liga o lábio à parede (abaixo da divisão)
    sk = sketch(b, "apoio_labio", "XY", (0, 0, "split_Z - lip_sup_H"))
    rrect(sk, "base_W / 2 - wall_T + 0.2", "base_D / 2 - wall_T + 0.2", "base_R - wall_T + 0.2")
    rrect(sk, "base_W / 2 - wall_T - clr_lip - lip_t", "base_D / 2 - wall_T - clr_lip - lip_t",
          "base_R - wall_T - clr_lip - lip_t")
    extrude(b, "apoio_labio_pad", sk, "lip_sup_H")
    for i, (sx, sy) in enumerate(SIGNS):
        cyl(b, f"labio_canto{i}", 5, "lip_H + 1", (f"{sx} * corner_XY", f"{sy} * corner_XY", "split_Z"), sub=True)
    # furos: mancais, bloco de fricção, suporte do sensor
    holes = []
    for xe in ("brgL_x0 + brgL_T / 2", "brgR_x1 - brgR_T / 2"):
        for y in ("piv_Y - 25", "piv_Y + 25"):
            holes.append((xe, y))
    holes += [("fric_X - 12", "-base_D / 2 + 12"), ("fric_X + 12", "-base_D / 2 + 12"), (-8, "piv_Y")]
    for i, (x, y) in enumerate(holes):
        cyl(b, f"fix{i}", 1.7, 10, (x, y, -1), sub=True)
        cyl(b, f"fix_reb{i}", 3.2, 1.8, (x, y, -0.01), sub=True)
    # poste da mola
    bx(b, "poste_mola", 30, 36, 26, 34, "wall_T", 21)
    cyl(b, "poste_furo", 1.8, 10, (28, 30, 16), (1, 0, 0), sub=True)
    if lado == "R":
        # berço do Pro Micro
        for i, x0 in enumerate((-65.7, -45.8)):
            bx(b, f"promicro{i}", x0, x0 + 1.5, -81, -46, "wall_T", "wall_T + 5")
        bx(b, "promicro_fundo", -65.7, -44.3, -46, -44.5, "wall_T", "wall_T + 5")
    else:
        # colunas impressas de 2 placas perfuradas 3 x 7 cm (furos dos cantos a pcb_hx x pcb_hy), em pé no eixo y:
        # placa A atrás (MCP23017 + MOSFET do motor), placa B na frente (ADS1115 + JST do manche)
        # 16 mm de altura para o M2 x 20 rosquear direto no plástico (furo-guia Ø1,6)
        i = 0
        for yc in ("pcb_yA", "pcb_yB"):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = f"pcb_x + {sx} * pcb_hx / 2", f"{yc} + {sy} * pcb_hy / 2"
                    cyl(b, f"coluna_pcb{i}", 3, 16, (x, y, "wall_T"))
                    cyl(b, f"furo_pcb{i}", 0.8, 18, (x, y, 0.8), sub=True)
                    i += 1
    # rebaixos dos pés
    for i, (sx, sy) in enumerate(SIGNS):
        cyl(b, f"pe{i}", "feet_D / 2", 1, (f"{sx} * feet_XY", f"{sy} * feet_XY", -0.01), sub=True)
    return b


def build_tampa(casca, lado="R"):
    b = L.body("R02_base_tampa" if lado == "R" else "E02_base_tampa")
    b.BaseFeature = casca
    bx(b, "corte_bandeja", -200, 200, -200, 200, -1, "split_Z", sub=True)
    for i, (sx, sy) in enumerate(SIGNS):                 # ímãs na base das colunas, de frente para os da bandeja
        cyl(b, f"ima{i}", IMA_R, IMA_H, (f"{sx} * corner_XY", f"{sy} * corner_XY", "split_Z - 0.01"), sub=True)
    # fenda da alavanca (calculada pelo curso; ver atualizar_fenda)
    bx(b, "fenda_reforco", "arm_X0 - slot_mx - 3", "arm_X1 + slot_mx + 3", "slot_Y0 - 3", "slot_Y1 + 3",
       "base_H - wall_T - 3", "base_H - 0.5")
    bx(b, "fenda", "arm_X0 - slot_mx", "arm_X1 + slot_mx", "slot_Y0", "slot_Y1", 40, 80, sub=True)
    if lado == "R" and False:             # v2: analógico R e Menu foram para a manopla
        # analógico R
        cyl(b, "analogico", "stick_D / 2", 20, ("stick_X", "stick_Y", "base_H - 10"), sub=True)
        k = 0
        for dx in (-1, 1):
            for dy in (-1, 1):
                p = (f"stick_X + {dx} * stick_pitch / 2", f"stick_Y + {dy} * stick_pitch / 2")
                cyl(b, f"analog_col{k}", 3, 6, (*p, "base_H - wall_T - 6"))
                cyl(b, f"analog_furo{k}", 1.1, 7, (*p, "base_H - wall_T - 6.5"), sub=True)
                k += 1
        cyl(b, "menu", "menu_D / 2", 20, ("menu_X", "menu_Y", "base_H - 10"), sub=True)
    if lado == "R":                       # v5: START (M12) no topo, do lado de dentro
        cyl(b, "start", "btn12_hole / 2", 20, ("bs_X", "bs_Y", "base_H - 10"), sub=True)
    if lado == "E":                       # v5: SELECT (M12) e D-pad (chave 5 vias + chapéu E27) no topo
        cyl(b, "select", "btn12_hole / 2", 20, ("bs_X", "bs_Y", "base_H - 10"), sub=True)
        cyl(b, "dpad", 5.5, 20, ("bd_X", "bd_Y", "base_H - 10"), sub=True)        # haste do chapéu (r 4) + folga p/ inclinar
        for i, dx in enumerate((-8.5, 8.5)):            # colunas M2 da plaquinha 21 x 16 da chave, penduradas no teto
            p = (f"bd_X + {dx}", "bd_Y")
            cyl(b, f"dpad_col{i}", 2.5, "10.7 - wall_T + 0.2", (*p, "base_H - 10.7"))
            cyl(b, f"dpad_furo{i}", 0.8, 8, (*p, "base_H - 10.71"), sub=True)
    if lado == "E":                       # só na esquerda (a direita não tem guia, ignição nem chave de modo)
        # botão Xbox (M16 vermelho) sob a tampa de ignição, no lugar do analógico R
        cyl(b, "guia", "btn16_hole / 2", 20, ("stick_X", "stick_Y", "base_H - 10"), sub=True)
        for i, dx in enumerate((-14.25, 14.25)):        # ímãs Ø4 x 2 da moldura da ignição
            cyl(b, f"ign_ima{i}", IMA_R, 2.11, (f"stick_X + {dx}", "stick_Y - 15.5", "base_H - 2.1"), sub=True)
        # chave de modo (v2: chave alavanca 23 x 13,5, rosca 12) com guarda de duas abas (estilo console imperial)
        cyl(b, "modo", "mode_D / 2", 20, ("mode_X", "mode_Y", "base_H - 10"), sub=True)
        for i, dx in enumerate((-12.5, 9.5)):
            sk = sketch(b, f"guarda{i}", "YZ", (f"mode_X + {dx}", 0, 0))
            poly(sk, [("mode_Y - 14", "base_H - 0.5"), ("mode_Y + 14", "base_H - 0.5"),
                      ("mode_Y + 14", "base_H + mode_guard_h - 3"), ("mode_Y + 11", "base_H + mode_guard_h"),
                      ("mode_Y - 11", "base_H + mode_guard_h"), ("mode_Y - 14", "base_H + mode_guard_h - 3")])
            extrude(b, f"guarda{i}_pad", sk, 3)
    # frisos
    for i, y in enumerate((-70, 5)):
        bx(b, f"friso{i}", "-base_W / 2 + 6", -5, y, y + 1, "base_H - 0.6", "base_H + 1", sub=True)
    bx(b, "friso_v", -6, -5, -70, 6, "base_H - 0.6", "base_H + 1", sub=True)
    # rebites
    for i, x in enumerate(range(-75, 80, 15)):
        sphere(b, f"rebite_a{i}", 1.6, (x, -78, "base_H"))
    for i, x in enumerate((-75, -15)):     # os rebites do meio deram lugar à faixa de LEDs
        sphere(b, f"rebite_b{i}", 1.6, (x, 10, "base_H"))
    # faixa de LEDs (estilo painel imperial): moldura rebaixada com 3 LEDs quadrados 2 x 5 x 7
    # (vermelho, verde, azul), colados por baixo num berço que segura o corpo de 7 mm
    bx(b, "led_moldura", "led_X - 1.5 * led_dx - 3", "led_X + 1.5 * led_dx + 3", "led_Y - 3.2", "led_Y + 3.2",
       "base_H - 0.8", "base_H + 1", sub=True)
    for i in range(3):
        x = f"led_X + {i - 1} * led_dx"
        bx(b, f"led_berco{i}", f"{x} - led_w / 2 - 1.6", f"{x} + led_w / 2 + 1.6",
           "led_Y - led_t / 2 - 1.6", "led_Y + led_t / 2 + 1.6", "base_H - wall_T - 4", "base_H - wall_T + 0.1")
        bx(b, f"led_furo{i}", f"{x} - led_w / 2", f"{x} + led_w / 2", "led_Y - led_t / 2", "led_Y + led_t / 2",
           "base_H - wall_T - 4.5", "base_H + 1", sub=True)
        for j, dx in enumerate((-1, 1)):    # risquinhos de marcação dos dois lados de cada LED
            bx(b, f"led_marca{i}_{j}", f"{x} + {dx} * (led_w / 2 + 2.2) - 0.4", f"{x} + {dx} * (led_w / 2 + 2.2) + 0.4",
               "led_Y - 2", "led_Y + 2", "base_H - 1.2", "base_H - 0.7", sub=True)
    if lado == "R":                       # placa de dados no lugar da ignição da esquerda: ranhuras de console
        bx(b, "dados_placa", "stick_X - 17", "stick_X + 17", "stick_Y - 13", "stick_Y + 13",
           "base_H - 0.6", "base_H + 1", sub=True)
        for i in range(5):
            y = f"stick_Y - 9 + {i} * 4.5"
            w = (26, 18, 26, 10, 26)[i]
            bx(b, f"dados_ranhura{i}", f"stick_X - 13", f"stick_X - 13 + {w}", f"{y} - 0.6", f"{y} + 0.6",
               "base_H - 1.4", "base_H - 0.5", sub=True)
    # grelha decorativa na rampa
    tz = "(base_H - (50 - base_Y_slope) * (base_H - base_H_front) / (base_D / 2 - base_Y_slope))"
    for i in range(6):
        x = -62 + i * 9
        rbox(b, f"grelha{i}", 4, 36, 6.8,
             (x, "50 - 18 * cos(slope_ang) - 0.8 * sin(slope_ang)", f"{tz} + 18 * sin(slope_ang) - 0.8 * cos(slope_ang)"),
             (1, 0, 0), "-slope_ang", sub=True)
    return b
