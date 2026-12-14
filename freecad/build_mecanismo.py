"""Grupo 2 - mecanismo: mancais, espaçador, tampa do ímã, suporte do sensor, fricção."""
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude, hexagon


def mancal(name, x0, x1, outer_side):
    """outer_side=+1: alojamento do 608 na face x1 (lado da cabeça do parafuso); -1: na face x0."""
    b = L.body(name)
    bx(b, "bloco", x0, x1, "piv_Y - 20", "piv_Y + 20", "wall_T", "piv_Z")
    cyl(b, "topo", 20, "brg_T", (x0, "piv_Y", "piv_Z"), (1, 0, 0))
    for i, y0 in enumerate(("piv_Y - 30", "piv_Y + 20")):
        bx(b, f"pe{i}", x0, x1, y0, f"{y0} + 10", "wall_T", "wall_T + 4")
    for i, y in enumerate(("piv_Y - 25", "piv_Y + 25")):
        cyl(b, f"furo{i}", 1.3, 10, (f"({x0} + {x1}) / 2", y, "wall_T - 1"), sub=True)
    cyl(b, "passagem", 7, 20, (f"{x0} - 1", "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    xa = f"{x1} - b608_W" if outer_side > 0 else f"{x0} - 0.01"
    cyl(b, "alojamento_608", "b608_D / 2", "b608_W + 0.01", (xa, "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    return b


def espacador():
    b = L.body("R06_espacador_x2")
    cyl(b, "anel", "spacer_D / 2", "spacer_T", (0, 0, 0))
    cyl(b, "furo", "spacer_ID / 2", 5, (0, 0, -1), sub=True)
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
    for i, y in enumerate(("piv_Y - 9", "piv_Y + 9")):
        bx(b, f"rasgo_M2_{i}", -10, 5, f"{y} - 1.1", f"{y} + 1.1", "piv_Z - 8", "piv_Z + 8", sub=True)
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
        mancal("R04_mancal_externo", "brgR_x1 - brg_T", "brgR_x1", +1),
        mancal("R05_mancal_interno", "brgL_x0", "brgL_x0 + brg_T", -1),
        espacador(), tampa_ima(), suporte_sensor(), bloco_friccao(), pastilha(), knob(),
    ]
