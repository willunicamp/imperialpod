"""v4 - manche em SELA, estilo manopla de throttle (referência: Thrustmaster T.Flight Hotas One).

Barra deitada que sai do braço da alavanca para DENTRO (como na v2). A palma apoia por cima/atrás,
os dedos descem pela face da FRENTE e o polegar fica no painel inclinado da ponta de dentro.

Referencial LOCAL da sela (é nele que tudo é desenhado; mão esquerda):
  x = para DENTRO, ao longo da barra (x = 0 na face que encaixa no braço; o painel na ponta)
  y = para a FRENTE (onde ficam as pontas dos dedos), z = para CIMA (z = 0 no eixo da barra)
O manche DIREITO é o espelho: no referencial da manopla (o mesmo da v2) X = G0 - x, Y = y, Z = z.

Comandos (lado DIREITO):
  frente: indicador = gatilho R2 (analógico, SS49E); médio = A; anelar = R1; mínimo = livre
  painel do polegar: analógico direito (R3 no clique) no meio, num rebaixo; Y atrás; X e B descendo pelo arco
  base: START, SELECT e HOME

Peças (mesmos nomes da v2, para a montagem e a exportação):
  R12_manopla (metade de baixo) e R31_manopla_cima (metade de cima): casca dividida no plano z = Z_DIV
  R13_painel: placa do painel do polegar (encaixa num rebaixo da cabeça, presa por 4 ímãs Ø4 x 2), com o
              copo do analógico e as 2 colunas do suporte R33 (M2)
  R17_gatilho: lâmina que gira num parafuso M3 x 20 (eixo ao longo da barra), toda na metade de baixo
  R33_suporte_analogico: o da v2, com 2 furos M2
"""
import math
import FreeCAD as App
import Part
import lib_pd as L
from lib_pd import cyl

V = App.Vector
SELA = True
G0 = 100.0                            # x da face do braço no referencial da manopla (como na v2)

# --- forma: seções da barra, planos x = const: (x, centro y, centro z, meia profundidade, meia altura) ---
SECOES = [(0, 0, 0, 24, 20),          # face do braço
          (14, 0, 1, 27, 22),         # bulbo de trás: apoio do mínimo / base da palma
          (36, 2, 0, 24, 20),         # cintura: anelar e médio abraçam aqui
          (60, 3, 1, 25, 21),
          (82, 4, 6, 30, 29),         # a cabeça começa a crescer para cima
          (100, 4, 10, 35, 37),       # cabeça: o painel precisa do rebaixo do analógico + 3 botões no arco
          (140, 4, 10, 35, 37)]       # sobra que o corte do painel remove
N_SE = 3.0                            # expoente da superelipse (3 = frente quase plana, cantos macios)

# --- painel do polegar: plano que corta a ponta, virado para dentro e para trás (para o jogador) ---
PAINEL_P0 = V(106, 4, 10)             # ponto do plano (centro do painel)
PAINEL_ANG = 30.0                     # graus: quanto o painel vira para trás
# analógico no MEIO do painel; os botões seguem o arco que a ponta do polegar faz em volta da base dele:
# Y atrás do analógico (perto do descanso do polegar), X e B descendo pelo arco na frente
RS_POS = (0, 8)                       # (s, t) do analógico; s = de trás para a frente, t = para cima
ARCO = dict(dir=250, raio=40, ang={"Y": 36.3, "X": -36.3, "B": -64.5})   # dir: ângulo (graus, no plano s,t) do
#   analógico até o centro do arco (a base do polegar); ang: posição de cada botão no arco, em graus
RS_REBAIXO = (14, 5)                  # rebaixo do analógico: raio e fundo. Com 5 de fundo a borda da capa (Ø21)
                                      # inclinada 25° ainda passa por cima da borda (estimativa; conferir no real)
