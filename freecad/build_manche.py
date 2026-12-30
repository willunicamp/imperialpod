"""v2 - manopla = réplica do manche de referência (fotos do usuário), deitada no lugar da manopla da v1.

Referencial do MANCHE (como nas fotos, em pé): u = altura a partir da face da alavanca (u = 0 em
x = grip_L), f = frente (lado do gatilho), r = direita. O manche é deitado na manopla assim:
    u -> -X (a cabeça fica na ponta),  f -> +Y (gatilho para a frente),  r -> +Z
ou seja, o lado esquerdo do manche (onde fica o botão do toco, circulado nas fotos) fica para BAIXO.
A unidade esquerda é o espelho (manche de mão esquerda).

Partes, de baixo para cima no manche:
  cabo liso desde a face da alavanca (sem aba), com o botão Menu/View na frente, perto da base;
  cabo em retângulo de cantos chanfrados a 45°, levemente em S; toco do botão lateral (RB/LB) à esquerda,
  apontando para cima/trás; cabeça em bloco com bico para a frente e o painel do polegar no alto,
  virado para trás; gatilho sob o bico, girando em torno do eixo r (= Z da manopla).

Casca oca dividida em duas metades no plano r = 0 (como uma empunhadura de pistola): R12 = lado -r (de baixo, com os
botões laterais) e R31 = lado +r (de cima, com a placa de console). O espigão também é dividido: o encaixe do braço
abraça as duas metades. O pino do gatilho fica preso entre elas; o painel fecha a abertura da cabeça.
"""
import math
import FreeCAD as App
import Part
import lib_pd as L
from lib_pd import cyl, bx

V = App.Vector
G0 = 100.0             # x da face da alavanca (= grip_L): u = 0


def S(r, f, u):
    """Ponto do referencial do manche -> manopla."""
    return V(G0 - u, f, r)


def D(r, f, u):
    """Direção do referencial do manche -> manopla (normalizada)."""
    d = V(-u, f, r); d.normalize()
    return d


# --- forma (referencial do manche; medidas em mm) ---
# SEM ARREDONDAR EM VOLTA DO EIXO: toda seção é um retângulo com os cantos chanfrados a 45° (octógono);
# ao longo do comprimento o loft é suave (pode curvar levemente). Quinas vivas levam chanfro de 45°.
CH = 1.5               # chanfro das quinas vivas (gatilho, topo dos tocos)
# cabo: (u, centro f, meia largura r, meia profundidade f, chanfro 45°)
# cabo quase reto e fino; no alto as costas curvam para a FRENTE até a borda de baixo do painel e a
# frente entra direto na parte de baixo do bico (medidas tiradas da foto de lado do manche)
# sem aba: o cabo nasce direto na face da alavanca (seção do antigo colar) e sobe liso
CABO = [(0, 0, 17, 17, 6), (14, 0.5, 16.5, 18.5, 7), (50, 0.5, 16.5, 18.5, 7), (77, 0, 16.5, 18.5, 7),
        (99, 1.5, 17, 18, 7), (112, 4.5, 19, 18, 7.5), (118, 6, 20, 16.5, 7.5)]
# cabeça: construída da FRENTE (bico) para TRÁS, em seções nos planos f = const:
# (f, centro u, meia largura r, meia altura u, chanfro); termina no painel inclinado na traseira
# v2 "império": cabeça em BLOCO - laterais planas e paralelas (meia largura r constante), bico largo e
# reto, chanfros pequenos; o canto de baixo do lado do RB/LB (-r) leva chanfro maior (folga do botão).
# chanfros por canto: (cima +r, baixo +r, baixo -r, cima -r)
CABECA = [(66, 121, 31, 12, (3, 3, 8, 3)), (52, 127, 31, 19, (4, 4, 10, 4)), (30, 135, 31, 30, (5, 5, 10, 5))]
PAINEL_CH = (5, 5, 10, 5)
# bojo: a cabeça engorda logo atrás do painel para caber a base dos módulos dos analógicos (31 x 22 mm,
# ~11 mm abaixo da face do painel), que ficam no canto de baixo do painel
# A seção acompanha a forma natural da cabeça nessa profundidade e só cresce no canto de baixo do lado
# do analógico (chanfro menor); o canto do lado do botão RB/LB fica como estava.
# desl = (para cima, para +v); c = chanfros (cima+v, baixo+v, baixo-v, cima-v)
PAINEL_BOJO = dict(w=-14, half=(32.9, 31.3), c=(5, 4, 12.5, 5), desl=(-2.4, 0.3))
PAINEL_GUIA = 4
PLACA_T = 3
# painel do polegar PARALELO ao final das costas do cabo (que inclinam ~17° para a frente): a borda de
# baixo do painel continua a linha das costas, e o painel sobe por essa mesma direção
PAINEL = dict(c=tuple(S(0, -1.4, 148.4)), n=tuple(D(0, -1, 0.32)), half=(32, 31), placa=(29, 28), placa_c=3)
# ressaltos em volta dos comandos (raio, altura): removidos (altura 0) - painel liso, comandos direto na placa
RESSALTO = {"M12": (10.5, 0), "stick": (14, 0), "hat": (12, 0)}
PAINEL_DIR = {"RS": ("stick", 17, 13.2), "Y": ("M12", -9, 8.1), "A": ("M12", -9, -16.1),
              "X": ("M12", -21.1, -4), "B": ("M12", 3.1, -4)}
