"""Grupo 4 - manopla R12, ponta octogonal R13 (e E13 da esquerda), tampa da ponta R14,
botões comprados C01 (metal M12) e C02 (plástico M16), só como referência.
Referencial local da manopla/caixa: eixo da manopla em X, face da caixa em x=0."""
import FreeCAD as App
import lib_pd as L
from lib_pd import bx, cyl

# botões comprados: nome -> (tipo, x, face). face = giro em torno do eixo da manopla:
# 0 = topo, 45 = diagonal de cima do lado do jogador (-Y), 90 = face do jogador, 135 = diagonal de baixo
BOTOES = {
    "Y": ("M12", "btn_x0", 45), "B": ("M12", "btn_x0 + btn_pitch", 45),
    "X": ("M12", "btn_x0 + btn_shift", 90), "A": ("M12", "btn_x0 + btn_shift + btn_pitch", 90),
    "RB": ("M16", "btn_x0 + btn_pitch", 135),          # o antigo boost: polegar, diagonal de baixo
}
FURO = {"M12": "btn12_hole / 2", "M16": "btn16_hole / 2"}
FONT = "/usr/share/fonts/dejavu/DejaVuSans.ttf"


def manopla():
    b = L.body("R12_manopla")
    cyl(b, "nucleo", "grip_core / 2", "grip_L", (0, 0, 0), (1, 0, 0))
    cyl(b, "anel_ponta0", "grip_D / 2 + 1", 4, (0, 0, 0), (1, 0, 0))
    cyl(b, "anel_ponta1", "grip_D / 2 + 1", 4, ("grip_L - 4", 0, 0), (1, 0, 0))
    ring = cyl(b, "anel", "grip_D / 2", 5, (8, 0, 0), (1, 0, 0))
    pat = L._new(b, "PartDesign::LinearPattern", "aneis")
    pat.Originals = [ring]
    pat.Direction = (b.Origin.OriginFeatures[0], [""])       # eixo X do Body
    # anéis enquanto x + 5 < grip_L - 6 (mesma regra do script)
    pat.setExpression("Occurrences", "ceil((Params.grip_L - 11 - 8) / Params.grip_pitch)")
    pat.setExpression("Length", "(ceil((Params.grip_L - 11 - 8) / Params.grip_pitch) - 1) * Params.grip_pitch")
    b.Tip = pat                       # o padrão não vira Tip sozinho
    cyl(b, "espigao0", "spig_D / 2", 12, (-12, 0, 0), (1, 0, 0))
    # correção: o encaixe da alavanca tem 15 mm além do assento; espigão de 16 batia no fundo
    cyl(b, "espigao1", "spig_D / 2", 14.5, ("grip_L", 0, 0), (1, 0, 0))
    # correção v1.1: o furo Ø22 para grip_end antes das pontas, para os espigões ficarem presos
    cyl(b, "furo_interno", "grip_bore / 2", "grip_L - 2 * grip_end", ("grip_end", 0, 0), (1, 0, 0), sub=True)
    cyl(b, "passagem_cabo", "grip_cable_D / 2", "grip_L + 40", (-20, 0, 0), (1, 0, 0), sub=True)
    cyl(b, "trava0", 1.3, 30, (-6, 0, -15), sub=True)
    cyl(b, "trava1", 1.3, 30, ("grip_L + 5", 0, -15), sub=True)
    return b


def _oct(b, name, x, apo):
    """Esboço no plano YZ em x: octógono regular centrado no eixo da manopla, apótema apo."""
    sk = L.sketch(b, name, "YZ", (x, 0, 0))
    L.octagon(sk, f"-({apo})", apo, f"-({apo})", apo, f"({apo}) * (2 - sqrt(2))")
    return sk


def _furo_face(b, name, r, h, x, ang, d, sub=True):
    """Cilindro normal a uma face do octógono (ang = giro em torno de X; 0 = topo, -45 = diagonal +Y),
    com a base a d do eixo."""
    import math
    sn, cs = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    o = L._new(b, "PartDesign::SubtractiveCylinder" if sub else "PartDesign::AdditiveCylinder", name)
    o.MapMode = "Deactivated"
    L.setp(o, "Radius", r); L.setp(o, "Height", h)
    p = (x, f"({sn:.9f}) * ({d})", f"({cs:.9f}) * ({d})")
    o.Placement = App.Placement(App.Vector(*[L.val(c) for c in p]), App.Rotation(App.Vector(1, 0, 0), ang))
    L.set_base(o, p)
    return o