RS_CHANFRO = 1.5                      # borda do rebaixo chanfrada a 45°
PLACA_T = 3.0                         # espessura da placa do painel (fica rente à cabeça)
BORDA = 2.5                           # parede da cabeça em volta da placa
APOIO_L = 3.0                         # largura do degrau onde a placa apoia (com os ímãs)
APOIO_T = 3.0                         # espessura do degrau
COPO = dict(parede=2.0, fundo=3.0)    # copo do analógico (o piso, com o furo Ø22, tem 3 como a placa da v2)

# --- frente: x de cada dedo (do braço para a ponta) e altura do comando ---
FRENTE = {"A": (64, -2), "R1": (44, -2)}           # botões M12 (médio e anelar); o mínimo (x ~ 30) fica livre
# gatilho R2 (indicador): lâmina pendurada num eixo ao longo de x, todo na metade de baixo (abaixo do analógico e
# do fundo dos botões X e B). Puxar leva a lâmina para trás; o ímã nas costas dela se aproxima do SS49E e a mola
# comprime contra o bloco do sensor. Eixo: parafuso M3 x 20 de cabeça cilíndrica (do kit), que passa pela lâmina
# (cabeça num rebaixo do lado de dentro) e rosqueia numa bossa só, do lado do braço: do outro lado passa o fundo
# do botão X do painel.
GAT = dict(x=(80, 92), piv=(28, 0), boss=(72, 79), boss_r=4.5, fenda=(79, 93), fenda_y0=22, fenda_z=(-32, 7),
           furo_guia=1.25, furo=1.65, cabeca=(3.1, 3.2))
GAT_PERFIL = [(24.5, -4), (26, -8), (26, -20), (28, -23), (33, -25), (39, -24), (42, -19), (43, -11), (42, -5),
              (39, 0), (35, 3)]       # (y, z) da lâmina; o cubo Ø10 em volta do eixo completa o topo
GAT_TRAVA = (22.2, 25.0, 2.0, 5.0)    # (y0, y1, z0, z1): dente que bate no fundo da fenda (y = 22) em repouso
GAT_COSTAS = 26.0                     # y das costas da lâmina (ímã e mola)
BLOCO = dict(x=(80.5, 91.5), y=(12, 21.5), z=(-22, -3))   # bloco do SS49E e batente de fim de curso (~11°)
IMA_GAT = (84.0, -14)                 # (x, z) do ímã Ø4 x 2 nas costas da lâmina e do SS49E no bloco
MOLA_GAT = (88.8, -14)                # (x, z) da mola de compressão Ø4 x 15

# --- casca ---
Z_DIV = 8.0                           # plano da divisão (acima dos botões da frente e do gatilho)
W = 2.8                               # parede
X_MIOLO = 6.0                         # de x = 0 até aqui a barra é maciça (raiz do espigão)
SPIG_L = 15.5                         # espigão: entra 14,5 no braço (como na v2)
FIO_R = 5.0                           # passagem dos fios pelo espigão
SAIDA = dict(x=-12, z=-2, R=4.5)      # recorte do espigão alinhado com o furo do braço (como na v2)
TRAVA = dict(x=-5, z=7.5)             # rebaixo para a ponta do M3 x 12 que trava o manche no braço
# motor 130 no bulbo perto do braço (a parte mais larga da barra), deitado de TRÁS para a FRENTE (eixo y): ao longo
# da barra ele não cabe sem bater no botão do anelar. Faces retas em cima e embaixo; o peso fica na frente.
MOTOR = dict(x=18, z=-4, y0=-20, y1=5, D=20, plano=15.3, folga=0.2, nervuras=((-18, -15), (-3, 0)),
             peso=(5.5, 17.3), R_peso=10)
FIO_SOBE = dict(x=(0, 8), y=(-4, 4), z=(0, 14))   # os fios sobem logo depois do espigão e passam por cima do motor
# placas deitadas na metade de cima, componentes para cima, deslizando em trilhos ao longo de x
PLACAS = {"ADS1115": dict(x=(12, 40), y=(-11, 7)), "MCP23017": dict(x=(42, 68), y=(-12.5, 8.5))}   # sobre o motor
PLACA_Z = 10.0                        # face de baixo das placas
TRILHO = dict(larg=3.0, encaixe=1.2, folga=0.15)
# parafusos M3 x 20 escareados que unem as metades, de baixo para cima, com porca M3 na torre de cima:
# (x, y, lado (y) da fenda por onde a porca entra)
TORRES = [(32, 18, 1), (60, 16, 1), (84, -22, 1)]
TORRE_R = 3.8
PARAF = dict(cabeca=Z_DIV - 12.0, af=5.8, porca_z=(Z_DIV + 4.0, Z_DIV + 6.6))