# esquerdo (v2.1, depois do teste impresso): o D-pad desce para a fileira de baixo, ao lado do analógico, e
# os botões E1/E2 ficam lado a lado na fileira de cima, o mais baixo que o módulo do analógico deixa
PAINEL_ESQ = {"LS": ("stick", 17, 13.2), "DPAD": ("hat", 14.5, -9), "E1": ("M12", -5, 12), "E2": ("M12", -5, -12)}
# chave 5 vias DIP 10 x 10 x 10 (z = 0 no topo do painel): corpo 5 mm, colar redondo, haste quadrada que entra
# justa no chapéu. A haste real é estimada (□2,5 pela folha da versão SMD): confira com paquímetro.
DPAD = dict(haste=2.5, folga=0.05, encaixe=3.0, topo_haste=-0.7, corpo=5.0, colar=(2.4, 1.6),
            placa=(10.5, 8, 1.6), colunas=(8.5, 2.5, 0.8), giro=0)    # plaquinha 21 x 16 (v2.1: era 28 x 16); giro no painel
# botões laterais: raiz (r, f, u), direção (r, f, u), comprimento do toco, raio, furo e alongamento da base
# (nerv: o toco nasce do cabo como um galho, com a base esticada para o lado da alavanca; None = cilindro)
LATERAIS = {
    "ombro": dict(raiz=(-14, 0, 88), dir=(-0.643, -0.1, 0.766), L=26, R=12.5, furo="btn16_hole / 2", nerv=2.0),
    "colar": dict(raiz=(-5, 8, 66), dir=(-0.5, 1, 0), L=14, R=10, furo="btn12_hole / 2", nerv=None),
}
# visual "imperial vintage" (sem mudar a posição de nenhum comando):
#   frisos: sulcos octogonais em série no cabo (u0..u1, passo, largura, profundidade)
#   junta:  sulcos em volta da cabeça, paralelos ao painel (profundidades w atrás do painel)
#   grade:  fendas verticais no bico (posições r, faixa u, largura, profundidade)
#   cinta:  anel saliente na base do cabo (u0..u1, saliência, chanfro)
IMPERIAL = dict(
    frisos=dict(u0=30, u1=72, passo=6, larg=2.0, prof=1.2),
    junta=dict(w=(-20, -24), larg=1.5, prof=1.0, u_min=117),   # só na cabeça (u >= u_min)
    grade=dict(r=(-18, -13.5, -9, -4.5, 0, 4.5, 9, 13.5, 18), u0=113, u1=129, larg=1.8, prof=2.5),
    cinta=dict(u0=2, u1=10, sal=1.5, ch=0.7),
)
# gatilho: perfil (f, u) em volta do eixo (brake_py, grip_L - brake_px), largura em r
GATILHO_ESPELHO = 74       # f -> 74 - f: o perfil abaixo é espelhado (côncavo para a frente)
GATILHO = [(29, 113), (36, 115), (42, 111), (44, 102), (44, 94), (42, 87), (38, 83), (33, 84), (32, 88), (34, 95), (33, 102), (30, 107)]
GATILHO_W = 14
FENDA = dict(r=8.5, f0=26, f1=48, u0=92, u1=118)       # fenda na cabeça para o gatilho girar
def frame():
    """Referencial do painel: centro P, a (direita), v (cima), n (normal para fora)."""
    n = V(*PAINEL["n"]); n.normalize()
    z = V(0, 0, 1)
    v = z - n * z.dot(n); v.normalize()
    a = v.cross(n); a.normalize()
    return V(*PAINEL["c"]), a, v, n


def rot_cols(c1, c2, c3):
    return App.Rotation(App.Matrix(c1.x, c2.x, c3.x, 0, c1.y, c2.y, c3.y, 0, c1.z, c2.z, c3.z, 0, 0, 0, 0, 1))


def painel_placement(pa=0.0, pv=0.0, w=0.0):
    """Placement de um ponto (pa, pv) do painel, w para fora; eixo z local = normal do painel."""
    P, a, v, n = frame()
    return App.Placement(P + a * pa + v * pv + n * w, rot_cols(a, v, n))



def _secao(cy, cz, A, B, p, n=48):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s_ = math.cos(t), math.sin(t)
        pts.append((cy + A * math.copysign(abs(c) ** (2 / p), c), cz + B * math.copysign(abs(s_) ** (2 / p), s_)))
    return pts


def _oct(cy, cz, hy, hz, c):
    if isinstance(c, (tuple, list)):
        return _oct4(cy, cz, hy, hz, c)
    """Octógono (retângulo de cantos chanfrados a 45°), começando no lado +y perto do canto +z e
    girando para +z, como as seções arredondadas antigas (mantém a correspondência dos vértices)."""
    return [(cy + hy, cz + hz - c), (cy + hy - c, cz + hz), (cy - hy + c, cz + hz), (cy - hy, cz + hz - c),
            (cy - hy, cz - hz + c), (cy - hy + c, cz - hz), (cy + hy - c, cz - hz), (cy + hy, cz - hz + c)]


def _oct4(cy, cz, hy, hz, cs):
    """Octógono com chanfro de 45° próprio em cada canto: cs = (+y+z, -y+z, -y-z, +y-z); mesma ordem de _oct."""
    c1, c2, c3, c4 = cs
    return [(cy + hy, cz + hz - c1), (cy + hy - c1, cz + hz), (cy - hy + c2, cz + hz), (cy - hy, cz + hz - c2),
            (cy - hy, cz - hz + c3), (cy - hy + c3, cz - hz), (cy + hy - c4, cz - hz), (cy + hy, cz - hz + c4)]


def _poly(pts):
    return Part.makePolygon(list(pts) + [pts[0]])


def _bspline(pts):
    bs = Part.BSplineCurve(); bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire(bs.toShape())


def _secao_u(u, fc, A, B, p):
    """Seção num plano u = const: começa na frente (f máx) e gira para +r."""
    return _poly([S(r, f, u) for f, r in _oct(fc, 0, B, A, p)])


