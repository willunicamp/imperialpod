"""Presilha de mesa (sargento) embaixo da base, no lado da alavanca.
R19_presilha: placa sob a bandeja (presa pelos parafusos M3 dos mancais e do bloco de fricção,
agora M3x12) + coluna em C + mordente com porca M8 embutida.
R20_presilha_manipulo: manípulo que prende a cabeça do M8x60.
R21_presilha_sapata: sapata na ponta do parafuso (cola-se borracha em cima).
R22_calco_pe_x3: calços para os outros 3 pés (a placa levanta a base em clamp_tp)."""
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude, hexagon

YR = "(-base_D / 2)"                    # beirada da mesa = traseira da base
C0, C1 = "(clamp_cx - clamp_cw / 2)", "(clamp_cx + clamp_cw / 2)"

# furos M3 já existentes na bandeja que a placa reaproveita
FUROS = [("brgL_x0 + brgL_T / 2", "piv_Y - 25"), ("brgL_x0 + brgL_T / 2", "piv_Y + 25"),
         ("brgR_x1 - brgR_T / 2", "piv_Y - 25"), ("brgR_x1 - brgR_T / 2", "piv_Y + 25"),
         ("fric_X - 12", "-base_D / 2 + 12"), ("fric_X + 12", "-base_D / 2 + 12")]


def corpo():
    b = L.body("R19_presilha")
    bx(b, "placa", "clamp_X0", "clamp_X1", f"{YR} - clamp_spine", "clamp_Y1", "-clamp_tp", 0)
    bx(b, "coluna", C0, C1, f"{YR} - clamp_spine", YR, "clamp_jaw_bot", 0)
    bx(b, "mordente", C0, C1, f"{YR} - clamp_spine", f"{YR} + clamp_jaw_d", "clamp_jaw_bot", "clamp_jaw_top")
    sk = sketch(b, "reforco", "YZ", (C0, 0, 0))
    poly(sk, [(YR, "clamp_jaw_top"), (f"{YR} + 6", "clamp_jaw_top"), (YR, "clamp_jaw_top + 6")])
    extrude(b, "reforco_pad", sk, "clamp_cw")
    for i, (x, y) in enumerate(FUROS):
        cyl(b, f"furo{i}", 1.7, "clamp_tp + 2", (x, y, "-clamp_tp - 1"), sub=True)
        cyl(b, f"rebaixo{i}", 3.2, 3, (x, y, "-clamp_tp - 0.01"), sub=True)
    cyl(b, "furo_M8", 4.3, "clamp_jaw_t + 2", ("clamp_cx", "clamp_pad_y", "clamp_jaw_bot - 1"), sub=True)
    sk = sketch(b, "porca_M8", "XY", (0, 0, "clamp_jaw_top - 7"))
    hexagon(sk, "clamp_cx", "clamp_pad_y", "m8_nut")
    extrude(b, "porca_M8_pocket", sk, 7.01, sub=True, rev=True)
    return b


def manipulo():
    b = L.body("R20_presilha_manipulo")
    cyl(b, "corpo", "clamp_knob_D / 2", "clamp_knob_H", (0, 0, 0))
    for i in range(12):
        a = 30 * i
        cyl(b, f"estria{i:02d}", 2.5, "clamp_knob_H", (f"(clamp_knob_D / 2 + 1) * cos({a})",
                                                      f"(clamp_knob_D / 2 + 1) * sin({a})", 3), sub=True)
    sk = sketch(b, "cabeca_M8", "XY", (0, 0, "clamp_knob_H - 5.6"))
    hexagon(sk, 0, 0, "m8_nut")
    extrude(b, "cabeca_M8_pocket", sk, 5.61, sub=True, rev=True)
    return b


def sapata():
    b = L.body("R21_presilha_sapata")
    cyl(b, "disco", "clamp_pad_D / 2", "clamp_pad_H", (0, 0, 0))
    cyl(b, "ponta_M8", 4.3, 4, (0, 0, -0.01), sub=True)
    return b


def calco():
    b = L.body("R22_calco_pe_x3")
    cyl(b, "calco", 6, "clamp_tp + 0.95", (0, 0, 0))     # entra 0,95 no rebaixo de 1 mm do pé
    return b


def build_all():
    return [corpo(), manipulo(), sapata(), calco()]
