"""v4b - manche em pé estilo HOTAS (inspirado no Virpil Constellation Alpha), sobre uma extensão em Z regulável.

Primeiro passo: só a FORMA (maquete de pegada), com os comandos marcados como volumes.
Referencial do manche (mão DIREITA; o esquerdo é o espelho em x):
  z = para cima ao longo do cabo (z = 0 na base, onde encaixa na extensão)
  y = para a frente (gatilho), x = para a direita (lado de fora da mão direita)

Comandos (cabem nos componentes comprados, sem conflito; D-pad, START, SELECT e HOME na base):
  direito:  polegar (topo da cabeça) = analógico RS (clique R3) + B, X, Y;  indicador = gatilho R2 (SS49E);
            médio = A (botão M12 na frente, abaixo do gatilho);  mínimo = alavanca R1 (KW11)
  esquerdo: polegar = analógico LS (clique L3) + E2 (só 2 comandos: poupa o polegar);  indicador = gatilho L2;
            médio = E1;  mínimo = alavanca L1
"""
import math
import FreeCAD as App
import Part

V = App.Vector

# seções horizontais do cabo: (z, centro y, meia largura x, meia profundidade y)
# o cabo sobe inclinado para trás embaixo (apoio da palma) e curva para a FRENTE em cima, na cabeça
CABO = [(0, 0, 18, 24), (20, -4, 17, 25), (48, -8, 16, 24), (74, -6, 16.5, 24), (94, 2, 19, 26),
        (108, 13, 23, 30), (120, 25, 25, 31), (130, 36, 24, 27), (136, 45, 20, 19)]
N_SE = 2.6
# topo da cabeça (painel do polegar): plano que passa por P0 inclinado para trás (para o jogador)
PAINEL_P0 = V(0, 22, 122)
PAINEL_ANG = 38.0                     # graus em relação à horizontal, descendo para a frente
# comandos no painel: (nome, tipo, u = para a frente no painel, v = para a direita)
PAINEL_D = [("RS", "stick", -6, -5), ("Y", "M12", 16, -11), ("X", "M12", 10, 11), ("B", "M12", 28, 3)]
# frente: gatilho (indicador) e botão do médio; mínimo: alavanca embaixo
GATILHO = dict(z=(92, 108), y_raiz=26, larg=14, sai=14)
MEDIO = dict(z=72)
ALAV_MIN = dict(z=(12, 30), larg=16)
APOIO_PALMA = dict(z=0, esp=6, raio=34, centro=(14, -4))


def secao(z, yc, a, b, n=N_SE, k=32):
    pts = []
    for i in range(k):
        th = 2 * math.pi * i / k
        c, s = math.cos(th), math.sin(th)
        pts.append(V(a * math.copysign(abs(c) ** (2 / n), c), yc + b * math.copysign(abs(s) ** (2 / n), s), z))
    bs = Part.BSplineCurve()
    bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire(bs.toShape())


def painel_base():
    a = math.radians(PAINEL_ANG)
    n = V(0, -math.sin(a), math.cos(a))          # normal para cima e para trás
    u = V(0, math.cos(a), math.sin(a))           # para a frente no plano
    return n, u, V(1, 0, 0)


def ponto_painel(u, v, w=0.0):
    n, eu, ev = painel_base()
    return PAINEL_P0 + eu * u + ev * v + n * w


def corpo():
    c = Part.makeLoft([secao(*s) for s in CABO], True, False)
    n = painel_base()[0]
    caixa = Part.makeBox(400, 400, 400, V(-200, -200, 0))
    caixa.Placement = App.Placement(PAINEL_P0, App.Rotation(V(0, 0, 1), n))
    return c.cut(caixa)


def frente_y(z, c):
    d = c.distToShape(Part.makeLine(V(0, 90, z), V(0, -40, z)))
    return max(p[0].y for p in d[1])


