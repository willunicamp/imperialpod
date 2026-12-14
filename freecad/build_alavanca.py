"""Grupo 3 - alavanca R03 (modelada a 0°; a montagem gira por Params.lever_ang)."""
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude


def Lp(y, z):
    """referencial da alavanca -> mundo (expressões)"""
    return (f"piv_Y + ({y})", f"piv_Z + ({z})")


def alavanca():
    b = L.body("R03_alavanca_braco")
    cyl(b, "cubo", "hub_R", "hub_X1 - hub_X0", ("hub_X0", "piv_Y", "piv_Z"), (1, 0, 0))
    sk = sketch(b, "braco", "YZ", ("arm_X0", 0, 0))
    poly(sk, [Lp(*p) for p in [(-11, 0), (11, 0), (14, 80), (27, 120), (0, 128), (-9, 95)]])
    extrude(b, "braco_pad", sk, "arm_X1 - arm_X0")
    cyl(b, "cabeca", "head_R", "arm_X1 - arm_X0", ("arm_X0", *Lp("head_Y", "head_Z")), (1, 0, 0))
    sk = sketch(b, "orelha", "YZ", ("hub_X0", 0, 0))
    poly(sk, [Lp(-5, -5), Lp(5, 5), Lp(20.5, -13.5), Lp(13.5, -20.5)])
    extrude(b, "orelha_pad", sk, 6)
    cyl(b, "orelha_ponta", 5, 6, ("hub_X0", *Lp(17, -17)), (1, 0, 0))
    cyl(b, "furo_M8", "bolt_D / 2", 100, (0, "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    cyl(b, "gancho_mola", 1.8, 20, ("hub_X0 - 2", *Lp(17, -17)), (1, 0, 0), sub=True)
    cyl(b, "encaixe_manopla", "sock_D / 2", 16, ("arm_X0 - 1", *Lp("head_Y", "head_Z")), (1, 0, 0), sub=True)
    cyl(b, "passagem_cabo", 4, 30, (42, *Lp("head_Y + 2", "head_Z - 2")), (0, -1, 0), sub=True)
    cyl(b, "trava_M3", 1.3, 25, (35, *Lp("head_Y", "head_Z + 22")), (0, 0, -1), sub=True)
    for i, (zc, yc) in enumerate([(30, -7), (60, -6.5), (92, -5)]):
        bx(b, f"fenda_abracadeira{i}", 0, 100, f"piv_Y + {yc} - 1.5", f"piv_Y + {yc} + 1.5",
           f"piv_Z + {zc} - 2", f"piv_Z + {zc} + 2", sub=True)
    return b


def build_all():
    return [alavanca()]