def _secao_f(f, uc, A, B, p):
    """Seção num plano f = const (cabeça): começa em cima (u máx) e gira para +r, como a do painel."""
    return _poly([S(r, f, u) for u, r in _oct(uc, 0, B, A, p)])


def _secao_painel(w, encolhe=0.0, half=None, ch=None, desl=(0, 0)):
    P, a, v, n = frame()
    Q = P + n * w + (-a) * desl[0] + v * desl[1]
    ha, hv = half or PAINEL["half"]
    c = tuple(x - encolhe * 0.4 for x in PAINEL_CH) if ch is None else ch
    return _poly([Q + (-a) * f + v * r for f, r in _oct(0, 0, ha - encolhe, hv - encolhe, c)])


def _secoes_cabeca():
    """Seções da cabeça, do bico para o painel: f = const, depois o bojo atrás do painel, a guia e o painel."""
    b = PAINEL_BOJO
    return ([_secao_f(*s) for s in CABECA] + [_secao_painel(b["w"], half=b["half"], ch=b["c"], desl=b["desl"]),
            _secao_painel(-PAINEL_GUIA, 0.5), _secao_painel(0)])


def lateral(nome):
    """(raiz, eixo, topo) de um botão lateral, na manopla."""
    b = LATERAIS[nome]
    S0 = S(*b["raiz"]); d = D(*b["dir"])
    return S0, d, S0 + d * b["L"]


def lateral_placement(nome):
    S0, d, T = lateral(nome)
    return App.Placement(T, App.Rotation(V(0, 0, 1), d))


def toco(nome):
    """Toco do botão: cilindro no topo que se abre, na raiz, numa base alongada para o lado da alavanca,
    nascendo do cabo como um galho (como no manche)."""
    b = LATERAIS[nome]
    S0, d, T = lateral(nome)
    R = b["R"]
    X = V(1, 0, 0)                                      # ao longo do cabo, para o lado da alavanca
    w = d.cross(X)
    if w.Length < 1e-6:
        w = d.cross(V(0, 1, 0))
    w.normalize()
    ub = w.cross(d); ub.normalize()
    if ub.dot(X) < 0:
        ub = -ub; w = -w
    c8 = R * 0.41                                       # octógono quase regular, chanfros a 45°

    def anel(c, a1, a2, ch):
        return _poly([c + ub * y + w * z for y, z in _oct(0, 0, a1, a2, ch)])
    Lt = b["L"]
    if b["nerv"] is None:
        ws = [anel(S0, R, R, c8), anel(S0 + d * (Lt - CH), R, R, c8), anel(T, R - CH, R - CH, c8 - CH * 0.41)]
        return Part.makeLoft(ws, True, True, False)
    n = b["nerv"]                                       # alargamento da base (saliência no ombro)
    ws = [anel(S0 - d * 8, R * n * 0.5, R * 0.9, c8),                     # base enterrada no cabo
          anel(S0 + d * (Lt * 0.4), R * 1.15, R, c8),                     # saliência
          anel(S0 + d * (Lt - CH), R, R, c8),                             # prisma
          anel(T, R - CH, R - CH, c8 - CH * 0.41)]                       # quina do topo chanfrada a 45°
    corpo = Part.makeLoft(ws[:3], True, False, False, 2)                # suave ao longo do comprimento
    topo = Part.makeLoft(ws[2:], True, True, False)                     # chanfro do topo: faces retas
    return corpo.fuse(topo).removeSplitter()


def _maior_face(fatia):
    ws = [w for w in fatia if w.isClosed()]
    return max((Part.Face(w) for w in ws), key=lambda fc: fc.Area)


def _anel_sulco(corpo, larg, prof):
    """Cortador de um sulco em volta do corpo no plano z = 0 do referencial de `corpo` (já transformado):
    laje de largura `larg` menos a seção do corpo recuada `prof` (cantos vivos, sem arredondar)."""
    fc = _maior_face(corpo.slice(V(0, 0, 1), 0))
    try:
        dentro = fc.makeOffset2D(-prof, 2)          # cantos vivos
    except Exception:
        dentro = fc.makeOffset2D(-prof, 0)          # fallback (só no fundo do sulco, não aparece)
    laje = Part.makeBox(600, 600, larg, V(-300, -300, -larg / 2))
    nucleo = dentro.extrude(V(0, 0, larg + 2))
    nucleo.translate(V(0, 0, -larg / 2 - 1))
    return laje.cut(nucleo)


def _ref_u(u):
    """Placement com z = eixo do manche (u) e origem em u: transforma o corte de volta à manopla."""
    return App.Placement(S(0, 0, u), App.Rotation(V(0, 0, 1), V(-1, 0, 0)))


def estilo_imperial(f):
    im = IMPERIAL
    # frisos no cabo
    fr = im["frisos"]
    u = fr["u0"]
    while u <= fr["u1"] + 1e-6:
        pl = _ref_u(u)
        c = _anel_sulco(f.transformGeometry(pl.inverse().toMatrix()), fr["larg"], fr["prof"])
        c.Placement = pl
        f = f.cut(c)
        u += fr["passo"]
    # junta em volta da cabeça, paralela ao painel
    jt = im["junta"]
    for w in jt["w"]:
        pl = painel_placement(0, 0, w)
        c = _anel_sulco(f.transformGeometry(pl.inverse().toMatrix()), jt["larg"], jt["prof"])
        c.Placement = pl
        c = c.common(Part.makeBox(600, 600, 600, V(G0 - jt["u_min"] - 600, -300, -300)))   # não risca o cabo
        f = f.cut(c)
    # grade no bico (face da frente da cabeça, plano f = CABECA[0][0])
    gr = im["grade"]
    fn = CABECA[0][0]
    for r in gr["r"]:
        f = f.cut(Part.makeBox(gr["u1"] - gr["u0"], gr["prof"] + 1, gr["larg"],
                               S(r - gr["larg"] / 2, fn - gr["prof"], gr["u1"])))
    return f