def maquete():
    c = corpo()
    partes = []
    n, eu, ev = painel_base()
    for nome, tipo, u, v in PAINEL_D:
        p = ponto_painel(u, v)
        if tipo == "stick":
            partes += [Part.makeCylinder(5, 13, p - n, n), Part.makeCylinder(10.5, 4, p + n * 12, n)]
        else:
            partes.append(Part.makeCylinder(7, 6, p - n, n))
    g = GATILHO
    yf = frente_y(g["z"][0], c)
    gat = Part.makeBox(g["larg"], g["sai"], g["z"][1] - g["z"][0], V(-g["larg"] / 2, yf - 4, g["z"][0]))
    partes.append(gat.makeChamfer(2, gat.Edges))
    yf = frente_y(MEDIO["z"], c)
    partes.append(Part.makeCylinder(7, 6, V(0, yf - 1, MEDIO["z"]), V(0, 1, 0)))
    a = ALAV_MIN
    yf = frente_y(a["z"][1], c)
    lv = Part.makeBox(a["larg"], 6, a["z"][1] - a["z"][0], V(-a["larg"] / 2, yf + 4, a["z"][0]))
    partes.append(lv.makeChamfer(1.5, lv.Edges))
    partes.append(Part.makeBox(a["larg"], 10, 5, V(-a["larg"] / 2, yf - 2, a["z"][0])))
    ap = APOIO_PALMA                       # prato de apoio do lado de fora da mão (mínimo / borda da palma)
    pr = Part.makeCylinder(ap["raio"], ap["esp"], V(0, 0, ap["z"] - ap["esp"]))
    pr.scale(1.0)
    m = App.Matrix(); m.scale(1.0, 0.55, 1.0)
    pr = pr.transformGeometry(m)
    pr.translate(V(ap["centro"][0], ap["centro"][1], 0))
    partes.append(pr)
    for p in partes:
        c = c.fuse(p)
    return c.removeSplitter()


# ---------------------------------------------------------------------------------------------------------------
# extensão em Z (regulável), num plano LATERAL (visto pelo jogador): o poste sobe do lado de DENTRO da base,
# o braço deitado vai para FORA, e do cotovelo na ponta de fora o manche sobe inclinado para DENTRO.
# Cotovelo: dentes radiais + parafuso M8 com manípulo (eixo para a frente, y). Pé do manche: colar rosqueado (gira).
# Referencial do lado direito: x = para fora (direita), y = para a frente, z = para cima.
EXT = dict(poste_h=30, poste_r=15, braco_L=85, braco_larg=28, braco_alt=24, cotovelo_r=17, cotovelo_larg=30,
           inclina=25.0,          # graus: o manche inclina para DENTRO a partir da vertical (ajuste no cotovelo)
           tubo_L=34, tubo_r=14, colar_r=19, colar_h=12, gira=0.0)   # gira = rotação do manche no colar


def extensao():
    e = EXT
    poste = Part.makeCylinder(e["poste_r"], e["poste_h"], V(0, 0, 0))
    zb = e["poste_h"]
    braco = Part.makeBox(e["braco_L"], e["braco_larg"], e["braco_alt"], V(0, -e["braco_larg"] / 2, zb - 4))
    braco = braco.makeFillet(6, [ed for ed in braco.Edges if abs(ed.tangentAt(0).x) > 0.99])
    pc = V(e["braco_L"], -e["cotovelo_larg"] / 2, zb - 4 + e["braco_alt"] / 2)
    cot = Part.makeCylinder(e["cotovelo_r"], e["cotovelo_larg"], pc, V(0, 1, 0))
    manip = Part.makeCylinder(12, 10, pc - V(0, 10, 0), V(0, 1, 0))          # manípulo do M8, atrás (lado do jogador)
    a = math.radians(e["inclina"])
    d = V(-math.sin(a), 0, math.cos(a))
    base = pc + V(0, e["cotovelo_larg"] / 2, 0)
    tubo = Part.makeCylinder(e["tubo_r"], e["tubo_L"], base, d)
    colar = Part.makeCylinder(e["colar_r"], e["colar_h"], base + d * (e["tubo_L"] - e["colar_h"] - 2), d)
    ext = poste.fuse([braco, cot, manip, tubo, colar]).removeSplitter()
    topo = App.Placement(base + d * e["tubo_L"], App.Rotation(V(0, 1, 0), -e["inclina"]))
    topo = topo.multiply(App.Placement(V(), App.Rotation(V(0, 0, 1), e["gira"])))
    return ext, topo


def conjunto(lado="D"):
    ext, topo = extensao()
    g = maquete()
    g.Placement = topo
    sh = Part.makeCompound([ext, g])
    if lado == "E":
        sh = sh.mirror(V(0, 0, 0), V(1, 0, 0))
    return sh