# ============================== geometria básica ==============================

def secao(x, yc, zc, a, b, n=N_SE, k=28):
    pts = []
    for i in range(k):
        th = 2 * math.pi * i / k
        c, s = math.cos(th), math.sin(th)
        pts.append(V(x, yc + a * math.copysign(abs(c) ** (2 / n), c), zc + b * math.copysign(abs(s) ** (2 / n), s)))
    bs = Part.BSplineCurve()
    bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire(bs.toShape())


def painel_base():
    """(n, s, t): normal para fora, de trás para a frente, para cima (referencial local)."""
    a = math.radians(PAINEL_ANG)
    return V(math.cos(a), -math.sin(a), 0), V(math.sin(a), math.cos(a), 0), V(0, 0, 1)


def ponto_painel(sv, tv, w=0.0):
    n, s, t = painel_base()
    return PAINEL_P0 + s * sv + t * tv + n * w


def painel_placement_local(sv, tv, w):
    n, s, t = painel_base()
    return App.Placement(ponto_painel(sv, tv, w), App.Rotation(s, t, n, "ZXY"))


def _meio_espaco(prof=0.0):
    """Tudo além do plano do painel recuado `prof` (para dentro)."""
    n = painel_base()[0]
    caixa = Part.makeBox(400, 400, 400, V(0, -200, -200))
    caixa.Placement = App.Placement(PAINEL_P0 - n * prof, App.Rotation(V(1, 0, 0), n))
    return caixa


def _arco():
    s0, t0 = RS_POS
    d = math.radians(ARCO["dir"])
    cs, ct = s0 + ARCO["raio"] * math.cos(d), t0 + ARCO["raio"] * math.sin(d)
    a0 = math.atan2(t0 - ct, s0 - cs)
    out = {"RS": ("stick", s0, t0)}
    for k, a in ARCO["ang"].items():
        aa = a0 + math.radians(a)
        out[k] = ("M12", cs + ARCO["raio"] * math.cos(aa), ct + ARCO["raio"] * math.sin(aa))
    return out


PAINEL = _arco()                       # {nome: (tipo, s, t)}


def analogico_h0():
    import build_manche as BM
    return BM.ANALOGICO["h0"]


def externo():
    b = Part.makeLoft([secao(*sec) for sec in SECOES], True, False)
    return b.cut(_meio_espaco())


def face_painel(corpo=None):
    n = painel_base()[0]
    corpo = corpo or externo()
    return max(corpo.Faces, key=lambda F: F.Area if abs(F.normalAt(0, 0).dot(n)) > 0.999 else 0)


def _face_recuada(f, d, prof):
    """Face plana f encolhida d (no próprio plano) e levada `prof` para dentro."""
    n = painel_base()[0]
    g = f.makeOffset2D(-d, 0) if d else f.copy()
    g.translate(n * -prof)
    return g


def frente_y(x, z, corpo):
    """y da superfície da frente do corpo em (x, z)."""
    d = corpo.distToShape(Part.makeLine(V(x, 90, z), V(x, -10, z)))
    return max(p[0].y for p in d[1])


def _caixa_painel(sv, tv, ha, hv, w0, w1):
    """Caixa alinhada ao painel em volta de (sv, tv): meias medidas ha (ao longo de s), hv (t), de w0 a w1."""
    n, s, t = painel_base()
    b = Part.makeBox(2 * ha, 2 * hv, w1 - w0)
    b.Placement = App.Placement(ponto_painel(sv, tv, w0) - s * ha - t * hv, App.Rotation(s, t, n, "ZXY"))
    return b


# ============================== casca ==============================