def cinta():
    """Anel saliente na base do cabo (octógono das seções do cabo, afastado `sal`), quinas chanfradas a 45°."""
    ci = IMPERIAL["cinta"]
    um = (ci["u0"] + ci["u1"]) / 2
    (ua, fa, ra, ba, ca), (ub, fb, rb, bb, cb) = CABO[0], CABO[1]
    t = (um - ua) / (ub - ua)
    lerp = lambda x, y: x + (y - x) * t
    d = ci["sal"]
    fc, A, B, c = lerp(fa, fb), lerp(ra, rb) + d, lerp(ba, bb) + d, lerp(ca, cb) + d * (2 - 2 ** 0.5)
    a = Part.Face(_secao_u(ci["u1"], fc, A, B, c)).extrude(V(ci["u1"] - ci["u0"], 0, 0))
    try:
        a = a.makeChamfer(ci["ch"], a.Edges)
    except Exception:
        pass
    return a


def forma():
    cabo = Part.makeLoft([_secao_u(*s) for s in CABO], True, False, False, 3)
    cabeca = Part.makeLoft(_secoes_cabeca(), True, False, False, 2)
    # funde uma peça por vez: a fusão múltipla + removeSplitter deixa o sólido inválido aqui
    f = estilo_imperial(cabo.fuse(cabeca))
    for p in [cinta()] + [toco(n) for n in LATERAIS]:
        f = f.fuse(p)
    # sem removeSplitter (ele deixa o sólido inválido nesta forma); fix() corrige a orientação das faces
    s0 = f.Solids[0].copy()
    s0.fix(1e-6, 1e-6, 1e-6)
    return s0


def pivo():
    """Eixo do gatilho (na manopla): x = brake_px, y = brake_py; no manche u = G0 - brake_px, f = brake_py."""
    return L.val("brake_px"), L.val("brake_py")


def forma_gatilho():
    px, py = pivo()
    uc, fc = G0 - px, py
    g = Part.Face(_poly([S(-GATILHO_W / 2, GATILHO_ESPELHO - f, u) for f, u in GATILHO])).extrude(V(0, 0, GATILHO_W))
    try:
        g = g.makeChamfer(CH, g.Edges)
    except Exception:
        pass
    c = CAUDA
    cauda = _bloco(-c["r"], c["r"], c["f0"], c["f1"], uc, c["u1"])
    try:
        cauda = cauda.makeChamfer(0.6, cauda.Edges)
    except Exception:
        pass
    g = g.fuse(cauda)
    for x in (Part.makeCylinder(1.6, GATILHO_W + 2, S(-GATILHO_W / 2 - 1, fc, uc), V(0, 0, 1)),
              _cil(S(-MEC_R, c["f1"] + 0.01, MEC_U), V(0, -1, 0), *IMA_G),
              _cil(S(MEC_R, c["f1"] + 0.01, MEC_U), V(0, -1, 0), MOLA_G[0], MOLA_G[1])):
        g = g.cut(x)
    return g.Solids[0] if len(g.Solids) == 1 else g


# --- casca e divisão em metades ---
PAREDE = 2.8                 # cabo (os frisos tiram 1,2)
PAREDE_CAB = 3.3             # cabeça (as juntas tiram 1,0)
PORCA = {"ombro": 11.1, "colar": 8.3}      # raio livre da porca dentro dos tocos (M16 e M12)
PAREDE_BOTAO = 2.4           # parede que o botão aperta
PAREDE_BICO = 4.5            # frente do bico (a grade tira 2,5)
ABERTURA = dict(half=(26.9, 25.5), c=4, borda=3.2)     # abertura atrás do painel e espessura da borda onde ele apoia
PAINEL_PARAF = [(-25.5, 24.5), (-25.5, -24.5), (22, -24.5)]    # ímãs Ø4 x 2 do painel (pa, pv); o 4º canto é do analógico
FIO_R = 5.0                  # passagem dos fios pelo espigão
MIOLO_U = 9                  # abaixo disso o cabo é maciço (cinta e raiz do espigão)
# parafusos M3 x 20 escareados que unem as metades, ao longo de r, entrando por baixo (-r): (f, u, raio da torre,
# direção (f, u) da fenda lateral por onde a porca M3 entra na torre da metade de cima)
UNIAO = [(-12.5, 20, 3.8, (1, 0)), (-12.5, 78, 3.8, (1, 0)), (54, 135.2, 4.6, (-1, 0)), (34, 154, 4.6, (0, -1))]
UNIAO_CABECA = -12.0         # r da face maior da cabeça escareada (Ø6, 90°); a ponta fica em r = +8
PORCA_M3 = dict(r=(3.5, 6.2), af=5.8, fora=6.0)   # fenda da porca (2,4 x 5,5 entre faces) na torre de cima
PINO_L = 15.2                # meio comprimento do alojamento do pino do gatilho (pino de aço de 3 x 30)


