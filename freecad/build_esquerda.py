"""Grupo 7 - peças só da unidade esquerda, no referencial da direita (a montagem espelha em X):
E00/E01/E02 (base, ver build_base), E13 (ponta, ver build_manopla), E25/E26 tampa de ignição,
E27 cruz do D-pad e as referências compradas C03 (analógico Hall), C04 (chave 5 vias), C05 (chave de modo)."""
import FreeCAD as App
import lib_pd as L
from lib_pd import bx, cyl, sketch, extrude, hexagon

SX, SY, TOP = "stick_X", "stick_Y", "base_H"          # o botão Xbox fica onde a direita tem o analógico R
PIV_Y, PIV_Z = f"({SY} + 14)", f"({TOP} + 7)"           # eixo da dobradiça da ignição


def ignicao_base():
    """Moldura com as orelhas da dobradiça, presa no topo da E02 por 2 pares de ímãs Ø4 x 2."""
    b = L.body("E25_ignicao_moldura")
    bx(b, "moldura", f"{SX} - 17.5", f"{SX} + 17.5", f"{SY} - 19.5", f"{SY} + 17", TOP, f"{TOP} + 4")
    bx(b, "vao", f"{SX} - 11", f"{SX} + 11", f"{SY} - 11", f"{SY} + 11", f"{TOP} - 1", f"{TOP} + 5", sub=True)
    for i, (x0, x1) in enumerate(((f"{SX} - 17.5", f"{SX} - 12"), (f"{SX} + 12", f"{SX} + 17.5"))):
        bx(b, f"orelha{i}", x0, x1, f"{SY} + 10", f"{SY} + 17", f"{TOP} + 4", f"{TOP} + 10")
    cyl(b, "pino", "ign_pin_D / 2 + 0.05", 40, (f"{SX} - 20", PIV_Y, PIV_Z), (1, 0, 0), sub=True)
    for i, dx in enumerate((-14.25, 14.25)):
        cyl(b, f"ima{i}", 2.1, 2.1, (f"{SX} + {dx}", f"{SY} - 15.5", f"{TOP} - 0.01"), sub=True)
    return b


def ignicao_tampa():
    """Tampa basculante (gira em torno do pino, para trás) que cobre o botão Xbox."""
    b = L.body("E26_ignicao_tampa")
    bx(b, "casca", f"{SX} - 11.5", f"{SX} + 11.5", f"{SY} - 17", PIV_Y, f"{TOP} + 4", f"{TOP} + 14")
    cyl(b, "dobradica", 3, 23, (f"{SX} - 11.5", PIV_Y, PIV_Z), (1, 0, 0))
    bx(b, "oco", f"{SX} - 9.9", f"{SX} + 9.9", f"{SY} - 15.4", f"{SY} + 10.6", f"{TOP} + 3", f"{TOP} + 12", sub=True)
    bx(b, "aba", f"{SX} - 7", f"{SX} + 7", f"{SY} - 20", f"{SY} - 16.9", f"{TOP} + 10", f"{TOP} + 14")
    cyl(b, "pino", "ign_pin_D / 2 + 0.2", 40, (f"{SX} - 20", PIV_Y, PIV_Z), (1, 0, 0), sub=True)
    return b


def cruz_dpad():
    """Cruz do D-pad. z = 0 na face externa da parede; flange por dentro segura a cruz."""
    b = L.body("E27_cruz_dpad")
    a, w = "dpad_arm / 2", "dpad_w / 2"
    bx(b, "braco_h", f"-{a}", a, f"-{w}", w, "-wall_T", 3)
    bx(b, "braco_v", f"-{w}", w, f"-{a}", a, "-wall_T", 3)
    bx(b, "flange", -9, 9, -8, 8, "-wall_T - 1.2", "-wall_T")
    cyl(b, "encaixe_atuador", 1.9, 2, (0, 0, "-wall_T - 1.21"), sub=True)
    return b


def ref_analogico():
    """Referência do analógico Hall de reposição (Xbox One/Series, folha KS) com uma capa genérica.
    z = 0 na face de cima do painel; a placa (suporte R33) fica em z = h0."""
    import build_manche as MC
    h0 = MC.ANALOGICO["h0"]
    b = L.body("C03_analogico_hall")
    bx(b, "quadro", -6.55, 6.55, -6.55, 6.55, h0, h0 + 11.7)
    cyl(b, "domo", 6, 1.1, (0, 0, h0 + 11.7))
    cyl(b, "haste", 2, 6.65, (0, 0, h0 + 12.8))
    # lado +x livre (é o que fica junto da parede da cabeça): clique em +y, sensores em -x e -y
    bx(b, "clique", -4.5, 4.5, 6.55, 11.6, h0, h0 + 6.45)
    bx(b, "sensor_1", -10.2, -6.55, -4.8, 4.8, h0, h0 + 11.2)
    bx(b, "sensor_2", -4.8, 4.8, -10.2, -6.55, h0, h0 + 11.2)
    cyl(b, "capa_haste", 4.5, 6, (0, 0, h0 + 14.45))
    cyl(b, "capa", 9.5, 2.5, (0, 0, h0 + 20.45))
    return b


def ref_chave5():
    """Referência: chave de navegação 5 vias DIP 10 x 10 x 10 soldada numa plaquinha 21 x 16 (furos M2 a ±8,5), presa por 2
    parafusos M2 nas colunas do painel E13. z = 0 no topo do painel."""
    import build_manche as MC
    d = MC.DPAD
    b = L.body("C04_chave_5vias")
    zt = d["topo_haste"]                     # topo da haste
    zb = zt - 10                             # face de cima da plaquinha (a chave tem 10 mm de altura)
    pu, pv, pt = d["placa"]
    bx(b, "placa", -pu, pu, -pv, pv, zb - pt, zb)
    for i, dx in enumerate((-d["colunas"][0], d["colunas"][0])):
        cyl(b, f"furo{i}", 1.1, 3, (dx, 0, zb - 2), sub=True)
    bx(b, "corpo", -5, 5, -5, 5, zb, zb + d["corpo"])
    rc, hc = d["colar"]
    cyl(b, "colar", rc, hc, (0, 0, zb + d["corpo"]))
    q = d["haste"] / 2
    bx(b, "haste", -q, q, -q, q, zb + d["corpo"] + hc, zt)
    return b


def ref_chave_modo():
    """Referência: chave alavanca ON/OFF (foto do usuário): corpo 23 x 13,5, altura total 41,6, rosca
    suposta 12 mm, porca sextavada por cima. z = 0 no topo da tampa; a alavanca vira para frente/trás (y)."""
    b = L.body("C05_chave_modo")
    bx(b, "corpo", -6.75, 6.75, -11.5, 11.5, "-wall_T - 17", "-wall_T")
    cyl(b, "bucha", "mode_D / 2 - 0.2", "wall_T + 9", (0, 0, "-wall_T"))
    sk = sketch(b, "porca", "XY", (0, 0, 0))
    hexagon(sk, 0, 0, 14)
    extrude(b, "porca_pad", sk, 2.5)
    cyl(b, "alavanca", 1.6, 13, (0, 0, 9))
    cyl(b, "ponta", 2.6, 3, (0, 0, 22))
    return b


def build_all():
    import build_base, build_manopla
    c = build_base.build_casca("E")
    import build_manche
    out = [build_base.build_bandeja(c, "E"), build_base.build_tampa(c, "E"),
           ignicao_base(), ignicao_tampa(), ref_analogico(), ref_chave5(), ref_chave_modo(),
           build_manche.chapeu_dpad()]           # v5: o D-pad foi para a base; o manche esquerdo é o espelho do direito
    return out