def cavidade_bruta():
    s0, s1 = SECOES[0], SECOES[1]
    t = X_MIOLO / s1[0]
    lerp = lambda i: s0[i] + (s1[i] - s0[i]) * t
    secs = [(X_MIOLO, lerp(1), lerp(2), lerp(3) - W, lerp(4) - W)] + \
           [(x, yc, zc, a - W, b - W) for x, yc, zc, a, b in SECOES[1:]]
    c = Part.makeLoft([secao(*s) for s in secs], True, False)
    return c.cut(_meio_espaco(PLACA_T))


def folgas_painel():
    """Volumes dos componentes atrás da placa: porcas M12, copo do analógico, suporte R33 + módulo."""
    n = painel_base()[0]
    out = []
    for k, (tipo, sv, tv) in PAINEL.items():
        p = ponto_painel(sv, tv)
        if tipo == "M12":
            out.append(Part.makeCylinder(8.8, 30, p - n * (PLACA_T + 28), n))
        else:
            out.append(Part.makeCylinder(RS_REBAIXO[0] + COPO["parede"] + 0.5, 30, p - n * (PLACA_T + 28), n))
            out.append(_caixa_painel(sv, tv, 16.0, 11.5, -40, -PLACA_T + 0.01))
    return out


def degrau(fp):
    """Degrau sob a placa do painel (anel entre o rebaixo e a abertura), com os recortes dos componentes."""
    n = painel_base()[0]
    f0 = _face_recuada(fp, BORDA, PLACA_T)
    f1 = _face_recuada(fp, BORDA + APOIO_L, PLACA_T - 0.5)
    anel = f0.extrude(n * -APOIO_T).cut(f1.extrude(n * -(APOIO_T + 1)))
    for c in folgas_painel():
        anel = anel.cut(c)
    return anel


def nervuras_motor():
    m = MOTOR
    out = []
    h = m["plano"] / 2 + m["folga"]
    vao = Part.makeCylinder(m["D"] / 2 + m["folga"], 200, V(m["x"], -100, m["z"]), V(0, 1, 0))
    vao = vao.common(Part.makeBox(100, 200, 2 * h, V(m["x"] - 50, -100, m["z"] - h)))
    topo = m["z"] + m["plano"] / 2 + 3                     # só na metade de baixo (as placas ficam por cima)
    for y0, y1 in m["nervuras"]:
        n = Part.makeBox(m["D"] + 10, y1 - y0, topo + 60, V(m["x"] - m["D"] / 2 - 5, y0, -60)).cut(vao)
        out.append(n)
    return out


def trilhos():
    out = []
    tr = TRILHO
    for p in PLACAS.values():
        x0, x1 = p["x"]
        y0, y1 = p["y"]
        for ye, sg in ((y0, -1), (y1, 1)):
            ya, yb = sorted((ye - sg * tr["encaixe"], ye + sg * tr["larg"]))
            t = Part.makeBox(x1 - x0, yb - ya, 60, V(x0, ya, Z_DIV + 0.3))
            ga, gb = sorted((ye - sg * tr["encaixe"], ye + sg * tr["folga"]))
            t = t.cut(Part.makeBox(x1 - x0 + 2, gb - ga, 1.6 + 2 * tr["folga"], V(x0 - 1, ga, PLACA_Z - tr["folga"])))
            out.append(t)
    return out


def reforcos():
    """O que volta a ser cheio dentro da casca."""
    out = [Part.makeCylinder(TORRE_R, 120, V(x, y, -60)) for x, y, _ in TORRES]
    (yp, zp), (xa, xb) = GAT["piv"], GAT["boss"]
    out.append(Part.makeCylinder(GAT["boss_r"], xb - xa + 0.5, V(xa, yp, zp), V(1, 0, 0)))
    out.append(Part.makeBox(xb - xa + 0.5, 2 * GAT["boss_r"], 60, V(xa, yp - GAT["boss_r"], zp - 60)))   # alma até o fundo
    b = BLOCO
    out.append(Part.makeBox(b["x"][1] - b["x"][0], b["y"][1] - b["y"][0], b["z"][1] - b["z"][0] + 30,
                            V(b["x"][0], b["y"][0], b["z"][0] - 30)))
    return out + nervuras_motor() + trilhos()