# mecanismo do gatilho: cauda acima do pino, dentro da cabeça. Puxar leva a cauda para a frente (+f), comprimindo a
# mola (lado +r) e aproximando o ímã (lado -r) do SS49E, que fica no apoio da frente
CAUDA = dict(f0=33, f1=39, u1=128, r=6.5)
MEC_U, MEC_R = 123, 3.5      # altura e afastamento lateral do ímã (r = -MEC_R) e da mola (r = +MEC_R)
APOIO = dict(f0=44.2, f1=49.4, u0=110, u1=128, r_cima=14)     # batente de fim de curso, sensor e assento da mola
REPOUSO = dict(f0=28.5, f1=32.9, u0=120.5, u1=128)            # batente de repouso
IMA_G = (2.1, 2.1)           # bolso do ímã 4 x 2: raio, profundidade
MOLA_G = (2.4, 3.0, 2.5)     # bolsos da mola 4 x 12: raio, profundidade na cauda e no apoio
SENSOR = dict(pele=0.8, esp=1.8, larg=4.4, fundo=5.2, fios=2.0)   # SS49E (4 x 3 x 1,5): entra pela face do corte


# suportes no cabo. Motor 130 (corpo Ø20 com faces retas a 15,3, 25 de comprimento) deitado no eixo u, igual nos
# dois manches: corpo embaixo (terminais para baixo, junto da curva dos fios), peso excêntrico em cima girando solto
MOTOR = dict(f=2, u0=14, u1=39, D=20, plano=15.3, folga=0.2, nervuras=((16, 19), (33, 36)), peso=(39.5, 51.3), R_peso=10)
CANAL = dict(f=9, r=7)       # canto livre nas nervuras do motor (f >= 9, |r| >= 7) para os 6 fios
# placas deitadas na metade de cima. O ADS1115 desce entre os postes do MCP23017 e desliza no trilho até o batente;
# o MCP23017 encaixa a borda da frente no rasgo e gira para dentro (atrás é aberto: um pingo de cola quente segura)
PLACA_R = (6, 8.2)           # rasgo do trilho (placa de 1,6 mm); componentes para cima
PLACAS = {"ADS1115": dict(f=(-7.8, 10.2), u=(54, 82), postes=((55, 57.5), (75, 77.5)), aba=True),
          "MCP23017": dict(f=(-9, 12), u=(83, 109), postes=((85, 87.5), (102, 104.5)), aba=False)}
SAIDA = dict(u=-12, r=-2, R=4.5)      # recorte do espigão alinhado com o furo de passagem do braço
TRAVA = dict(u=-5, r=7.5)             # rebaixo no espigão para a ponta do M3 x 12 que trava o manche no braço


def suportes():
    """Nervuras do motor (duas metades) e postes com rasgo para as placas (metade de cima)."""
    out = []
    m, k = MOTOR, CANAL
    vao = _cil(S(0, m["f"], m["u0"] - 1), V(-1, 0, 0), m["D"] / 2 + m["folga"], m["u1"] - m["u0"] + 2)
    h = m["plano"] / 2 + m["folga"]                       # faces retas viradas para r: as nervuras travam o giro
    vao = vao.common(_bloco(-h, h, -60, 60, m["u0"] - 2, m["u1"] + 2))
    for u0, u1 in m["nervuras"]:
        n = _bloco(-60, 60, -60, 60, u0, u1).cut(vao)
        for r0, r1 in ((-60, -k["r"]), (k["r"], 60)):
            n = n.cut(_bloco(r0, r1, k["f"], 60, u0 - 1, u1 + 1))
        out.append(n)
    for p in PLACAS.values():
        f0, f1 = p["f"]
        rasgo = _bloco(*PLACA_R, f0 - 0.2, f1 + 0.2, 0, 200)
        for u0, u1 in p["postes"]:
            tras = _bloco(0, 60, -20, f0 + 1, u0, u1).cut(rasgo)
            out.append(tras if p["aba"] else tras.cut(_bloco(-1, PLACA_R[1], f0 - 0.2, 60, u0 - 1, u1 + 1)))
            out.append(_bloco(0, 60, f1 - 1, 19, u0, u1).cut(rasgo))
    f0, f1 = PLACAS["ADS1115"]["f"]                       # fim de curso das placas
    out.append(_bloco(0, 60, f1 - 1, 19, 51.5, 53.8))
    return out


def motor_placement():
    """Eixo z local ao longo de +u, x local = r (faces retas em x = ±plano/2), origem no fundo do corpo."""
    m = MOTOR
    return App.Placement(S(0, m["f"], m["u0"]), rot_cols(V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0)))


def motor_130():
    """Envelope do motor 130 (local): corpo em D e o volume varrido pelo peso."""
    m = MOTOR
    h = m["plano"] / 2
    L0 = m["u1"] - m["u0"]
    corpo = Part.makeCylinder(m["D"] / 2, L0).common(Part.makeBox(2 * h, 30, L0, V(-h, -15, 0)))
    p0, p1 = m["peso"]
    return corpo.fuse(Part.makeCylinder(m["R_peso"], p1 - p0, V(0, 0, p0 - m["u0"])))


def ref_motor():
    b = L.DOC.getObject("C10_motor_130") or L.DOC.addObject("Part::Feature", "C10_motor_130")
    b.Shape = motor_130()
    b.Visibility = False                                  # aparece só pelos links da montagem
    return b


# analógico Hall de reposição (folha KS: corpo 13,1 x 13,1, topo do quadro 11,7, ponta da haste 19,45 acima da placa,
# 4 pernas Ø1,2 do quadro em 10,0 x 12,6; girado com o lado sem sensor para +x). Ele vai num suporte impresso que desliza no rasgo da casca, no lugar da
# placa de 31 x 22. z local do painel: 0 na face de cima; h0 = face de cima do suporte (onde o analógico assenta)
ANALOGICO = dict(h0=-14.6, fundo=-18.6, alma=1.2, trilho=2.0, pernas=(6.3, 5.0), r_perna=0.75)   # pernas: 12,6 em x, 10,0 em y


