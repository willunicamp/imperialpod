"""Grupo 2 - mecanismo: mancais, espaçador, tampa do ímã, suporte do sensor, fricção."""
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude, hexagon


def mancal(name, x0, x1, outer_side, n):
    """outer_side=+1: alojamento dos 6802 na face x1 (lado da cabeça do parafuso); -1: na face x0.
    n = número de rolamentos empilhados; a aba (brg_lip) fica do lado do cubo."""
    b = L.body(name)
    bx(b, "bloco", x0, x1, "piv_Y - 20", "piv_Y + 20", "wall_T", "piv_Z")
    cyl(b, "topo", 20, f"({x1}) - ({x0})", (x0, "piv_Y", "piv_Z"), (1, 0, 0))
    for i, y0 in enumerate(("piv_Y - 30", "piv_Y + 20")):
        bx(b, f"pe{i}", x0, x1, y0, f"{y0} + 10", "wall_T", "wall_T + 4")
    for i, y in enumerate(("piv_Y - 25", "piv_Y + 25")):
        cyl(b, f"furo{i}", 1.3, 10, (f"({x0} + {x1}) / 2", y, "wall_T - 1"), sub=True)
    cyl(b, "passagem", "brg_lip_D / 2", 30, (f"{x0} - 1", "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    w = f"{n} * brg_W"
    xa = f"{x1} - {w}" if outer_side > 0 else f"{x0} - 0.01"
    cyl(b, "alojamento_6802", "brg_D / 2", f"{w} + 0.01", (xa, "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    return b


def bucha(nome, n, sinal):
    """Bucha do 6802: flange (z 0..spacer_T, encosta no cubo e na pista interna) + corpo Ø15 dentro de n
    rolamentos. sinal=+1: corpo em z > spacer_T (lado externo); -1: corpo em z < 0 (lado interno).
    Fica 0,3 mm mais curta que os rolamentos: a arruela do M8 (Ø16) aperta a pista interna."""
    b = L.body(nome)
    cyl(b, "flange", "spacer_D / 2", "spacer_T", (0, 0, 0))
    L_ = f"{n} * brg_W - 0.3"
    z0 = "spacer_T" if sinal > 0 else f"-({L_})"
    cyl(b, "corpo", "bush_D / 2", L_, (0, 0, z0))
    cyl(b, "furo", "spacer_ID / 2", 40, (0, 0, -20), sub=True)
    return b


def rolamento_6802():
    """Referência (comprado): rolamento 6802-2RS, 15 x 24 x 5. z 0..5."""
    b = L.body("C09_rolamento_6802")
    cyl(b, "anel", 12, "brg_W", (0, 0, 0))
    cyl(b, "furo", 7.5, 10, (0, 0, -1), sub=True)
    return b


def tampa_ima():
    b = L.body("R07_tampa_do_ima")
    cyl(b, "corpo", "mag_cap_D / 2", 10, (0, 0, 0))
    cyl(b, "rosca_M8", 3.45, 6.9, (0, 0, 3.11), sub=True)
    cyl(b, "bolso_ima", "mag_D / 2", "mag_H", (0, 0, -0.01), sub=True)
    return b


def suporte_sensor():
    b = L.body("R08_suporte_sensor")
    bx(b, "placa", -5, -2, "piv_Y - 16", "piv_Y + 16", "piv_Z - 20", "piv_Z + 20")
    bx(b, "pe", -16, -2, "piv_Y - 16", "piv_Y + 16", "wall_T", "wall_T + 3")
    for i, y0 in enumerate(("piv_Y - 16", "piv_Y + 13")):
        sk = sketch(b, f"reforco{i}", "XZ", (0, f"{y0} + 3", 0))
        poly(sk, [(-14, "wall_T + 3"), (-5, "wall_T + 3"), (-5, 30)])
        extrude(b, f"reforco{i}_pad", sk, 3)
    bx(b, "rasgo_ajuste", -12.5, -3.5, "piv_Y - 1.7", "piv_Y + 1.7", -1, 20, sub=True)
    # AS5600 (placa branca 22,9 x 22,5, furos nos cantos a ~17 mm): rasgos largos aceitam furos de 16 a 18 mm
    for i, y in enumerate(("piv_Y - 8.5", "piv_Y + 8.5")):
        bx(b, f"rasgo_M2_{i}", -10, 5, f"{y} - 1.3", f"{y} + 1.3", "piv_Z - 8", "piv_Z + 8", sub=True)
    bx(b, "marca_v", -2.6, -1, "piv_Y - 0.4", "piv_Y + 0.4", 50, 60, sub=True)
    bx(b, "marca_h", -2.6, -1, "piv_Y - 20", "piv_Y - 10", "piv_Z - 0.4", "piv_Z + 0.4", sub=True)
    return b


def bloco_friccao():
    b = L.body("R09_bloco_friccao")
    y0 = "-base_D / 2 + 5"          # -80
    bx(b, "corpo", "fric_X - 14", "fric_X + 14", y0, f"{y0} + 14", "wall_T", 44)
    bx(b, "base_frente", "fric_X - 14", "fric_X + 14", f"{y0} + 14", f"{y0} + 20", "wall_T", 26.5)
    for i, x0 in enumerate(("fric_X - 14", "fric_X + 10")):
        bx(b, f"guia{i}", x0, f"{x0} + 4", f"{y0} + 14", f"{y0} + 20", 26.5, 42)
    cyl(b, "furo_M6", 3.3, 30, ("fric_X", "-base_D / 2 - 5", "piv_Z"), (0, 1, 0), sub=True)
    bx(b, "porca_M6", "fric_X - 5.2", "fric_X + 5.2", f"{y0} + 4.8", f"{y0} + 10.4", "piv_Z - 5.9", 50, sub=True)
    for i, x in enumerate(("fric_X - 12", "fric_X + 12")):
        cyl(b, f"furo{i}", 1.3, 12, (x, "-base_D / 2 + 12", "wall_T - 1"), sub=True)
    return b


def pastilha():
    b = L.body("R10_pastilha_friccao")
    bx(b, "corpo", "fric_X - 9.6", "fric_X + 9.6", -66, -57.6, 27, 41)
    cyl(b, "concavo", "hub_R + clr_pad", 100, (0, "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    return b


def knob():
    b = L.body("R11_knob_friccao")
    cyl(b, "corpo", "knob_D / 2", "knob_H", (0, 0, 0))
    for i in range(16):
        a = 22.5 * i
        cyl(b, f"estria{i:02d}", 1.6, 16,
            (f"(knob_D / 2 + 0.4) * cos({a})", f"(knob_D / 2 + 0.4) * sin({a})", 3), sub=True)
    sk = sketch(b, "sextavado", "XY", (0, 0, "knob_H - 4.99"))
    hexagon(sk, 0, 0, "nut_M6")
    extrude(b, "sextavado_pocket", sk, 5, sub=True, rev=True)
    cyl(b, "furo", 3.3, 20, (0, 0, -1), sub=True)
    return b


def build_all():
    return [
        mancal("R04_mancal_externo", "brgR_x1 - brgR_T", "brgR_x1", +1, "brg_n_ext"),
        mancal("R05_mancal_interno", "brgL_x0", "brgL_x0 + brgL_T", -1, "brg_n_int"),
        bucha("R06_bucha_interna", "brg_n_int", -1), bucha("R16_bucha_externa", "brg_n_ext", +1),
        rolamento_6802(), tampa_ima(), suporte_sensor(), bloco_friccao(), pastilha(), knob(),
    ]