def imas_painel(fp=None):
    """4 pontos no meio do degrau (na face de baixo da placa), um em cada canto."""
    fp = fp or face_painel()
    n, s, t = painel_base()
    pts = _face_recuada(fp, BORDA + APOIO_L / 2, PLACA_T).OuterWire.discretize(400)
    return [max(pts, key=lambda p: (p - PAINEL_P0).dot(s * a + t * b)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]


def furos(corpo):
    out = []
    Z, X = V(0, 0, 1), V(1, 0, 0)
    # espigão: fios, saída lateral e trava
    out.append(Part.makeCylinder(FIO_R, SPIG_L + 4, V(-SPIG_L - 1, 0, 0), X))
    fs = FIO_SOBE
    out.append(Part.makeBox(fs["x"][1] - fs["x"][0], fs["y"][1] - fs["y"][0], fs["z"][1] - fs["z"][0],
                            V(fs["x"][0], fs["y"][0], fs["z"][0])))
    out.append(Part.makeCylinder(SAIDA["R"], 15, V(SAIDA["x"], 0, SAIDA["z"]), V(0, -1, 0)))
    out.append(Part.makeCylinder(1.7, 10, V(TRAVA["x"], 0, TRAVA["z"]), Z))
    # parafusos de união: acesso da chave, escareado, passagem e porca com fenda
    p = PARAF
    for x, y, dy in TORRES:
        out.append(Part.makeCylinder(3.2, 60, V(x, y, p["cabeca"] - 60)))
        out.append(Part.makeCone(3.2, 1.7, 1.5, V(x, y, p["cabeca"]), Z))
        out.append(Part.makeCylinder(1.7, 22, V(x, y, p["cabeca"])))
        z0, z1 = p["porca_z"]
        r = p["af"] / math.sqrt(3)
        hx = Part.Face(Part.makePolygon([V(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k)), 0)
                                         for k in range(7)])).extrude(V(0, 0, z1 - z0))
        hx = hx.fuse(Part.makeBox(p["af"], 8, z1 - z0, V(-p["af"] / 2, 0 if dy > 0 else -8, 0)))
        hx.translate(V(x, y, z0))
        out.append(hx)
    # gatilho: fenda, furo do eixo, bolso do SS49E (entra por cima, fios para cima) e assento da mola no bloco
    (yp, zp), (xa, xb) = GAT["piv"], GAT["boss"]
    fa, fb = GAT["fenda"]
    z0, z1 = GAT["fenda_z"]
    out.append(Part.makeBox(fb - fa, 80, z1 - z0, V(fa, GAT["fenda_y0"], z0)))
    out.append(Part.makeCylinder(GAT["furo_guia"], xb - xa + 1, V(xa + 1, yp, zp), X))   # M3 rosqueia aqui
    b = BLOCO
    xi, zi = IMA_GAT
    out.append(Part.makeBox(4.4, 1.8, b["z"][1] - zi + 3, V(xi - 2.2, b["y"][1] - 0.8 - 1.8, zi - 1.7)))
    xm, zm = MOLA_GAT
    out.append(Part.makeCylinder(2.4, 3.0, V(xm, b["y"][1] + 0.01, zm), V(0, -1, 0)))
    # botões da frente: furo M12 e espaço da porca
    for k, (x, z) in FRENTE.items():
        yf = frente_y(x, z, corpo)
        out.append(Part.makeCylinder(L.val("btn12_hole / 2"), 12, V(x, yf + 2, z), V(0, -1, 0)))
        out.append(Part.makeCylinder(8.6, 26, V(x, yf - 2.4, z), V(0, -1, 0)))
    # painel: rebaixo da placa e ímãs no degrau
    fp = face_painel(corpo)
    n = painel_base()[0]
    out.append(_face_recuada(fp, BORDA, PLACA_T).extrude(n * (PLACA_T + 1)))
    for q in imas_painel(fp):
        out.append(Part.makeCylinder(2.1, 2.1, q - n * 2.1, n))
    return out