def suporte_analogico():
    """Suporte do analógico (impresso, igual nos dois manches): alma de 1,2 mm com as 4 pernas do quadro e janelas para
    os pinos dos sensores e do clique; por baixo fica aberto para soldar os fios. Simétrico: serve virado para qualquer lado."""
    a = ANALOGICO
    b = L.body("R33_suporte_analogico")
    e = a["h0"] - a["fundo"]
    bx(b, "placa", -15.5, 15.5, -11, 11, -e, 0)
    bx(b, "vao", -15.5 + a["trilho"], 15.5 - a["trilho"], -12, 12, -e - 1, -a["alma"], sub=True)
    px, py = a["pernas"]
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        cyl(b, f"perna{i}", a["r_perna"], 3, (sx * px, sy * py, -2), sub=True)
    for s in (1, -1):
        y0, y1 = sorted((s * 7.3, s * 10.3))
        bx(b, f"pinos_y{s}", -6.5, 6.5, y0, y1, -2, 1, sub=True)
        y0, y1 = sorted((s * 6.8, s * 13.5))
        bx(b, f"clique_y{s}", -4.6, 4.6, y0, y1, -2, 1, sub=True)
        x0, x1 = sorted((s * 7.5, s * 10.3))
        bx(b, f"pinos_x{s}", x0, x1, -6.5, 6.5, -2, 1, sub=True)
    return b


def _bloco(r0, r1, f0, f1, u0, u1):
    return Part.makeBox(u1 - u0, f1 - f0, r1 - r0, S(r0, f0, u1))


def bolsos_apoio():
    """Bolso do sensor (metade de baixo) e assento da mola (metade de cima) no apoio da frente."""
    f, q = APOIO["f0"], SENSOR
    a = q["larg"] / 2
    return [_bloco(-q["fundo"], 0.01, f + q["pele"], f + q["pele"] + q["esp"], MEC_U - a, MEC_U + a),
            _bloco(-q["fios"], 0.01, f + q["pele"], APOIO["f1"] + 1, MEC_U - a, MEC_U + a),       # saída dos fios
            _cil(S(MEC_R, f - 0.01, MEC_U), V(0, 1, 0), MOLA_G[0], MOLA_G[2]),
            _bloco(0, MEC_R, f - 0.01, f + MOLA_G[2] - 0.01, MEC_U - MOLA_G[0], MEC_U + MOLA_G[0])]  # em U: a mola entra ao fechar


def cavidade():
    w = PAREDE
    cabo = Part.makeLoft([_secao_u(u, fc, A - w, B - w, c - 0.586 * w) for u, fc, A, B, c in CABO], True, False, False, 3)
    cabo = cabo.common(Part.makeBox(300, 300, 300, V(G0 - MIOLO_U - 300, -150, -150)))
    enc = lambda c: tuple(max(x - 0.586 * w, 0.8) for x in c)
    (f0, u0, A0, B0, c0), (f1, u1, A1, B1, c1) = CABECA[0], CABECA[1]
    t = PAREDE_BICO / (f0 - f1)
    lerp = lambda x, y: x + (y - x) * t
    secs = [(f0 - PAREDE_BICO, lerp(u0, u1), lerp(A0, A1), lerp(B0, B1), tuple(map(lerp, c0, c1)))] + CABECA[1:]
    ws = [_secao_f(f, u, A - PAREDE_CAB, B - PAREDE_CAB, enc(c)) for f, u, A, B, c in secs]
    b = PAINEL_BOJO
    ws.append(_secao_painel(b["w"], half=(b["half"][0] - w, b["half"][1] - w), ch=enc(b["c"]), desl=b["desl"]))
    ws.append(_secao_painel(-ABERTURA["borda"], half=(PAINEL["half"][0] - w - 0.3, PAINEL["half"][1] - w - 0.3), ch=enc(PAINEL_CH)))
    cab = Part.makeLoft(ws, True, False, False, 2)
    boca = Part.Face(_secao_painel(-ABERTURA["borda"] - 2, half=ABERTURA["half"], ch=ABERTURA["c"]))
    boca = boca.extrude(frame()[3] * (ABERTURA["borda"] + 4))
    return cabo, cab, boca


def _cil(p, d, r, h):
    return Part.makeCylinder(r, h, p, d)


def reforcos():
    """O que volta a ser cheio dentro da casca: torres dos parafusos, apoios do pino e do painel."""
    Z = V(0, 0, 1)
    out = [_cil(S(-60, f, u), Z, R, 120) for f, u, R, _ in UNIAO]
    px, py = pivo()
    out += [_cil(V(px, py, z), Z, 4.5, 40) for z in (GATILHO_W / 2 + 0.4, -GATILHO_W / 2 - 0.4 - 40)]
    n = frame()[3]
    out += [_cil(painel_placement(a, v, -11).Base, n, 3.6, 11) for a, v in PAINEL_PARAF]
    b = REPOUSO
    out.append(_bloco(-60, 60, b["f0"], b["f1"], b["u0"], b["u1"]))
    b = APOIO                                        # em cima ele para antes das luzes do console
    out.append(_bloco(-60, b["r_cima"], b["f0"], b["f1"], b["u0"], b["u1"]))
    out += suportes()
    return out