def caixa(lado="R"):
    """Ponta da manopla: prisma octogonal coaxial à manopla, aberto na ponta (x = box_X0) e fechado pela R14.
    lado="E": ponta esquerda (analógico L numa torre na diagonal de cima, D-pad na face do jogador, LB embaixo)."""
    b = L.body("R13_caixa_polegar" if lado == "R" else "E13_ponta_esquerda")
    pad = L.extrude(b, "externa", _oct(b, "perfil", "box_X0", "box_Y"), "box_X1 - box_X0")
    f = L._new(b, "PartDesign::Fillet", "arredondamento")
    f.Base = (pad, ["Edge1"])
    f.UseAllEdges = True
    L.setp(f, "Radius", "box_R")
    L.extrude(b, "interna", _oct(b, "perfil_interno", "box_X0 - 1", "box_Y - wall_T"),
              "box_X1 - wall_T - box_X0 + 1", sub=True, rev=True)
    if lado != "R":
        # torre do analógico L; o interior do octógono é recortado de novo para a torre não invadir a caixa
        _furo_face(b, "torre_analogico", "ls_boss_R", "box_Y + ls_boss_h - 18", "ls_x", 45, 18, sub=False)
        L.extrude(b, "interna2", _oct(b, "perfil_interno2", "box_X0 - 1", "box_Y - wall_T"),
                  "box_X1 - wall_T - box_X0 + 1", sub=True, rev=True)
    cyl(b, "cubo_encaixe", 14, 12, (-12, 0, 0), (1, 0, 0))
    cyl(b, "encaixe", "sock_D / 2", 13, (-12, 0, 0), (1, 0, 0), sub=True)
    cyl(b, "trava_M3", 1.3, "box_Y + 1", (-6, 0, "-box_Y - 1"), sub=True)       # entra por baixo
    if lado == "R":
        for kk, (tipo, x, ang) in BOTOES.items():
            _furo_face(b, f"furo_{kk}", FURO[tipo], 10, x, ang, "box_Y - 5")
    else:
        _ponta_esquerda(b)
    # apoios dos parafusos da tampa da ponta (nas faces laterais, por dentro)
    for i, (y0, y1) in enumerate((("-(box_Y - wall_T)", "-(box_Y - wall_T) + 7"), ("box_Y - wall_T - 7", "box_Y - wall_T"))):
        bx(b, f"apoio_tampa{i}", "box_X0 + wall_T", "box_X0 + 9", y0, y1, -3.5, 3.5)
        cyl(b, f"furo_tampa{i}", 1.25, 10, ("box_X0 - 1", f"(({y0}) + ({y1})) / 2", 0), (1, 0, 0), sub=True)
    # freio (R18 parafusado por dentro com 2x M3x10; janela do sensor Hall)
    for i, dz in enumerate(("brake_fix_dz", "-brake_fix_dz")):
        cyl(b, f"freio_parafuso{i}", 1.7, "wall_T + 2", ("brake_px - 17", "box_Y - wall_T - 1", f"brake_z + {dz}"),
            (0, 1, 0), sub=True)
    bx(b, "freio_sensor", "brake_px - brake_mag_r - 2.2", "brake_px - brake_mag_r + 2.2",
       "box_Y - wall_T - 1", "box_Y + 0.01", "brake_z - 1.7", "brake_z + 1.7", sub=True)
    return b