def casca():
    ext = externo()
    fp = face_painel(ext)
    cav = cavidade_bruta()
    for r in reforcos():
        cav = cav.cut(r)
    cav = cav.cut(degrau(fp))
    sh = ext.cut(cav)
    sh = sh.fuse(Part.makeCylinder(L.val("spig_D / 2"), SPIG_L, V(1, 0, 0), V(-1, 0, 0)))
    for f in furos(ext):
        sh = sh.cut(f)
    return sh


def metades():
    sh = casca()
    cima = Part.makeBox(600, 600, 300, V(-300, -300, Z_DIV))
    return sh.cut(cima), sh.common(cima)


# ============================== gatilho ==============================

def forma_gatilho():
    (yp, zp) = GAT["piv"]
    x0, x1 = GAT["x"]
    X = V(1, 0, 0)
    perfil = Part.Face(Part.makePolygon([V(x0, y, z) for y, z in GAT_PERFIL] + [V(x0, *GAT_PERFIL[0])]))
    g = perfil.extrude(X * (x1 - x0))
    g = g.fuse(Part.makeCylinder(5, x1 - x0, V(x0, yp, zp), X))
    y0, y1, z0, z1 = GAT_TRAVA
    g = g.fuse(Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))).removeSplitter()
    g = g.cut(Part.makeCylinder(GAT["furo"], x1 - x0 + 2, V(x0 - 1, yp, zp), X))
    rc, hc = GAT["cabeca"]
    g = g.cut(Part.makeCylinder(rc, hc + 1, V(x1 - hc, yp, zp), X))                # cabeça do M3 embutida
    xi, zi = IMA_GAT
    g = g.cut(Part.makeCylinder(2.1, 2.1, V(xi, GAT_COSTAS - 0.01, zi), V(0, 1, 0)))
    xm, zm = MOLA_GAT
    g = g.cut(Part.makeCylinder(2.4, 2.5, V(xm, GAT_COSTAS - 0.01, zm), V(0, 1, 0)))
    return g


# ============================== placa do painel (x = pa, y = pv, z = normal; z = 0 na face de fora) ==============================

def _pa_pv(sv, tv):
    return -sv, tv


def forma_painel():
    pl = painel_placement_local(0, 0, 0).inverse()
    # no referencial do painel local (s, t, n) -> (pa, pv) = (-s, t): espelha x
    f = _face_recuada(face_painel(), BORDA + 0.15, 0)
    f = f.transformGeometry(pl.toMatrix())
    f = f.mirror(V(0, 0, 0), V(1, 0, 0))
    placa = f.extrude(V(0, 0, -PLACA_T))
    r, fundo = RS_REBAIXO
    k = RS_CHANFRO
    cp, cf = COPO["parede"], COPO["fundo"]
    for nome, (tipo, sv, tv) in PAINEL.items():
        a, v = _pa_pv(sv, tv)
        if tipo == "M12":
            placa = placa.cut(Part.makeCylinder(L.val("btn12_hole / 2"), 10, V(a, v, -5)))
            continue
        placa = placa.fuse(Part.makeCylinder(r + cp, fundo + cf - PLACA_T + 0.01, V(a, v, -fundo - cf)))
        placa = placa.cut(Part.makeCylinder(r, fundo + 1, V(a, v, -fundo)))
        placa = placa.cut(Part.makeCone(r, r + k + 5, k + 5, V(a, v, -k)))
        placa = placa.cut(Part.makeCylinder(L.val("ls_D / 2"), 20, V(a, v, -15)))
        zt, zb = -fundo - cf, -fundo + analogico_h0()
        for dx, dy in ((13, 9), (-13, -9)):                 # colunas do suporte R33 (M2 de baixo, pela alma)
            placa = placa.fuse(Part.makeCylinder(2.5, zt - zb + 0.01, V(a + dx, v + dy, zb)))
            placa = placa.cut(Part.makeCylinder(0.8, 7, V(a + dx, v + dy, zb - 0.01)))
    for q in imas_painel():                                  # ímãs por baixo (0,9 de pele)
        lq = pl.multVec(q)
        placa = placa.cut(Part.makeCylinder(2.1, 2.1, V(-lq.x, lq.y, -PLACA_T - 0.01)))
    return placa.removeSplitter()