def furos():
    Z = V(0, 0, 1)
    out = []
    pm = PORCA_M3
    for f, u, R, (df, du) in UNIAO:
        out.append(_cil(S(UNIAO_CABECA - 60, f, u), Z, 3.2, 60))                         # acesso da chave
        out.append(Part.makeCone(3.2, 1.7, 1.5, S(UNIAO_CABECA, f, u), Z))                 # escareado 90°
        out.append(_cil(S(UNIAO_CABECA, f, u), Z, 1.7, 9 - UNIAO_CABECA))                  # passagem até a ponta
        # porca: sextavado com as faces paralelas às paredes da fenda (não gira) + fenda até o oco
        r0, r1 = pm["r"]
        d = S(0, df, du) - S(0, 0, 0)
        ang = math.degrees(math.atan2(d.y, d.x))
        hx = Part.makePolygon([V(pm["af"] / math.sqrt(3) * math.cos(math.radians(60 * k)),
                                 pm["af"] / math.sqrt(3) * math.sin(math.radians(60 * k)), 0) for k in range(7)])
        hx = Part.Face(hx).extrude(V(0, 0, r1 - r0))
        fenda = Part.makeBox(pm["fora"], pm["af"], r1 - r0, V(0, -pm["af"] / 2, 0))
        p = hx.fuse(fenda)
        p.rotate(V(), Z, ang)
        p.translate(S(r0, f, u))
        out.append(p)
    px, py = pivo()
    out.append(_cil(V(px, py, -PINO_L), Z, 1.55, 2 * PINO_L))
    n = frame()[3]
    out += [_cil(painel_placement(a, v, -2.1).Base, n, 2.1, 3) for a, v in PAINEL_PARAF]     # ímãs (rente ao apoio)
    # botões laterais: furo até o oco do cabo
    for nome, bt in LATERAIS.items():
        S0, d, T = lateral(nome)
        out.append(_cil(T + d, -d, L.val(bt["furo"]), bt["L"] + 3))
        out.append(_cil(T - d * PAREDE_BOTAO, -d, PORCA[nome], bt["L"] + 3 - PAREDE_BOTAO))      # espaço da porca
    # painel: porcas M12 e módulo do analógico (31 x 22), que passam da abertura
    for lay in (PAINEL_DIR, PAINEL_ESQ):
        for tipo, a, v in lay.values():
            if tipo == "M12":
                out.append(_cil(painel_placement(a, v, -4).Base, n, 8.4, 5))
            elif tipo == "stick":
                # só o suporte (31 x 22, no fundo) passa da abertura; o rasgo vai até a divisão para ele entrar
                an = ANALOGICO
                m = Part.makeBox(31.6, 11.3 + v + 0.1, an["h0"] + 0.2 - (an["fundo"] - 0.1), V(-15.8, -v - 0.1, an["fundo"] - 0.1))
                m.Placement = painel_placement(a, v, altura(tipo))
                out.append(m)
    fe = FENDA
    out.append(Part.makeBox(fe["u1"] - fe["u0"], fe["f1"] - fe["f0"], 2 * fe["r"], S(-fe["r"], fe["f0"], fe["u1"])))
    out += bolsos_apoio()
    # fios dos LEDs do console e do braço
    c = CONSOLE
    out.append(Part.makeBox(5.4, 19, 12, S(24, c["f"] - 9.5, c["u"] + 2.7)))
    out += [_cil(console_placement(x, y, -8).Base, Z, 1.35, 12) for x, y in PINOS_CONSOLE]
    hx, hy = c["half"]                                            # rebaixo raso no formato da placa
    reb = Part.Face(_poly([V(x, y, 0) for x, y in _oct(0, 0, hx + 0.15, hy + 0.15, c["c"])])).extrude(V(0, 0, 5))
    reb.Placement = console_placement()
    out.append(reb)
    out.append(_cil(S(0, 0, MIOLO_U + 2), V(1, 0, 0), FIO_R, MIOLO_U + 30))
    q = SAIDA
    out.append(_cil(S(q["r"], 0, q["u"]), V(0, -1, 0), q["R"], 15))
    out.append(_cil(S(TRAVA["r"], 0, TRAVA["u"]), Z, 1.7, 10))
    return out


def casca():
    externo = forma()
    f = externo
    ref = reforcos()
    for c in cavidade():                    # as torres saem da cavidade (somá-las depois marcaria a face externa)
        for x in ref:
            c = c.cut(x)
        f = f.cut(c)
    f = f.fuse(_cil(S(0, 0, 1), V(1, 0, 0), L.val("spig_D / 2"), 15.5))       # espigão (14,5 mm para fora)
    for x in furos():
        f = f.cut(x)
    return f


def metades():
    f = casca()
    cima = Part.makeBox(600, 600, 300, V(-300, -300, 0))
    return f.cut(cima), f.common(cima)


def manche():
    out = []
    for nome, sh in zip(("R12_manopla", "R31_manopla_cima"), metades()):
        ss = sorted(sh.Solids, key=lambda x: -x.Volume)
        if len(ss) > 1:
            print("  ", nome, "pedaços soltos descartados:", [round(x.Volume, 2) for x in ss[1:]])
        s0 = ss[0].copy()
        s0.fix(1e-6, 1e-6, 1e-6)
        base = L.DOC.getObject(nome[:3] + "_forma") or L.DOC.addObject("Part::Feature", nome[:3] + "_forma")
        base.Shape = s0
        base.Visibility = False
        b = L.body(nome)
        b.BaseFeature = base
        out.append(b)
    return out


def gatilho():
    base = L.DOC.getObject("R17_forma") or L.DOC.addObject("Part::Feature", "R17_forma")
    base.Shape = forma_gatilho()
    base.Visibility = False
    b = L.body("R17_gatilho")
    b.BaseFeature = base
    return b


def altura(tipo):
    """Altura (z local do painel) da face onde o comando assenta: placa + ressalto."""
    return PLACA_T + RESSALTO[tipo][1]