def _ponta_esquerda(b):
    top = "box_Y + ls_boss_h"                                   # topo da torre do analógico
    # analógico L: torre cilíndrica na diagonal de cima (lado do jogador), oca, com furo para a haste
    _furo_face(b, "torre_oca", "ls_boss_R - wall_T", f"{top} - wall_T - 17", "ls_x", 45, 17)
    _furo_face(b, "furo_analogico", "ls_D / 2", 10, "ls_x", 45, f"{top} - 5")
    base = f"({top} - wall_T - ls_gap - ls_mod_H)"                     # face de cima da placa do analógico
    for i, dx in enumerate(("-ls_post_dx", "ls_post_dx")):
        _furo_face(b, f"coluna_analogico{i}", 3, f"{top} - wall_T - {base} + 0.5", f"ls_x + {dx}", 45, base, sub=False)
        _furo_face(b, f"furo_coluna_analogico{i}", 0.9, 6, f"ls_x + {dx}", 45, f"{base} - 0.5")
    # D-pad: recorte em cruz na face do jogador (-Y) para a cruz E27 sobre uma chave de 5 vias
    a, w, c = "dpad_arm / 2", "dpad_w / 2", "dpad_clr"
    bx(b, "dpad_h", f"dpad_x - {a} - {c}", f"dpad_x + {a} + {c}", "-box_Y - 1", "-box_Y + wall_T + 1",
       f"-{w} - {c}", f"{w} + {c}", sub=True)
    bx(b, "dpad_v", f"dpad_x - {w} - {c}", f"dpad_x + {w} + {c}", "-box_Y - 1", "-box_Y + wall_T + 1",
       f"-{a} - {c}", f"{a} + {c}", sub=True)
    yb = "(-box_Y + wall_T + 1.7 + 5)"                           # face da plaquinha da chave 5 vias
    for i, dx in enumerate((-11.5, 11.5)):
        cyl(b, f"coluna_dpad{i}", 2.5, f"{yb} - (-box_Y + wall_T) + 0.5", (f"dpad_x + {dx}", "-box_Y + wall_T - 0.5", 0), (0, 1, 0))
        cyl(b, f"furo_dpad{i}", 0.9, 6, (f"dpad_x + {dx}", f"{yb} - 6 + 0.01", 0), (0, 1, 0), sub=True)
    # LB: botão plástico M16 na diagonal de baixo (espelho do RB)
    _furo_face(b, "furo_LB", FURO["M16"], 10, "lb_x", 135, "box_Y - 5")


def tampa_caixa():
    """Tampa octogonal da ponta (encaixa na abertura em x = box_X0)."""
    b = L.body("R14_tampa_caixa")
    L.extrude(b, "placa", _oct(b, "perfil", "box_X0", "box_Y - wall_T - 0.25"), "wall_T")
    for i, y in enumerate(("-(box_Y - wall_T - 3.5)", "box_Y - wall_T - 3.5")):
        cyl(b, f"furo{i}", 1.7, 5, ("box_X0 - 1", y, 0), (1, 0, 0), sub=True)
    return b


def _hex_nut(b, name, af, t, z0):
    sk = L.sketch(b, name, "XY", (0, 0, z0))
    L.hexagon(sk, 0, 0, af)
    return L.extrude(b, name + "_pad", sk, t)


def botao_m12():
    """Referência (comprado, não imprimir): botão metálico 12 mm cabeça alta, M12x0,75.
    z = 0 na face externa da parede, eixo +Z para fora."""
    b = L.body("C01_botao_M12")
    cyl(b, "cabeca", 8, 2.3, (0, 0, 0))
    cyl(b, "atuador", 4.55, 1, (0, 0, 2.3))
    cyl(b, "corpo", 6, 20, (0, 0, -20))
    _hex_nut(b, "porca", 14, 2, "-wall_T - 2")
    for i, y in enumerate((-2.5, 2.5)):
        bx(b, f"pino{i}", -1.4, 1.4, y - 0.25, y + 0.25, -24, -20)
    return b


def botao_m16():
    """Referência (comprado, não imprimir): botão plástico M16, aro Ø19, capa Ø12,8."""
    b = L.body("C02_botao_M16")
    cyl(b, "aro", 9.5, 2, (0, 0, 0))
    cyl(b, "capa", 6.4, 5, (0, 0, 2))
    cyl(b, "corpo", 7.85, 15, (0, 0, -15))
    _hex_nut(b, "porca", 19, 3, "-wall_T - 3")
    return b


def build_all():
    return [manopla(), caixa(), tampa_caixa(), botao_m12(), botao_m16()]