# ============================== referencial da manopla e montagem ==============================

def para_manopla(sh):
    """Forma no referencial local -> referencial da manopla (espelho em x = G0 / 2)."""
    return sh.mirror(V(G0 / 2, 0, 0), V(1, 0, 0))


def _vm(v):
    return V(-v.x, v.y, v.z)


def _pm(p):
    return V(G0 - p.x, p.y, p.z)


def painel_placement(pa=0.0, pv=0.0, w=0.0):
    """Placement (referencial da manopla) de um ponto (pa, pv) do painel, w para fora; z local = normal."""
    n, s, t = painel_base()
    a, nm = -_vm(s), _vm(n)
    return App.Placement(_pm(PAINEL_P0) + a * pa + t * pv + nm * w, App.Rotation(a, t, nm, "ZXY"))


def frente_placement(nome, corpo=None):
    x, z = FRENTE[nome]
    yf = frente_y(x, z, corpo or externo())
    return App.Placement(_pm(V(x, yf, z)), App.Rotation(V(0, 0, 1), V(0, 1, 0)))


def motor_placement():
    m = MOTOR
    return App.Placement(_pm(V(m["x"], m["y0"], m["z"])), App.Rotation(V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), "ZXY"))


def _feature(nome, sh):
    base = L.DOC.getObject(nome[:3] + "_forma") or L.DOC.addObject("Part::Feature", nome[:3] + "_forma")
    base.Shape = sh
    base.Visibility = False
    b = L.body(nome)
    b.BaseFeature = base
    return b


def manche():
    out = []
    for nome, sh in zip(("R12_manopla", "R31_manopla_cima"), metades()):
        ss = sorted(sh.Solids, key=lambda x: -x.Volume)
        if len(ss) > 1:
            print("  ", nome, "pedaços soltos descartados:", [round(x.Volume, 2) for x in ss[1:]])
        s0 = para_manopla(ss[0])
        s0.fix(1e-6, 1e-6, 1e-6)
        out.append(_feature(nome, s0))
    return out


def gatilho():
    return _feature("R17_gatilho", para_manopla(forma_gatilho()))


def painel():
    return _feature("R13_painel", forma_painel())


def suporte_analogico():
    import build_manche as BM
    b = BM.suporte_analogico()
    for i, (dx, dy) in enumerate(((13, 9), (-13, -9))):
        cyl(b, f"m2_{i}", 1.1, 8, (dx, dy, -6), sub=True)
    return b


def build_all():
    import build_manche as BM
    BM.ref_motor()
    return manche() + [painel(), gatilho(), suporte_analogico()]


def montar(no_manche, src, gb, t):
    """Links do manche direito no conjunto da alavanca (chamado pela montagem)."""
    no_manche(t + "13", src("R13_painel"), painel_placement(0, 0, 0))
    no_manche(t + "17", src("R17_gatilho"), App.Placement())
    h0 = analogico_h0()
    for k, (tipo, sv, tv) in PAINEL.items():
        a, v = _pa_pv(sv, tv)
        if tipo == "stick":
            no_manche(f"M_C03_{k}", gb("C03_analogico_hall"), painel_placement(a, v, -RS_REBAIXO[1]))
            no_manche(t + "33", gb("R33_suporte_analogico"), painel_placement(a, v, -RS_REBAIXO[1] + h0))
        else:
            no_manche(f"M_C01_{k}", gb("C01_botao_M12"), painel_placement(a, v, 0))
    ext = externo()
    for k in FRENTE:
        no_manche(f"M_C01_{k}", gb("C01_botao_M12"), frente_placement(k, ext))
    no_manche("M_C10_D", gb("C10_motor_130"), motor_placement())