def painel(lado="R"):
    """Placa do painel do polegar, apoiada sobre a face da cabeça, com um ressalto redondo em volta de
    cada comando (contorno em gomos, como no manche). z local = normal."""
    b = L.body("R13_painel" if lado == "R" else "E13_painel")
    pa, pv = PAINEL["placa"]
    sk = L.sketch(b, "placa", "XY", (0, 0, 0))
    L.octagon(sk, -pa, pa, -pv, pv, PAINEL["placa_c"])
    L.extrude(b, "placa_pad", sk, PLACA_T)
    lay = PAINEL_DIR if lado == "R" else PAINEL_ESQ
    for k, (tipo, u, w) in lay.items():
        r, h = RESSALTO[tipo]
        if h <= 0:
            continue
        sk = L.sketch(b, f"ressalto_{k}_sk", "XY", (0, 0, PLACA_T - 0.5))      # ressalto quadrado (império)
        c8 = round(r * (0.586 if tipo == "stick" else 0.3), 3)   # analógico: octógono (mostrador)
        L.octagon(sk, u - r, u + r, w - r, w + r, c8)
        L.extrude(b, f"ressalto_{k}", sk, h + 0.5)
    furos = {"stick": "ls_D / 2", "M12": "btn12_hole / 2", "hat": 6.5}
    for k, (tipo, u, w) in lay.items():
        cyl(b, f"furo_{k}", furos[tipo], 12, (u, w, -5), sub=True)
    for i, (u, w) in enumerate(PAINEL_PARAF):                    # ímãs Ø4 x 2 por baixo (fica 0,9 mm de pele em cima)
        cyl(b, f"ima_{i}", 2.1, 2.1, (u, w, -0.01), sub=True)
    bx(b, "entalhe", -5, 5, -pv - 1, -pv + 1.5, PLACA_T - 1.2, PLACA_T + 1, sub=True)   # para levantar com a unha
    if lado == "E":                                               # 2 colunas M2 que seguram a plaquinha da chave 5 vias
        d = DPAD
        _, u0, w0 = PAINEL_ESQ["DPAD"]
        z_placa = PLACA_T + d["topo_haste"] - 10      # face de cima da plaquinha, no z da placa (chave de 10 mm)
        dx, rc, rf = d["colunas"]
        g = math.radians(d["giro"])
        for i, s in enumerate((-1, 1)):
            cu, cw = u0 + s * dx * math.cos(g), w0 + s * dx * math.sin(g)
            cyl(b, f"coluna_dpad{i}", rc, -z_placa, (cu, cw, z_placa))
            cyl(b, f"furo_dpad{i}", rf, 8, (cu, cw, z_placa - 0.01), sub=True)
    return b


# placa de console no topo da cabeça montada (lateral +r do manche, plana em r = 31), com 3 luzes
# quadradas (vermelha, verde, azul) - podem ser LEDs de 5 mm quadrados; x local = f, y local = u, z = +r
CONSOLE = dict(f=51, u=125, half=(12, 6.5), c=1.5, t=2.3, r0=30.7, luzes=(-7, 0, 7), luz=2.6, luz_h=3.2)
LUZES = (("C06_luz_vermelha", -7), ("C07_luz_verde", 0), ("C08_luz_azul", 7))


PINOS_CONSOLE = [(x, y) for x in (-7, 7) for y in (-4.7, 4.7)]      # pinos Ø2,4 da placa em furos Ø2,7 da cabeça


def console_placement(x=0.0, y=0.0, z=0.0):
    c = CONSOLE
    return App.Placement(S(c["r0"] + z, c["f"] + x, c["u"] + y), App.Rotation(V(0, 0, 1), 90))


def placa_console():
    c = CONSOLE
    b = L.body("R14_placa_console")
    hx, hy = c["half"]
    sk = L.sketch(b, "placa", "XY", (0, 0, 0))
    L.octagon(sk, -hx, hx, -hy, hy, c["c"])
    L.extrude(b, "placa_pad", sk, c["t"])
    for i, x in enumerate(c["luzes"]):
        bx(b, f"janela_{i}", x - c["luz"] - 0.2, x + c["luz"] + 0.2, -c["luz"] - 0.2, c["luz"] + 0.2, -1, 5, sub=True)
    for i, (x, y) in enumerate(PINOS_CONSOLE):               # encaixe na cabeça (cola ou pressão)
        cyl(b, f"pino_{i}", 1.2, 3.5, (x, y, -3))
    # duas fendas de "ventilação" ao lado das luzes
    for i, y in enumerate((-4.2, 4.2)):
        bx(b, f"friso_{i}", -10.5, 10.5, y - 0.5, y + 0.5, c["t"] - 0.6, 5, sub=True)
    return b


def luzes():
    c = CONSOLE
    out = []
    for nome, _ in LUZES:
        b = L.body(nome)
        bx(b, "lente", -c["luz"], c["luz"], -c["luz"], c["luz"], 0, c["luz_h"])
        out.append(b)
    return out


def chapeu_dpad():
    """Chapéu do D-pad sobre a chave de 5 vias (inclina nas 4 direções e aperta no centro). z = 0 na face."""
    b = L.body("E27_chapeu_dpad")
    cyl(b, "haste", 4, 5.5, (0, 0, -3.5))
    sk = L.sketch(b, "disco_sk", "XY", (0, 0, 2))                   # chapéu octogonal
    L.octagon(sk, -9, 9, -9, 9, 5.27)
    L.extrude(b, "disco", sk, 3)
    d = DPAD
    q = d["haste"] / 2 + d["folga"]
    bx(b, "encaixe_haste", -q, q, -q, q, -3.51, -3.5 + d["encaixe"], sub=True)     # quadrado justo na haste
    return b


def build_all():
    ref_motor()
    return manche() + [painel("R"), gatilho(), placa_console(), suporte_analogico()] + luzes()


def build_esquerda():
    return [painel("E"), chapeu_dpad()]
