"""Grupo 3 - alavanca R03 (modelada a 0°; a montagem gira por Params.lever_ang).

v5: braço reto (arm_dX = 0): o cotovelo da extensão fica direto na face de fora do topo. v2: dobrado para fora (esboço do usuário): sobe vertical do cubo, passa pela fenda da tampa,
inclina para +x entre arm_bZ0 e arm_bZ1 e volta a ser vertical no topo (cabeça e encaixe do manche),
arm_dX mm para fora. A peça reta é modelada em PartDesign e depois cortada em 3 faixas: a de baixo
fica, a do meio é cisalhada em x e a de cima é transladada; o resultado é a base do Body R03.
"""
import FreeCAD as App
import Part
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude


def Lp(y, z):
    """referencial da alavanca -> mundo (expressões)"""
    return (f"piv_Y + ({y})", f"piv_Z + ({z})")


def alavanca_reta(nome):
    b = L.body(nome)
    cyl(b, "cubo", "hub_R", "hub_X1 - hub_X0", ("hub_X0", "piv_Y", "piv_Z"), (1, 0, 0))
    sk = sketch(b, "braco", "YZ", ("arm_X0", 0, 0))
    # perfil desenhado para head_Z = 130 e escalado em z (v5: head_Z menor)
    poly(sk, [Lp(y, f"({z}) * head_Z / 130") for y, z in [(-11, 0), (11, 0), (14, 80), (27, 120), (0, 128), (-9, 95)]])
    extrude(b, "braco_pad", sk, "arm_X1 - arm_X0")
    cyl(b, "cabeca", "head_R", "arm_X1 - arm_X0", ("arm_X0", *Lp("head_Y", "head_Z")), (1, 0, 0))
    sk = sketch(b, "orelha", "YZ", ("hub_X0", 0, 0))
    poly(sk, [Lp(-5, -5), Lp(5, 5), Lp(20.5, -13.5), Lp(13.5, -20.5)])
    extrude(b, "orelha_pad", sk, 6)
    cyl(b, "orelha_ponta", 5, 6, ("hub_X0", *Lp(17, -17)), (1, 0, 0))
    cyl(b, "furo_M8", "bolt_D / 2", 100, (0, "piv_Y", "piv_Z"), (1, 0, 0), sub=True)
    cyl(b, "gancho_mola", 1.8, 20, ("hub_X0 - 2", *Lp(17, -17)), (1, 0, 0), sub=True)
    # v5: o encaixe abre para FORA (+x): o espigão da extensão em Z entra pela face de fora
    cyl(b, "encaixe_manopla", "sock_D / 2", 16, ("arm_X1 + 1", *Lp("head_Y", "head_Z")), (-1, 0, 0), sub=True)
    cyl(b, "passagem_cabo", 4, 30, (42, *Lp("head_Y + 2", "head_Z - 2")), (0, -1, 0), sub=True)
    # trava do espigão: M3 x 20 entrando por trás (o topo agora fica coberto pela tampa da R40), acima da passagem do cabo
    cyl(b, "trava_M3", 1.3, 25, (44, *Lp("head_Y - head_R - 1", "head_Z + 6")), (0, 1, 0), sub=True)
    for i, (zc, yc) in enumerate([(30, -7), (60, -6.5), (88, -5)]):
        bx(b, f"fenda_abracadeira{i}", 0, 100, f"piv_Y + {yc} - 1.5", f"piv_Y + {yc} + 1.5",
           f"piv_Z + {zc} - 2", f"piv_Z + {zc} + 2", sub=True)
    return b


def dobrar(sh, z0, z1, dx):
    """Faixa z < z0 fica; z0..z1 é cisalhada (x += dx·(z - z0)/(z1 - z0)); z > z1 vai dx para +x."""
    G = 1000
    caixa = lambda za, zb: Part.makeBox(2 * G, 2 * G, zb - za, App.Vector(-G, -G, za))
    zmin, zmax = sh.BoundBox.ZMin - 1, sh.BoundBox.ZMax + 1
    baixo = sh.common(caixa(zmin, z0))
    meio = sh.common(caixa(z0, z1))
    cima = sh.common(caixa(z1, zmax))
    k = dx / (z1 - z0)
    meio = meio.transformGeometry(App.Matrix(1, 0, k, -k * z0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1))
    cima.translate(App.Vector(dx, 0, 0))
    f = baixo.fuse(meio).fuse(cima)
    r = f.removeSplitter()
    if r.isValid():
        f = r
    return f.Solids[0] if len(f.Solids) == 1 else f


def alavanca():
    reta = alavanca_reta("Tmp_alavanca_reta")
    L.DOC.recompute()
    sh = reta.Shape.copy()
    reta.removeObjectsFromDocument()
    L.DOC.removeObject(reta.Name)
    pz = L.val("piv_Z")
    base = L.DOC.getObject("R03_forma") or L.DOC.addObject("Part::Feature", "R03_forma")
    base.Shape = dobrar(sh, pz + L.val("arm_bZ0"), pz + L.val("arm_bZ1"), L.val("arm_dX"))
    base.Visibility = False
    b = L.body("R03_alavanca_braco")
    b.BaseFeature = base
    return b


def build_all():
    return [alavanca()]
