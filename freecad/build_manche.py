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

ESTÁGIO: conceito de forma (sólido). Casca, divisão em metades, fixações e fios vêm depois.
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
PAINEL_BOJO = dict(w=-14, half=(32, 31.3), c=(5, 4, 10, 5), desl=(-1.5, 0.3))
PAINEL_GUIA = 4
PLACA_T = 3
# painel do polegar PARALELO ao final das costas do cabo (que inclinam ~17° para a frente): a borda de
# baixo do painel continua a linha das costas, e o painel sobe por essa mesma direção
PAINEL = dict(c=tuple(S(0, -1.4, 148.4)), n=tuple(D(0, -1, 0.32)), half=(32, 31), placa=(29, 28), placa_c=3)
# ressaltos em volta dos comandos (raio, altura): removidos (altura 0) - painel liso, comandos direto na placa
RESSALTO = {"M12": (10.5, 0), "stick": (14, 0), "hat": (12, 0)}
PAINEL_DIR = {"RS": ("stick", 17, 12), "Y": ("M12", -9, 8.1), "A": ("M12", -9, -16.1),
              "X": ("M12", -21.1, -4), "B": ("M12", 3.1, -4)}
PAINEL_ESQ = {"LS": ("stick", 17, 12), "DPAD": ("hat", -9, -8), "E1": ("M12", -14, 12), "E2": ("M12", 17, -14)}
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
    furo = Part.makeCylinder(1.6, GATILHO_W + 2, S(-GATILHO_W / 2 - 1, fc, uc), V(0, 0, 1))
    return g.cut(furo)


def manche():
    base = L.DOC.getObject("R12_forma") or L.DOC.addObject("Part::Feature", "R12_forma")
    base.Shape = forma()
    base.Visibility = False
    b = L.body("R12_manopla")
    b.BaseFeature = base
    cyl(b, "espigao", "spig_D / 2", 14.5, ("grip_L", 0, 0), (1, 0, 0))
    for nome, bt in LATERAIS.items():
        S0, d, T = lateral(nome)
        o = L._new(b, "PartDesign::SubtractiveCylinder", f"{nome}_furo")
        o.MapMode = "Deactivated"
        L.setp(o, "Radius", bt["furo"]); L.setp(o, "Height", 14)
        o.Placement = App.Placement(T - d * 12, App.Rotation(V(0, 0, 1), d))
    # fenda do gatilho sob o bico e furo do pino
    fe = FENDA
    o = L._new(b, "PartDesign::SubtractiveBox", "fenda_gatilho")
    o.MapMode = "Deactivated"
    L.setp(o, "Length", fe["u1"] - fe["u0"]); L.setp(o, "Width", fe["f1"] - fe["f0"]); L.setp(o, "Height", 2 * fe["r"])
    o.Placement = App.Placement(S(-fe["r"], fe["f0"], fe["u1"]), App.Rotation())
    px, py = pivo()
    o = L._new(b, "PartDesign::SubtractiveCylinder", "furo_pino_gatilho")
    o.MapMode = "Deactivated"
    L.setp(o, "Radius", 1.5); L.setp(o, "Height", 2 * fe["r"] + 16)
    o.Placement = App.Placement(V(px, py, -fe["r"] - 8), App.Rotation())
    for f in b.Group:
        if hasattr(f, "Refine"):
            f.Refine = False
    return b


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
    return b


# placa de console no topo da cabeça montada (lateral +r do manche, plana em r = 31), com 3 luzes
# quadradas (vermelha, verde, azul) - podem ser LEDs de 5 mm quadrados; x local = f, y local = u, z = +r
CONSOLE = dict(f=51, u=125, half=(12, 6.5), c=1.5, t=2.3, r0=30.7, luzes=(-7, 0, 7), luz=2.6, luz_h=3.2)
LUZES = (("C06_luz_vermelha", -7), ("C07_luz_verde", 0), ("C08_luz_azul", 7))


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
    cyl(b, "encaixe_atuador", 1.9, 2.5, (0, 0, -3.51), sub=True)
    return b


def build_all():
    return [manche(), painel("R"), gatilho(), placa_console()] + luzes()


def build_esquerda():
    return [painel("E"), chapeu_dpad()]
