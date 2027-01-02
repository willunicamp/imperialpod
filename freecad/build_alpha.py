"""v5 - manche em pé estilo HOTAS (inspiração: Virpil Constellation Alpha) sobre uma extensão em Z regulável.
(A maquete de forma da primeira rodada está no histórico do git: maquete_alpha.py.)

Referencial do MANCHE (lado direito; o esquerdo é o espelho em x):
  z = para cima ao longo do cabo (z = 0 na base do cabo, logo acima do colar)
  y = para a frente (gatilho), x = para FORA (lado do mínimo / borda da palma)

Comandos do direito (só peças já compradas):
  polegar: painel oval côncavo atrás da cabeça = analógico RS (R3 no clique) + X (M12);
           B (M12) no topo de um cilindro inclinado do lado de dentro, logo abaixo da cabeça
  (o Y vai para o painel do esquerdo, que perdeu o D-pad para a base)
  indicador: gatilho duplo sob o capuz - de trás = R2 analógico (ímã Ø4 x 2 + SS49E + mola),
             da frente = R1 digital (gancho; um braço aperta o pino de um micro de mouse, D2FC ou similar)
  médio = A (M12 na frente); mínimo livre
  vibração: motor 130 em pé no cabo; ADS1115 e MCP23017 em pé, nas costas do cabo (6 fios descem pela extensão)

Peças impressas:
  R12_manopla       metade de DENTRO da casca (x < 0, lado do polegar)
  R31_manopla_cima  metade de FORA (x > 0)   (nomes da v2 mantidos por causa da montagem e da exportação)
  R13_painel        placa do painel do polegar (casca esférica de 3 mm, 4 ímãs Ø4 x 2), com o copo do analógico
  R33_suporte_analogico (o da v2), R17_gatilho (R2), R18_gatilho_frente (R1)
  R40_ext_braco     espigão no topo da alavanca + garfo do cotovelo colado à face de fora (sem braço deitado)
  R41_ext_cotovelo  articulação dentada + tubo que sobe inclinado para dentro + rosca do colar
  R42_ext_colar     porca do colar: prende o pé do manche na rosca (solta, gira o manche, aperta)
  R43_ext_manipulo  manípulo do M8 do cotovelo (porca M8 embutida)
Ferragens: M8 x 55 + porca (cotovelo), 4 M3 x 35 + porcas (metades), 2 M3 x 16 (eixos dos dois gatilhos),
           1 M2 x 8 opcional (micro de mouse, rosqueado na nervura), 2 M2 x 6 (suporte do analógico).
"""
import math
import FreeCAD as App
import Part

V = App.Vector
ALPHA = True
X1, Y1, Z1 = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ============================== forma ==============================
# seções horizontais do cabo: (z, centro y, meia largura x, meia profundidade y). No alto as costas curvam para a
# frente (arco ~R50) e entram tangentes no plano do painel; as laterais alargam até casar com a cabeça.
CABO = [(0, 0, 18, 24), (20, -4, 17, 25), (48, -8, 16, 23), (74, -7, 16.5, 24), (90, -4, 19, 26), (100, -0.4, 22.5, 26.4),
        (108, 3.8, 25, 26.2), (120, 9, 27.5, 24)]
# cabeça em capuz (inspiração Virpil Alpha): seções verticais (x, z) ao longo de y: (y, centro z, meia largura x, meia
# altura z). Sobe atrás, passa por cima e desce suave à frente até fechar num ponto (o bico), por cima dos gatilhos.
HEAD = [(-24, 124, 9, 12), (-18, 123, 21, 24), (-10, 123, 27, 29), (-2, 127, 28.5, 31), (14, 127, 28.5, 33), (28, 122, 27.5, 30),
        (40, 114, 26, 26), (50, 103, 23, 20), (56, 95, 22, 15.5), (60, 87, 20.5, 11), (62.5, 80.5, 17, 6.8),
        (64.3, 77, 12.5, 4.2), (65.4, 75.2, 6.5, 2.2)]
PONTA = V(0, 65.9, 74.6)
N_SE, N_HEAD = 2.6, 2.2
W = 2.8                               # parede
Z_MIOLO = 8.0                         # abaixo disso o cabo é maciço (pé)
# painel do polegar: oval côncavo (prato) no plano inclinado de trás, abraçado pelo capuz na frente e nos lados
PAINEL_ANG = 50.0                     # inclinação do plano (a normal sobe e vai para trás)
PAINEL_P0 = V(0, -8.2, 125.2)         # ponto do plano (o arco das costas do cabo chega tangente nele)
OVAL = dict(uc=-4.0, A=25.0, B=32.0, r=5.0, n=2.3)   # centro (u), meia largura (x), meia frente (u), raio da aba
PRATO = dict(R=80.0, h=6.0)           # esfera do prato e profundidade no centro
PLACA_T = 3.0                         # placa do painel (casca esférica)
BORDA = 2.5
APOIO_L = 6.0                         # largura do degrau que apoia a placa (cobre os furos dos ímãs)
APOIO_T = 3.0
# comandos do painel: (tipo, u = para a frente no plano, v = x). No prato cabem só dois (centros a ~23 mm; elipse útil
# ~32 x 24): analógico atrás, onde o polegar repousa, e X à frente. O B vai no cilindro do polegar; o Y no esquerdo.
PAINEL = {"RS": ("stick", -10.0, 0.0), "X": ("M12", 14.0, -2.0)}
RS_REBAIXO = (14.0, 4.0)              # rebaixo do analógico (raio, fundo)
RS_CHANFRO = 1.5
COPO = dict(parede=2.0, fundo=3.0)

# botão do polegar = B (como na Alpha): cilindro inclinado que sai do lado de dentro, logo abaixo da cabeça, e desce
# entrando no cabo; botão M12 de metal no topo plano, eixo quase vertical (inclinado para fora)
POLEGAR = dict(q=(-25.0, -2.0, 90.0), inclina=25.0, r=11.0, L=45.0)

# --- frente ---
A_Z = 58.0                            # botão A (médio)
A_X = -12.0                           # deslocado para o lado do polegar: a ponta do dedo médio repousa nele
A_INCLINA = 0.7                       # 0 = eixo para a frente, 1 = normal à superfície (com 1 a porca fura a lateral)
# gatilho de trás = R2 analógico: lâmina com eixo ao longo de x (M3 x 16), ímã nas costas e SS49E no cabo
GAT = dict(piv=(27.0, 98.0), larg=12.0, boss_r=4.5, furo=1.65, furo_guia=1.25)
GAT_PERFIL = [(-3.5, -4), (-2, -8), (-2, -20), (0, -24), (6, -26.5), (12, -26.5), (15, -24.5), (11, -21),
              (8, -15), (8.5, -9), (11, -4), (11, 0), (7, 3)]   # frente côncava (berço do dedo), ponta curvada à frente
GAT_TRAVA = (-5.8, -3.0, 2.0, 5.0)    # dente que bate na parede em repouso (y0, y1, z0, z1), relativo ao eixo
GAT_FENDA = dict(y=(-6.0, 13.0), z=(-29.0, 7.0), folga=0.5)
GAT_BLOCO = dict(y=(-16.0, -6.5), z=(-22.0, -3.0))     # batente de fim de curso (~19°) atrás da lâmina
# mecanismo escondido na cabeça (como na v2): cauda acima do eixo; puxar leva a cauda para a frente e aproxima o ímã
# (lado -x) do SS49E encaixado no apoio preso na nervura do RB
GAT_CAUDA = dict(y=(-3.0, 3.0), z=(0.0, 14.0))         # relativo ao eixo
GAT_APOIO = dict(y=(8.0, 11.6), z=(4.0, 17.0), larg=14.0)
GAT_IMA = (-3.5, 11.5)                # (x, z rel.) ímã na frente da cauda e SS49E no apoio
# retorno: mola de torção no eixo M3 (como no gatilho de Xbox), arame 0,6-0,7, Ø6 externo, 3-4 espiras, pernas a 90°.
# Tudo escondido: a bobina fica num rasgo fechado no meio do cubo; a perna 1 desce num canal dentro da lâmina e apoia
# na parede dele; a perna 2 sobe para a frente (45°), atravessa a cauda e encaixa numa ranhura do apoio do SS49E.
# Ângulos no plano (y, z) a partir de +y. As pernas trabalham de 135° (repouso) a 154° (fim do curso).
GAT_TORCAO = dict(fio=0.65, De=6.0, espiras=3.5, rasgo=4.4, r_bobina=3.6,
                  canal1=(264.0, 274.0, 8.8), canal2=(38.0, 70.0, 8.0),    # (ângulo de, até, raio) no referencial da lâmina
                  perna1=(270.0, 8.0), perna2=(45.0, 12.6),
                  ranhura=dict(larg=1.2, z=(6.0, 10.5), prof=1.3))
# gatilho da frente = R1 digital: gancho junto ao bico; um braço para trás aperta o pino de um micro de mouse
GAT_F = dict(piv=(50.0, 100.0), larg=10.0, boss_r=4.5, furo=1.65, furo_guia=1.25, gira=-20.0)
GAT_F_PERFIL = [(-3, 2), (3, 2), (4, -6), (8, -14), (12, -20), (14, -26), (11, -27), (7, -21), (2, -15), (-2, -8)]
GAT_F_BRACO = dict(y0=-10.5, z=(-3.0, 0.0), larg=4.0)  # braço para trás (relativo ao eixo, depois de girar)
GAT_F_FENDA = dict(y=(-7.0, 9.0), z=(-32.0, -4.0), folga=0.5)
# micro de mouse (D2FC e parecidos: 12,8 x 5,8 x 6,5) deitado (comprido em x), pino para baixo, em cima do braço.
# Fica num berço na frente da nervura: paredes nas pontas com piso, teto e aba na frente (entra deslizando em x
# antes de fechar as metades). O berço segura sozinho; reforço opcional: 1 M2 rosqueado na nervura (sem porca)
# pela metade em que o micro entra primeiro (a outra ponta fica do outro lado da divisão, sem acesso depois de fechar).
KW11 = dict(c=(0.0, 42.0, 103.75), corpo=(12.8, 5.8, 6.5), furos=6.5, alav=3.5, pino=0.6)
# clique de mouse: em repouso o braço do R18 já encosta no pino (pré-carga ~0,1 mm, z do braço = 100) e a mola do
# próprio micro devolve o gatilho; o batente embaixo do braço segura o repouso. Curso até o clique ~0,4 mm no pino.
BATENTE_F = dict(dy=(-1.5, 4.0), esp=3.0)          # travessa sob o braço (y relativo à ponta do braço; espessura em z)
BERCO = dict(folga=0.15, parede=2.4, aba=0.9, apoio=1.2, terminal=5.5)   # apoio: quanto piso/teto/aba avançam sob o corpo
NERVURA_KW = dict(y=(36.0, 39.1), z=(98.0, 124.0))
# motor 130 em pé no cabo (faces retas para os lados), peso em cima
MOTOR = dict(c=(0.0, -6.5), z=(11.0, 36.0), D=20.0, plano=15.3, peso=(36.5, 48.0), R_peso=10.0, folga=0.3)
# placas em pé nas costas do cabo (face para trás), presas em trilhos nas duas metades
PLACAS = {"ADS1115": dict(larg=18.0, z=(21.0, 49.0)), "MCP23017": dict(larg=21.0, z=(50.0, 75.0))}
PLACA_Y = (-24.0, -22.4)              # face de trás e da frente da placa (1,6)
TRILHO = dict(larg=2.5, encaixe=1.0, folga=0.15)
# parafusos M3 que unem as metades (eixo x): (y, z)
TORRES = [(-20.0, 88.0), (10.0, 40.0), (-18.0, 6.0), (37.5, 116.0)]
TORRE_R = 4.0
FIO = dict(r=4.0, lado=(-15.0, -8.2), y=(-14.0, -6.0))   # furo dos fios no pé e subida ao lado do motor
# pé do manche (dentro do colar)
PE = dict(pesc_r=13.0, flange_r=16.0, z_fl=(-8.0, -4.0),
          # v6: a aba é uma peça solta (R44), parafusada por baixo no pé depois que o colar entra pelo pescoço
          flange_solta=True, paraf=((-8.5, 2.0), (8.5, 2.0)), paraf_L=12.0, furo_fio=4.2)
# prato de apoio do lado de fora, embaixo (borda da palma / mínimo)
APOIO_PALMA = dict(esp=5.0, raio=32.0, esc_y=0.55, centro=(16.0, -6.0))

# ============================== extensão ==============================
# Referencial da EXTENSÃO (lado direito): origem no centro da face de fora do topo da alavanca (onde entra o espigão),
# x = para fora, y = para a frente, z = para cima. A alavanca é reta e o garfo fica colado à face de fora (braco_L curto) (eixo ao longo de y); do
# cotovelo o tubo sobe inclinado para DENTRO (ângulo regulável em passos de 360/dentes graus). Com em_linha o garfo
# fica em cima da alavanca, centrado (continuação dela), preso por uma placa na face de fora e uma tampa sobre o topo:
# o manche vai de 60° para fora até 90° para dentro (deitado, paralelo à mesa). Sem em_linha: garfo ao lado, como antes.
EXT = dict(spig_L=14.5, braco_L=24.0, braco_y=28.0, braco_z=24.0, canal_r=4.0,
           cot_z=42.0, cot_r=16.0, poste_dx=10.0, poste_fora=12.0, garfo_vao=14.0,
           em_linha=True, cot_x=-11.0, placa_t=8.0, topo_alav=20.0, tampa=(0.6, 5.5), poste_meia=10.0,
           batente=dict(folga=0.2, x=(9.0, 24.0)), pino=dict(r=1.65, raio=11.0, cego=4.0, angulos=(0, 30, 90)), garfo_esp=7.0, m8=4.25,
           inclina=30.0, dentes=36, dente_h=1.2, dente_r=(7.0, 15.5),
           tubo_L=26.0, tubo_r=14.0, pescoco=18.0,
           rosca=dict(r=18.0, passo=3.0, prof=1.4, L=12.0, folga=0.35),
           colar=dict(r=23.0, z0=-20.0), manipulo=dict(r=15.0, h=12.0, porca_af=13.2, porca_h=6.8),
           gira=0.0)


# ============================== geometria básica ==============================

def _superelipse(a, b, n, k=36):
    out = []
    for i in range(k):
        th = 2 * math.pi * i / k
        c, s = math.cos(th), math.sin(th)
        out.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return out


def _bs(pts):
    bs = Part.BSplineCurve()
    bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire(bs.toShape())


def secao(z, yc, a, b, n=N_SE):
    return _bs([V(x, yc + y, z) for x, y in _superelipse(a, b, n)])


def secao_y(y, zc, a, b, n=N_HEAD):
    return _bs([V(x, y, zc + z) for x, z in _superelipse(a, b, n)])


def painel_base():
    """(n, u, v): normal do plano do painel (para fora: cima e trás), para a frente no plano, x."""
    a = math.radians(PAINEL_ANG)
    return V(0, -math.sin(a), math.cos(a)), V(0, math.cos(a), math.sin(a)), X1


def ponto_plano(u, v, w=0.0):
    n, eu, ev = painel_base()
    return PAINEL_P0 + eu * u + ev * v + n * w


def prato_centro():
    """Centro da esfera do prato (raio PRATO['R'])."""
    n, eu, _ = painel_base()
    return PAINEL_P0 + eu * OVAL["uc"] + n * (PRATO["R"] - PRATO["h"])


def ponto_prato(u, v, r=None):
    """Ponto da esfera de raio r (padrão: a superfície do prato) abaixo do ponto (u, v) do plano."""
    n = painel_base()[0]
    r = r or PRATO["R"]
    q = ponto_plano(u, v)
    d = q - prato_centro()
    dn = d.dot(n)
    return q + n * (-dn - math.sqrt(dn * dn - d.dot(d) + r * r))


def painel_placement(u=0.0, v=0.0, w=0.0):
    """Placement no prato: z local = normal da superfície (para o ar, rumo ao centro da esfera), y local ~ para a frente,
    x local ~ x. w desloca ao longo da normal (w < 0 = para dentro da casca)."""
    p = ponto_prato(u, v)
    m = (prato_centro() - p).normalize()
    ex = X1 - m * X1.dot(m)
    ex.normalize()
    return App.Placement(p + m * w, App.Rotation(ex, m.cross(ex), m, "ZXY"))


def _oval_pts(g=0.0, fechado_atras=None, k=48):
    """Contorno (v, u) do oval do painel inflado de g. Aberto para trás (estende 90) ou fechado com meia-superelipse."""
    o = OVAL
    A, B = o["A"] + g, o["B"] + g
    e = 2 / o["n"]
    fr = []
    for i in range(k + 1):
        th = math.pi * i / k - math.pi / 2
        s, c = math.sin(th), math.cos(th)
        fr.append((A * math.copysign(abs(s) ** e, s), o["uc"] + B * abs(c) ** e))
    if fechado_atras is None:
        return [(A, o["uc"] - 90)] + fr[::-1] + [(-A, o["uc"] - 90)]
    Bb = fechado_atras + g
    tr = []
    for i in range(1, k):
        th = math.pi * i / k + math.pi / 2
        s, c = math.sin(th), math.cos(th)
        tr.append((A * math.copysign(abs(s) ** e, s), o["uc"] - Bb * abs(c) ** e))
    return fr[::-1] + tr[::-1]


def _poly_plano(pts, w=0.0):
    n, eu, ev = painel_base()
    P = [PAINEL_P0 + ev * v + eu * u + n * w for v, u in pts]
    return Part.makePolygon(P + [P[0]])


def ferramenta_painel(desce=0.0):
    """O que sai da forma bruta para fazer o painel: prato (calota esférica) dentro do oval + aba curva na frente e nos
    lados (quarto de círculo até virar parede) + tudo acima. desce: desloca para dentro (para a cavidade)."""
    o = OVAL
    n = painel_base()[0]
    secs = []
    for k in range(7):
        f = math.radians(90 * k / 6)
        secs.append(_poly_plano(_oval_pts(o["r"] * (1 - math.cos(f))), o["r"] * math.sin(f)))
    secs.append(_poly_plano(_oval_pts(o["r"] + 40), o["r"] + 40))
    t = Part.makeLoft(secs, True, True)
    h = PRATO["h"]
    pr = _poly_plano(_oval_pts(0.0), -h - 1)
    esf = Part.makeSphere(PRATO["R"], prato_centro()).common(Part.Face(pr).extrude(n * (h + 12)))
    t = t.fuse(esf)
    if desce:
        t.translate(n * -desce)
    return t


def forma_bruta():
    cabo = Part.makeLoft([secao(*s) for s in CABO], True, False)
    cab = Part.makeLoft([secao_y(*s) for s in HEAD] + [Part.Vertex(PONTA)], True, False)
    return cabo.fuse(cab)


def polegar_eixo(ext=None):
    """(centro do topo plano, direção do eixo para fora) do botão do polegar."""
    p = POLEGAR
    a = math.radians(p["inclina"])
    return V(*p["q"]), V(-math.sin(a), 0, math.cos(a))


def cilindro_polegar():
    q, d = polegar_eixo()
    return Part.makeCylinder(POLEGAR["r"], POLEGAR["L"], q - d * POLEGAR["L"], d)


_MEMO = {}                               # formas pesadas já calculadas neste processo (zera ao recarregar o módulo)


def externo():
    if "externo" not in _MEMO:
        _MEMO["externo"] = _do_cache("externo", lambda: forma_bruta().cut(ferramenta_painel()).fuse(cilindro_polegar()))
    return _MEMO["externo"].copy()


def _do_cache(nome, calcular):
    """Forma guardada em freecad/.cache/<nome>_<hash dos scripts>.brep; as versões antigas são apagadas."""
    import os, glob
    arq = _chave_cache(nome)
    if os.path.exists(arq):
        s = Part.Shape()
        s.read(arq)
        return s
    s = calcular()
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    for velho in glob.glob(os.path.join(os.path.dirname(arq), nome + "_*.brep")):
        os.remove(velho)
    s.exportBrep(arq)
    return s


def _chave_cache(nome="casca"):
    """Hash dos scripts de que a casca depende: se nenhum mudou, a casca guardada em disco vale."""
    import hashlib, os
    h = hashlib.sha1()
    pasta = os.path.dirname(os.path.abspath(__file__))
    import params
    h.update(repr(params.PARAMS).encode())               # de params.py só os valores contam
    for m in ("build_alpha", "build_manche", "build_sela", "lib_pd"):
        with open(os.path.join(pasta, m + ".py"), "rb") as f:
            h.update(f.read())
    return os.path.join(pasta, ".cache", nome + "_" + h.hexdigest()[:16] + ".brep")


def face_painel(corpo=None):
    """Face do prato (esférica) na forma externa."""
    corpo = corpo or externo()
    R = PRATO["R"]
    fs = [F for F in corpo.Faces if F.Surface.__class__.__name__ == "Sphere" and abs(F.Surface.Radius - R) < 0.01]
    return max(fs, key=lambda F: F.Area)


def _face_plana(fp, d=0.0):
    """Projeção do contorno do prato no plano do painel (w = 0), recuada de d (d < 0 = inflada)."""
    n = painel_base()[0]
    pts = []
    for p in fp.OuterWire.discretize(240):
        pts.append(p - n * (p - PAINEL_P0).dot(n))
    f = Part.Face(Part.makePolygon(pts + [pts[0]]))
    return f.makeOffset2D(-d, 0) if d else f


def _prisma(fp, d, z0=-30.0, z1=30.0):
    n = painel_base()[0]
    f = _face_plana(fp, d)
    f.translate(n * z0)
    return f.extrude(n * (z1 - z0))


def _casca_esf(r0, r1):
    c = prato_centro()
    return Part.makeSphere(r1, c).cut(Part.makeSphere(r0, c))


def frente_y(z, corpo, x=0.0):
    """y da superfície da frente em (x, z): maior y onde a reta ao longo de y cruza o corpo."""
    return max(v.Point.y for v in corpo.section(Part.makeLine(V(x, 120, z), V(x, -60, z))).Vertexes)


# ============================== componentes (envelopes no referencial do manche) ==============================

def _env_m12_local():
    c = Part.makeCylinder(6.3, 24.5, V(0, 0, -24.5))
    c = c.fuse(Part.makeCylinder(8.4, 2.2, V(0, 0, -(PLACA_T + 2.2))))
    return c.fuse(Part.makeCylinder(8.0, 2.3, V(0, 0, 0)))


def _no_local(sh, pl):
    s = sh.copy()
    s.transformShape(pl.toMatrix())
    return s


def env_painel():
    """{nome: sólido} do que fica atrás da placa do painel (botões com porca; analógico + R33 + copo)."""
    import build_manche as BM
    h0 = BM.ANALOGICO["h0"]
    out = {}
    for k, (tipo, u, v) in PAINEL.items():
        if tipo == "M12":
            c = _env_m12_local()
        else:
            c = Part.makeBox(20.4, 22.0, 19.0, V(-10.2, -10.2, h0 - 4.0))
            c = c.fuse(Part.makeBox(31.0, 22.0, 4.0, V(-15.5, -11.0, h0 - 4.0)))
            c = c.fuse(Part.makeCylinder(RS_REBAIXO[0] + COPO["parede"], RS_REBAIXO[1] + COPO["fundo"],
                                         V(0, 0, -RS_REBAIXO[1] - COPO["fundo"])))
        out[k] = _no_local(c, painel_placement(u, v, 0))
    return out


def a_eixo(ext=None):
    """(ponto da superfície, normal horizontal para fora) do botão A em (A_X, A_Z)."""
    ext = ext or externo()
    yf = frente_y(A_Z, ext, A_X)
    inc = (frente_y(A_Z, ext, A_X + 1.0) - frente_y(A_Z, ext, A_X - 1.0)) / 2.0
    n = V(-inc, 1.0, 0).normalize()
    return V(A_X, yf, A_Z), (Y1 * (1 - A_INCLINA) + n * A_INCLINA).normalize()


def env_a(ext=None):
    q, d = a_eixo(ext)
    return _no_local(_env_m12_local().fuse(Part.makeCylinder(8.4, 2.2, V(0, 0, -W - 2.2))),
                     App.Placement(q, App.Rotation(Z1, d)))


def env_polegar(ext=None):
    q, d = polegar_eixo()
    return _no_local(_env_m12_local().fuse(Part.makeCylinder(8.4, 2.2, V(0, 0, -W - 2.2))),
                     App.Placement(q, App.Rotation(Z1, d)))


def kw11_caixa(folga=0.0):
    (x, y, z), (a, b, c) = KW11["c"], KW11["corpo"]
    return Part.makeBox(a + 2 * folga, b + 2 * folga, c + 2 * folga, V(x - a / 2 - folga, y - b / 2 - folga, z - c / 2 - folga))


def env_kw11():
    (x, y, z), (a, b, c) = KW11["c"], KW11["corpo"]
    L = KW11["alav"]
    return kw11_caixa().fuse(Part.makeBox(10.0, 4.0, L, V(x - 5.0, y - 2.0, z - c / 2 - L)))   # alavanca e curso


def env_motor():
    m = MOTOR
    (x, y), (z0, z1) = m["c"], m["z"]
    h = m["plano"] / 2
    c = Part.makeCylinder(m["D"] / 2, z1 - z0, V(x, y, z0)).common(Part.makeBox(2 * h, 40, z1 - z0, V(x - h, y - 20, z0)))
    return c.fuse(Part.makeCylinder(m["R_peso"], m["peso"][1] - m["peso"][0], V(x, y, m["peso"][0])))


def env_placas():
    out = {}
    for k, p in PLACAS.items():
        a = p["larg"] / 2
        z0, z1 = p["z"]
        pcb = Part.makeBox(2 * a, PLACA_Y[1] - PLACA_Y[0], z1 - z0, V(-a, PLACA_Y[0], z0))
        cima = Part.makeBox(2 * a - 3, 5.5, z1 - z0 - 3, V(-a + 1.5, PLACA_Y[1], z0 + 1.5))      # componentes
        baixo = Part.makeBox(2 * a - 3, 1.0, z1 - z0 - 3, V(-a + 1.5, PLACA_Y[0] - 1.0, z0 + 1.5))  # soldas
        out[k] = pcb.fuse([cima, baixo])
    return out


# ============================== gatilhos ==============================

def forma_gatilho():
    yp, zp = GAT["piv"]
    a = GAT["larg"] / 2
    pts = [V(-a, yp + y, zp + z) for y, z in GAT_PERFIL]
    g = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(X1 * 2 * a)
    g = g.fuse(Part.makeCylinder(5, 2 * a, V(-a, yp, zp), X1))
    y0, y1, z0, z1 = GAT_TRAVA
    g = g.fuse(Part.makeBox(2 * a, y1 - y0, z1 - z0, V(-a, yp + y0, zp + z0))).removeSplitter()
    g = g.cut(Part.makeCylinder(GAT["furo"], 2 * a + 2, V(-a - 1, yp, zp), X1))
    c = GAT_CAUDA
    g = g.fuse(Part.makeBox(2 * a, c["y"][1] - c["y"][0], c["z"][1] - c["z"][0],
                            V(-a, yp + c["y"][0], zp + c["z"][0]))).removeSplitter()
    xi, zi = GAT_IMA
    g = g.cut(Part.makeCylinder(2.1, 2.1, V(xi, yp + c["y"][1] + 0.01, zp + zi), -Y1))
    t = GAT_TORCAO                                         # mola de torção: bobina no cubo + canais das pernas
    h = t["rasgo"] / 2
    g = g.cut(Part.makeCylinder(t["r_bobina"], 2 * h, V(-h, yp, zp), X1))
    for a0, a1, r in (t["canal1"], t["canal2"]):
        a0, a1 = math.radians(a0), math.radians(a1)
        pts = [V(-h, yp, zp)] + [V(-h, yp + r * math.cos(a0 + (a1 - a0) * i / 8), zp + r * math.sin(a0 + (a1 - a0) * i / 8))
                                 for i in range(9)]
        g = g.cut(Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(X1 * 2 * h))
    return g


def env_gatilho(ang=0.0):
    yp, zp = GAT["piv"]
    g = forma_gatilho()
    if ang:
        g.rotate(V(0, yp, zp), X1, ang)
    return g


def forma_gatilho_frente():
    """R18: gancho do R1 (eixo M3 ao longo de x) com o braço para trás que levanta a alavanca do KW11."""
    yp, zp = GAT_F["piv"]
    a = GAT_F["larg"] / 2
    pts = [V(-a, yp + y, zp + z) for y, z in GAT_F_PERFIL]
    g = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(X1 * 2 * a)
    g.rotate(V(0, yp, zp), X1, GAT_F["gira"])
    g = g.fuse(Part.makeCylinder(4.5, 2 * a, V(-a, yp, zp), X1))
    b = GAT_F_BRACO
    g = g.fuse(Part.makeBox(b["larg"], -b["y0"], b["z"][1] - b["z"][0], V(-b["larg"] / 2, yp + b["y0"], zp + b["z"][0])))
    g = g.cut(Part.makeCylinder(GAT_F["furo"], 2 * a + 2, V(-a - 1, yp, zp), X1))
    return g.removeSplitter()


def env_gatilho_frente(ang=0.0):
    yp, zp = GAT_F["piv"]
    g = forma_gatilho_frente()
    if ang:
        g.rotate(V(0, yp, zp), X1, ang)
    return g


# ============================== casca ==============================

def cavidade():
    s0, s1 = CABO[0], CABO[1]
    t = Z_MIOLO / s1[0]
    lerp = lambda i: s0[i] + (s1[i] - s0[i]) * t
    secs = [(Z_MIOLO, lerp(1), lerp(2) - W, lerp(3) - W)] + [(z, yc, a - W, b - W) for z, yc, a, b in CABO[1:]]
    c = Part.makeLoft([secao(*s) for s in secs], True, False)
    hs = [(y, zc, a - W, b - W) for y, zc, a, b in HEAD if a - W > 3 and b - W > 3]
    ch = Part.makeLoft([secao_y(*s) for s in hs], True, False)
    return c.fuse(ch).cut(ferramenta_painel(PLACA_T))


def degrau(fp):
    """Anel sob a borda da placa do painel (apoio + ímãs)."""
    R = PRATO["R"]
    anel = _casca_esf(R + PLACA_T, R + PLACA_T + APOIO_T).common(_prisma(fp, -15.0)).cut(_prisma(fp, BORDA + APOIO_L))
    for c in env_painel().values():
        anel = anel.cut(c)
    return anel


def imas_painel(fp=None):
    """[(ponto na face de baixo da placa, normal para o ar)] dos 4 ímãs."""
    fp = fp or face_painel()
    n, eu, ev = painel_base()
    pts = _face_plana(fp, BORDA + 0.15 + 2.1 + 0.6).OuterWire.discretize(400)    # furo Ø4,2 sem vazar a borda da placa
    out = []
    for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        p = max(pts, key=lambda p: (p - PAINEL_P0).dot(eu * a + ev * b))
        u, v = (p - PAINEL_P0).dot(eu), (p - PAINEL_P0).dot(ev)
        q = ponto_prato(u, v, PRATO["R"] + PLACA_T)
        out.append((q, (prato_centro() - q).normalize()))
    return out


def nervuras_motor():
    m = MOTOR
    (mx, my), (z0, z1) = m["c"], m["z"]
    h = m["plano"] / 2 + m["folga"]
    vao = Part.makeCylinder(m["D"] / 2 + m["folga"], 200, V(mx, my, z0)).common(Part.makeBox(2 * h, 100, 200, V(mx - h, my - 50, z0)))
    fx, fy = FIO["lado"], FIO["y"]
    out = []
    for za in (z0 - 3, z1 - 5):
        r = Part.makeBox(80, 60, 3, V(-40, PLACA_Y[1] + 6.0, za)).cut(vao)
        r = r.cut(Part.makeBox(fx[1] - fx[0], fy[1] - fy[0], 10, V(fx[0], fy[0], za - 2)))   # passagem dos fios
        out.append(r)
    return out


def trilhos():
    out = []
    tr = TRILHO
    for p in PLACAS.values():
        a = p["larg"] / 2
        z0, z1 = p["z"]
        for s in (-1, 1):
            xa, xb = sorted((s * (a - tr["encaixe"]), s * (a + 30)))
            t = Part.makeBox(xb - xa, PLACA_Y[1] - PLACA_Y[0] + 2 * tr["larg"], z1 - z0, V(xa, PLACA_Y[0] - tr["larg"], z0))
            ga, gb = sorted((s * (a - tr["encaixe"] - 1), s * (a + tr["folga"])))
            t = t.cut(Part.makeBox(gb - ga, PLACA_Y[1] - PLACA_Y[0] + 2 * tr["folga"], z1 - z0 + 2,
                                   V(ga, PLACA_Y[0] - tr["folga"], z0 - 1)))
            out.append(t)
    return out


def reforcos():
    """O que volta a ser cheio dentro da casca."""
    out = [Part.makeCylinder(TORRE_R, 80, V(-40, y, z), X1) for y, z in TORRES]
    yp, zp = GAT["piv"]
    a = GAT["larg"] / 2 + GAT_FENDA["folga"]
    for s in (-1, 1):                                      # bossas do eixo do gatilho de trás, dos dois lados da fenda
        out.append(Part.makeCylinder(GAT["boss_r"], 30, V(s * a, yp, zp), X1 * s))
    b = GAT_BLOCO                                          # bloco do SS49E (atrás da fenda), até a frente
    out.append(Part.makeBox(2 * a + 2, b["y"][1] - b["y"][0] + 12, b["z"][1] - b["z"][0],
                            V(-a - 1, yp + b["y"][0], zp + b["z"][0])))
    ap = GAT_APOIO                                         # apoio da mola e do SS49E, preso na nervura do RB
    out.append(Part.makeBox(ap["larg"], ap["y"][1] - ap["y"][0], ap["z"][1] - ap["z"][0],
                            V(-ap["larg"] / 2, yp + ap["y"][0], zp + ap["z"][0])))
    yf, zf = GAT_F["piv"]
    af = GAT_F["larg"] / 2 + GAT_F_FENDA["folga"]
    for s in (-1, 1):                                      # bossas do eixo do gatilho da frente
        out.append(Part.makeCylinder(GAT_F["boss_r"], 30, V(s * af, yf, zf), X1 * s))
    nk = NERVURA_KW                                        # nervura atrás do KW11 (de parede a parede)
    out.append(Part.makeBox(80, nk["y"][1] - nk["y"][0], nk["z"][1] - nk["z"][0], V(-40, nk["y"][0], nk["z"][0])))
    out += berco_micro()
    yf, zf = GAT_F["piv"]                                  # batente do R18: travessa de parede a parede sob o braço
    bt, br = BATENTE_F, GAT_F_BRACO
    ya, yb = yf + br["y0"] + bt["dy"][0], yf + br["y0"] + bt["dy"][1]
    out.append(Part.makeBox(80, yb - ya, bt["esp"], V(-40, ya, zf + br["z"][0] - bt["esp"])))
    return out + nervuras_motor() + trilhos() + [reforco_polegar()]


def berco_micro():
    """Dois blocos (um em cada metade) que abraçam as pontas do micro; o vão é aberto em furos()."""
    (x, y, z), (a, b, c) = KW11["c"], KW11["corpo"]
    bc = BERCO
    fo, pa = bc["folga"], bc["parede"]
    y0 = NERVURA_KW["y"][1] - 0.01
    y1 = y + b / 2 + fo + bc["aba"]
    z0, z1 = z - c / 2 - fo - bc["apoio"], z + c / 2 + fo + bc["apoio"]
    out = []
    for s in (-1, 1):
        xa, xb = sorted((x + s * (a / 2 - bc["apoio"]), x + s * (a / 2 + fo + pa)))
        out.append(Part.makeBox(xb - xa, y1 - y0, z1 - z0, V(xa, y0, z0)))
    return out


def reforco_polegar():
    """Cheio em volta do alívio da cabeça do botão do polegar, para o alívio não furar a parede da cabeça."""
    q, d = polegar_eixo()
    r = Part.makeCylinder(8.8 + W, 6.0 + W, q - d * 2.4, d).common(externo())
    return r.cut(env_painel()["RS"])                       # o analógico fica a ~1,7 mm do alívio


def apoio_palma():
    ap = APOIO_PALMA
    m = App.Matrix()
    m.scale(1.0, ap["esc_y"], 1.0)
    pr = Part.makeCylinder(ap["raio"], ap["esp"]).transformGeometry(m)
    pr.translate(V(ap["centro"][0], ap["centro"][1], 0))
    return pr


def pe():
    p = PE
    z0, z1 = p["z_fl"]
    pesc = Part.makeCylinder(p["pesc_r"], -z1 + 0.01, V(0, 0, z1))
    if p.get("flange_solta"):
        return pesc
    return pesc.fuse(Part.makeCylinder(p["flange_r"], z1 - z0, V(0, 0, z0)))


def forma_pe_flange():
    """R44: aba do pé do manche (referencial do manche). O colar R42 entra primeiro pelo pescoço (o lábio dele passa
    no pescoço); depois esta arruela é parafusada por baixo (2 M3 x 12, cabeça embutida) e o colar a prende no tubo."""
    p = PE
    z0, z1 = p["z_fl"]
    a = Part.makeCylinder(p["flange_r"], z1 - z0, V(0, 0, z0))
    a = a.cut(Part.makeCylinder(p["furo_fio"], 20, V(0, 0, z0 - 5)))
    for x, y in p["paraf"]:
        a = a.cut(Part.makeCylinder(1.7, 20, V(x, y, z0 - 5)))
        a = a.cut(Part.makeCylinder(3.1, 2.2, V(x, y, z0 - 0.01)))          # cabeça embutida (a face encosta no tubo)
    return a


def furos_pe_flange():
    """Furos-guia dos M3 da aba no pé do manche."""
    p = PE
    z1 = p["z_fl"][1]
    fundo = p["paraf_L"] - (z1 - p["z_fl"][0]) + 2.2 + 1.0
    return [Part.makeCylinder(1.25, fundo, V(x, y, z1 - 0.01)) for x, y in p["paraf"]]


def _hex_x(af, L, base):
    r = af / math.sqrt(3)
    hx = Part.Face(Part.makePolygon([V(0, r * math.cos(math.radians(60 * k + 30)), r * math.sin(math.radians(60 * k + 30)))
                                     for k in range(7)])).extrude(X1 * L)
    hx.translate(base)
    return hx


def _eixo_m3(piv, meia):
    yp, zp = piv
    return [Part.makeCylinder(1.65, 40, V(0, yp, zp), X1),          # entra pelo lado de fora
            Part.makeCylinder(3.1, 40, V(meia + 6.0, yp, zp), X1),  # cabeça embutida
            Part.makeCylinder(1.25, 14, V(0, yp, zp), -X1)]         # rosqueia na bossa de dentro


def furos(corpo):
    out = []
    # fios: furo no pé até a altura do motor, ao lado dele
    out.append(Part.makeCylinder(FIO["r"], Z_MIOLO + 12, V(0, 0, PE["z_fl"][0] - 1)))
    fx, fy = FIO["lado"], FIO["y"]
    out.append(Part.makeBox(fx[1] - fx[0] + 8, fy[1] - fy[0], 6, V(fx[0], fy[0], Z_MIOLO - 1)))
    # torres: M3 x 35 de dentro (x < 0, cabeça embutida) para fora (porca sextavada embutida)
    for y, z in TORRES:
        out.append(Part.makeCylinder(1.7, 80, V(-40, y, z), X1))
        out.append(Part.makeCylinder(3.0, 40, V(-46.0, y, z), X1))              # cabeça: de -inf até x = -6
        out.append(_hex_x(5.7, 40, V(6.0, y, z)))                              # porca: de x = 6 para fora
    # gatilho de trás: fenda, eixo M3, SS49E e mola
    yp, zp = GAT["piv"]
    a = GAT["larg"] / 2 + GAT_FENDA["folga"]
    f = GAT_FENDA
    out.append(Part.makeBox(2 * a, f["y"][1] - f["y"][0], f["z"][1] - f["z"][0], V(-a, yp + f["y"][0], zp + f["z"][0])))
    out += _eixo_m3(GAT["piv"], a)
    xi, zi = GAT_IMA
    ap = GAT_APOIO                                         # SS49E entra por cima no apoio, atrás de 0,8 mm de pele
    out.append(Part.makeBox(4.4, 1.8, ap["z"][1] - zi + 3, V(xi - 2.2, yp + ap["y"][0] + 0.8, zp + zi - 1.7)))
    t = GAT_TORCAO                                         # ranhura da perna de cima da mola de torção, na face do apoio
    xr = (t["espiras"] + 1) * t["fio"] / 2
    rn = t["ranhura"]
    out.append(Part.makeBox(rn["larg"], rn["prof"] + 0.01, rn["z"][1] - rn["z"][0],
                            V(xr - rn["larg"] / 2, yp + ap["y"][0] - 0.01, zp + rn["z"][0])))
    # gatilho da frente: fenda e eixo M3
    yf, zf = GAT_F["piv"]
    af = GAT_F["larg"] / 2 + GAT_F_FENDA["folga"]
    f = GAT_F_FENDA
    out.append(Part.makeBox(2 * af, f["y"][1] - f["y"][0], f["z"][1] - f["z"][0], V(-af, yf + f["y"][0], zf + f["z"][0])))
    out.append(Part.makeBox(GAT_F_BRACO["larg"] + 3, -GAT_F_BRACO["y0"] + 3, 6,
                            V(-(GAT_F_BRACO["larg"] + 3) / 2, yf + GAT_F_BRACO["y0"] - 1.5, zf + GAT_F_BRACO["z"][0])))   # curso do braço (só para cima: embaixo fica o batente)
    out += _eixo_m3(GAT_F["piv"], af)
    # micro de mouse: vão do berço (justo), passagem do pino embaixo e dos terminais em cima, furos M2 na nervura
    (x, y, z), (a, b, c) = KW11["c"], KW11["corpo"]
    bc = BERCO
    out.append(kw11_caixa(bc["folga"]))
    ai = a / 2 - bc["apoio"]
    out.append(Part.makeBox(2 * ai, b + 2, KW11["pino"] + 0.6, V(x - ai, y - b / 2 - 1, z - c / 2 - KW11["pino"] - 0.6)))   # vão do pino (o braço entra por baixo)
    at = a / 2 - 0.6                                       # teto só nas quinas: os terminais saem até ~0,6 da ponta
    out.append(Part.makeBox(2 * at, b + 2, bc["terminal"] + 2.0, V(x - at, y - b / 2 - 1, z + c / 2 - 0.01)))
    for dx in (-KW11["furos"] / 2, KW11["furos"] / 2):
        out.append(Part.makeCylinder(0.8, 9, V(x + dx, y, z), -Y1))                  # guia Ø1,6: M2 rosqueado no plástico, sem porca
    # botão A
    q, d = a_eixo(corpo)
    out.append(Part.makeCylinder(6.15, 12, q + d * 2, -d))
    out.append(Part.makeCylinder(8.4, 10, q - d * 1.2, d))                          # assento plano da cabeça
    out.append(Part.makeCylinder(8.8, 30, q - d * W, -d))
    # botão do polegar: furo M12 no topo e oco do cilindro (porca e fios) até a cavidade
    q, d = polegar_eixo()
    out.append(Part.makeCylinder(6.35, 12, q + d * 2, -d))
    out.append(Part.makeCylinder(8.8, POLEGAR["L"] - 3, q - d * 2.4, -d))        # tampo de 2,4: a porca do botão encosta por baixo
    out.append(Part.makeCylinder(8.8, 6, q, d))                                  # alívio para a cabeça do botão junto à cabeça do manche
    # painel: rebaixo da placa e ímãs
    fp = face_painel(corpo)
    R = PRATO["R"]
    out.append(_casca_esf(R - 1, R + PLACA_T).common(_prisma(fp, BORDA)))
    for q, m in imas_painel(fp):
        out.append(Part.makeCylinder(2.1, 2.1, q - m * 2.1, m))
    return out


# ============================== detalhes imperiais (frisos rasos, fora das áreas de pegada) ==============================
IMPERIAL = dict(
    capuz_x=(-7.0, 7.0), capuz_z=146.0, capuz_y=4.0,   # dois frisos sobre o capuz, da ponta até perto do painel
    ventis_z=(126.0, 131.0, 136.0), ventis_y=(-7.0, 9.0), ventis_x=24.5,   # respiro na lateral de fora da cabeça
    r=0.85)                              # raio do tubo = profundidade do friso


def _tubo(e, r):
    """tubo de raio r ao longo da aresta e, com pontas arredondadas."""
    p0 = e.valueAt(e.FirstParameter)
    t0 = e.tangentAt(e.FirstParameter)
    c = Part.Wire([Part.makeCircle(r, p0, t0)])
    tb = Part.Wire([e]).makePipeShell([c], True, True)
    tb = Part.Solid(tb.Shells[0])
    if tb.Volume < 0:
        tb.reverse()
    p1 = e.valueAt(e.LastParameter)
    return tb.fuse([Part.makeSphere(r, p0), Part.makeSphere(r, p1)])


def _plano(p, n, big=300.0):
    return Part.Plane(p, n).toShape(-big, big, -big, big)


def _corte(ext, plano, caixa):
    sec = ext.section(plano)
    return [x for e in sec.Edges for x in e.common(caixa).Edges if x.Length > 2.0]


def frisos_imperiais(ext):
    I = IMPERIAL
    r = I["r"]
    out = []
    for x in I["capuz_x"]:          # frisos longitudinais no topo do capuz
        pl = _plano(V(x, 0, 0), V(1, 0, 0))
        cx = Part.makeBox(4, 200, 100, V(x - 2, I["capuz_y"], I["capuz_z"]))
        out += [_tubo(e, r) for e in _corte(ext, pl, cx) if e.BoundBox.YLength > 15]   # só o dorso, não a aba de trás
    for z in I["ventis_z"]:         # respiro: ranhuras horizontais na lateral de fora
        pl = _plano(V(0, 0, z), V(0, 0, 1))
        cx = Part.makeBox(40, I["ventis_y"][1] - I["ventis_y"][0], 4, V(I["ventis_x"], I["ventis_y"][0], z - 2))
        out += [_tubo(e, r) for e in _corte(ext, pl, cx)]
    return out


def casca():
    ext = externo()
    fp = face_painel(ext)
    cav = cavidade()
    for r in reforcos():
        cav = cav.cut(r)
    cav = cav.cut(degrau(fp))
    sh = ext.cut(cav)
    sh = sh.fuse([pe(), apoio_palma()])
    for f in furos(ext):
        sh = sh.cut(f)
    if IMPERIAL:
        sh = sh.cut(frisos_imperiais(ext))
    return sh


def casca_cache():
    """casca(), guardada em freecad/.cache (uma por versão dos scripts)."""
    return _do_cache("casca", casca)


def metades():
    sh = casca_cache()
    fora = Part.makeBox(300, 400, 400, V(0, -200, -100))
    return sh.cut(fora), sh.common(fora)


# ============================== placa do painel (no referencial de painel_placement(0, 0, 0)) ==============================

def forma_painel_global():
    import build_manche as BM
    import lib_pd as L
    fp = face_painel()
    R = PRATO["R"]
    placa = _casca_esf(R, R + PLACA_T).common(_prisma(fp, BORDA + 0.15))
    r, fundo = RS_REBAIXO
    k = RS_CHANFRO
    cp, cf = COPO["parede"], COPO["fundo"]
    h0 = BM.ANALOGICO["h0"]
    for nome, (tipo, u, v) in PAINEL.items():
        pl = painel_placement(u, v, 0)
        if tipo == "M12":
            placa = placa.cut(_no_local(Part.makeCylinder(L.val("btn12_hole / 2"), 20, V(0, 0, -10)), pl))
            continue
        loc_add = Part.makeCylinder(r + cp, fundo + cf, V(0, 0, -fundo - cf))
        zt, zb = -fundo - cf, -fundo + h0
        for dx, dy in ((13, 9), (-13, -9)):
            loc_add = loc_add.fuse(Part.makeCylinder(2.5, zt - zb + 0.01, V(dx, dy, zb)))
        placa = placa.fuse(_no_local(loc_add, pl))
        loc_cut = Part.makeCylinder(r, fundo + 10, V(0, 0, -fundo))
        loc_cut = loc_cut.fuse(Part.makeCone(r, r + k + 5, k + 5, V(0, 0, -k)))
        loc_cut = loc_cut.fuse(Part.makeCylinder(L.val("ls_D / 2"), 20, V(0, 0, -15)))
        for dx, dy in ((13, 9), (-13, -9)):
            loc_cut = loc_cut.fuse(Part.makeCylinder(0.8, 7, V(dx, dy, zb - 0.01)))
        placa = placa.cut(_no_local(loc_cut, pl))
    for q, m in imas_painel(fp):
        placa = placa.cut(Part.makeCylinder(2.1, 2.1, q - m * 0.01, m))
    return placa


def forma_painel():
    return _no_local(forma_painel_global(), painel_placement().inverse())


# ============================== extensão em Z ==============================

def _ext_dir():
    a = math.radians(EXT["inclina"])
    return V(-math.sin(a), 0, math.cos(a))


def cotovelo_c():
    if EXT.get("em_linha"):
        return V(EXT["cot_x"], 0, EXT["cot_z"])
    return V(EXT["braco_L"], 0, EXT["cot_z"])


def manche_placement_ext():
    """Placement do referencial do manche no referencial da extensão."""
    e = EXT
    d = _ext_dir()
    o = cotovelo_c() + d * (e["tubo_L"] + e["rosca"]["L"] - PE["z_fl"][0])
    r = App.Rotation(Y1, -e["inclina"]).multiply(App.Rotation(Z1, e["gira"]))
    return App.Placement(o, r)


def _dentes(y0, sentido, n, h, r0, r1, fase=0.0):
    """Coroa de dentes radiais (prismas triangulares) na face y = y0, saindo para sentido (+1/-1) em y."""
    larg = 2 * math.pi * r1 / n
    tri = Part.Face(Part.makePolygon([V(r0, 0, -larg / 2), V(r0, sentido * h, 0), V(r0, 0, larg / 2), V(r0, 0, -larg / 2)]))
    d = tri.extrude(V(r1 - r0, 0, 0))
    out = []
    for k in range(n):
        t = d.copy()
        t.rotate(V(0, 0, 0), Y1, fase + 360.0 * k / n)
        out.append(t)
    sh = out[0].fuse(out[1:])
    sh.translate(V(0, y0, 0))
    return sh


def _rosca(r_maior, prof, passo, L, interna=False):
    """Filete triangular (60°) helicoidal ao longo de z, de z = 0 a L."""
    r_menor = r_maior - prof
    meia = prof * math.tan(math.radians(30)) * 1.0
    hx = Part.makeHelix(passo, L, r_menor if not interna else r_maior)
    if interna:
        perfil = Part.makePolygon([V(r_maior + 0.01, 0, -meia), V(r_menor, 0, 0), V(r_maior + 0.01, 0, meia), V(r_maior + 0.01, 0, -meia)])
    else:
        perfil = Part.makePolygon([V(r_menor - 0.01, 0, -meia), V(r_maior, 0, 0), V(r_menor - 0.01, 0, meia), V(r_menor - 0.01, 0, -meia)])
    sw = Part.Wire(hx).makePipeShell([perfil], True, True)
    return sw


def forma_ext_braco():
    """R40: espigão (entra na alavanca) + braço deitado para fora + garfo do cotovelo."""
    import lib_pd as L
    e = EXT
    if e.get("em_linha"):
        return _forma_ext_braco_em_linha()
    c = cotovelo_c()
    sp = Part.makeCylinder(L.val("spig_D / 2"), e["spig_L"], V(0, 0, 0), -X1)
    by, bz = e["braco_y"] / 2, e["braco_z"] / 2
    br = Part.makeBox(e["braco_L"], 2 * by, 2 * bz, V(0, -by, -bz))
    br = br.makeFillet(5.0, [ed for ed in br.Edges if abs(ed.tangentAt(ed.FirstParameter).x) > 0.99])
    g0, ge = e["garfo_vao"] / 2, e["garfo_esp"]
    garfo = []
    for s in (-1, 1):
        y0 = s * g0 if s > 0 else -g0 - ge
        bochecha = Part.makeCylinder(e["cot_r"], ge, V(c.x, y0, c.z), Y1)
        x0 = max(0.0, c.x - e["poste_dx"])                # poste da bochecha: do cotovelo para dentro até x0 (não entra na alavanca)
        # poste: sobe do braço até o cotovelo, quase todo do lado de fora, para o manche poder deitar para dentro (90°)
        bochecha = bochecha.fuse(Part.makeBox(c.x + e["poste_fora"] - x0, ge, c.z + bz, V(x0, y0, -bz)))
        garfo.append(bochecha)
    sh = sp.fuse([br] + garfo).removeSplitter()
    sh = sh.cut(Part.makeCylinder(e["cot_r"] + 1.0, e["garfo_vao"], V(c.x, -g0, c.z), Y1))   # vão do cotovelo
    sh = sh.cut(Part.makeBox(40, e["garfo_vao"], 40, V(c.x, -g0, c.z - 20)))
    sh = sh.cut(Part.makeCylinder(e["m8"], 60, V(c.x, -30, c.z), Y1))
    # dentes: a bochecha da frente (+y) tem os sulcos onde entram os dentes do cotovelo
    sh = sh.cut(_dentes(g0, 1, e["dentes"], e["dente_h"], *e["dente_r"]).transformGeometry(
        App.Matrix(1, 0, 0, c.x, 0, 1, 0, 0, 0, 0, 1, c.z, 0, 0, 0, 1)))
    # fios: canal ao longo do braço e saída por cima, antes do garfo
    xs = c.x - e["cot_r"] - 6
    sh = sh.cut(Part.makeCylinder(e["canal_r"], xs + e["spig_L"] + 1, V(-e["spig_L"] - 1, 0, 0), X1))
    sh = sh.cut(Part.makeCylinder(e["canal_r"], bz + 1, V(xs, 0, 0), Z1))
    return sh


def _forma_ext_braco_em_linha():
    """R40 em linha: espigão na face de fora do topo da alavanca + placa que sobe colada nessa face + tampa por cima do
    topo da alavanca + garfo centrado sobre a alavanca (o cotovelo fica em cima dela, como continuação)."""
    import lib_pd as L
    e = EXT
    c = cotovelo_c()
    sp = Part.makeCylinder(L.val("spig_D / 2"), e["spig_L"], V(0, 0, 0), -X1)
    by, bz = e["braco_y"] / 2, e["braco_z"] / 2
    t = e["placa_t"]
    z0, z1 = e["topo_alav"] + e["tampa"][0], e["topo_alav"] + e["tampa"][1]
    xa = -L.val("arm_X1 - arm_X0") - 1.0                   # borda de dentro da alavanca (com sobra)
    placa = Part.makeBox(t, 2 * by, z1 + bz, V(0, -by, -bz))
    tampa = Part.makeBox(t - xa, 2 * by, z1 - z0, V(xa, -by, z0))
    corpo = placa.fuse(tampa).removeSplitter()
    arestas = [ed for ed in corpo.Edges if ed.BoundBox.YLength > 2 * by - 0.1 and ed.BoundBox.ZMin > z0 - 0.1
               and (ed.BoundBox.XMax < xa + 0.1 or ed.BoundBox.XMin > t - 0.1)]
    try:
        corpo = corpo.makeFillet(3.0, arestas)              # cantos de cima da tampa arredondados
    except Exception:
        pass
    # batente dos 90°: calço do lado de dentro, logo abaixo do tubo deitado (o peso da mão cai nele, não nos dentes).
    # Fica todo acima do topo da alavanca (não desce pela face de dentro): a R40 entra deslizando em -x pelo espigão.
    bt = e["batente"]
    zt = c.z - e["tubo_r"] - bt["folga"]
    bat = Part.makeBox(bt["x"][1] - bt["x"][0], 2 * by, zt - z0, V(c.x - bt["x"][1], -by, z0))
    corpo = corpo.fuse(bat).removeSplitter()
    g0, ge = e["garfo_vao"] / 2, e["garfo_esp"]
    garfo = []
    for sg in (-1, 1):
        y0 = g0 if sg > 0 else -g0 - ge
        boch = Part.makeCylinder(e["cot_r"], ge, V(c.x, y0, c.z), Y1)
        pm = e["poste_meia"]
        boch = boch.fuse(Part.makeBox(2 * pm, ge, c.z - z1 + 1, V(c.x - pm, y0, z1 - 1)))
        garfo.append(boch)
    sh = sp.fuse([corpo] + garfo).removeSplitter()
    sh = sh.cut(Part.makeCylinder(e["cot_r"] + 1.0, e["garfo_vao"], V(c.x, -g0, c.z), Y1))   # vão do cotovelo
    sh = sh.cut(Part.makeCylinder(e["m8"], 60, V(c.x, -30, c.z), Y1))
    sh = sh.cut(_dentes(g0, 1, e["dentes"], e["dente_h"], *e["dente_r"]).transformGeometry(
        App.Matrix(1, 0, 0, c.x, 0, 1, 0, 0, 0, 0, 1, c.z, 0, 0, 0, 1)))
    # furo-guia do M3 x 20 que trava o espigão (entra por trás da alavanca, ver trava_M3 em build_alavanca)
    sh = sh.cut(Part.makeCylinder(1.25, 16, V(44 - L.val("arm_X1"), -12, 6), Y1))
    # pino de trava (3 mm): entra pela bochecha da frente, atravessa o disco do cotovelo e termina cego na de trás
    pn = e["pino"]
    y_fim = -g0 - pn["cego"]
    sh = sh.cut(Part.makeCylinder(pn["r"], g0 + ge + 1 - y_fim, V(c.x, y_fim, c.z - pn["raio"]), Y1))
    # fios: pelo espigão até a placa, sobem por dentro dela e saem no topo, embaixo do cotovelo
    xs = t / 2
    sh = sh.cut(Part.makeCylinder(e["canal_r"], xs + e["spig_L"] + 1, V(-e["spig_L"] - 1, 0, 0), X1))
    sh = sh.cut(Part.makeCylinder(e["canal_r"] + 0.3, z1 + 1, V(xs, 0, -0.5), Z1))    # raio diferente: malha sem defeito
    return sh


def forma_ext_cotovelo():
    """R41: articulação (entre as bochechas) + tubo inclinado + rosca do colar."""
    e = EXT
    c = cotovelo_c()
    d = _ext_dir()
    g0 = e["garfo_vao"] / 2 - 0.2
    disco = Part.makeCylinder(e["cot_r"], 2 * g0, V(c.x, -g0, c.z), Y1)
    a = math.radians(e["inclina"])
    pesc = Part.makeBox(2 * e["tubo_r"], 2 * g0, e["pescoco"] + 1)
    pesc.Placement = App.Placement(V(c.x, 0, c.z), App.Rotation(Y1, -e["inclina"]))
    pesc.translate(App.Rotation(Y1, -e["inclina"]).multVec(V(-e["tubo_r"], -g0, 0)))
    tubo = Part.makeCylinder(e["tubo_r"], e["tubo_L"] - e["pescoco"], c + d * e["pescoco"], d)
    r = e["rosca"]
    nucleo = Part.makeCylinder(r["r"] - r["prof"], r["L"], c + d * e["tubo_L"], d)
    fil = _rosca(r["r"], r["prof"], r["passo"], r["L"] - 1.0)
    fil = fil.transformGeometry(App.Placement(c + d * (e["tubo_L"] + 0.5), App.Rotation(Y1, -e["inclina"])).toMatrix())
    sh = disco.fuse([pesc, tubo, nucleo, Part.Solid(fil) if fil.ShapeType != "Solid" else fil]).removeSplitter()
    sh = sh.fuse(_dentes(g0, 1, e["dentes"], e["dente_h"], *e["dente_r"], fase=0.0).transformGeometry(
        App.Matrix(1, 0, 0, c.x, 0, 1, 0, 0, 0, 0, 1, c.z, 0, 0, 0, 1)))
    sh = sh.cut(Part.makeCylinder(e["m8"], 60, V(c.x, -30, c.z), Y1))
    if e.get("em_linha"):                                  # furos do pino de trava: um para cada posição travável
        pn = e["pino"]
        for ang in pn["angulos"]:
            q = c + App.Rotation(Y1, ang - e["inclina"]).multVec(V(0, 0, -pn["raio"]))
            sh = sh.cut(Part.makeCylinder(pn["r"], 30, V(q.x, -15, q.z), Y1))
    # fios: entram pela barriga do tubo (lado de baixo) e sobem pelo centro até o manche
    s_in = e["pescoco"] + 4
    sh = sh.cut(Part.makeCylinder(e["canal_r"], e["tubo_L"] + r["L"] - s_in + 1, c + d * s_in, d))
    baixo = V(math.cos(a), 0, math.sin(a))                 # perpendicular a d, para fora/baixo
    sh = sh.cut(Part.makeCylinder(e["canal_r"], e["tubo_r"] + 2, c + d * s_in, baixo))
    return sh


def forma_ext_colar():
    """R42: porca do colar, no referencial do manche (z = 0 na base do cabo)."""
    e = EXT
    r = e["rosca"]
    z0 = e["colar"]["z0"]
    n = Part.makeCylinder(e["colar"]["r"], -z0, V(0, 0, z0))
    n = n.cut(Part.makeCylinder(PE["pesc_r"] + 0.4, 10, V(0, 0, -5)))                 # lábio
    n = n.cut(Part.makeCylinder(PE["flange_r"] + 0.4, PE["z_fl"][1] - PE["z_fl"][0] + 0.3, V(0, 0, PE["z_fl"][0] - 0.3)))
    n = n.cut(Part.makeCylinder(r["r"] - r["prof"] + r["folga"], PE["z_fl"][0] - z0 + 0.5, V(0, 0, z0 - 0.5)))
    fil = _rosca(r["r"] + r["folga"], r["prof"], r["passo"], -z0 + PE["z_fl"][0] - 0.5)          # sulco = filete com folga
    fil.translate(V(0, 0, z0 + 0.5))                       # mesma fase do filete do tubo (começa 0,5 acima da base)
    n = n.cut(Part.Solid(fil) if fil.ShapeType != "Solid" else fil)
    for k in range(12):                                     # estrias para a mão
        a = 2 * math.pi * k / 12
        n = n.cut(Part.makeCylinder(2.0, -z0 - 4, V(e["colar"]["r"] * math.cos(a), e["colar"]["r"] * math.sin(a), z0 + 2)))
    return n


def forma_ext_manipulo():
    """R43: manípulo do M8, atrás do garfo (lado do jogador), com a porca embutida."""
    e = EXT
    c = cotovelo_c()
    m = e["manipulo"]
    y0 = -e["garfo_vao"] / 2 - e["garfo_esp"]
    k = Part.makeCylinder(m["r"], m["h"], V(c.x, y0, c.z), -Y1)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k = k.cut(Part.makeCylinder(3.0, m["h"], V(c.x + m["r"] * math.cos(a), y0, c.z + m["r"] * math.sin(a)), -Y1))
    k = k.cut(Part.makeCylinder(e["m8"], m["h"] + 2, V(c.x, y0 + 1, c.z), -Y1))
    r = m["porca_af"] / math.sqrt(3)
    hx = Part.Face(Part.makePolygon([V(c.x + r * math.cos(math.radians(60 * i)), y0, c.z + r * math.sin(math.radians(60 * i)))
                                     for i in range(7)])).extrude(V(0, -m["porca_h"], 0))
    return k.cut(hx)


# ============================== documento e montagem ==============================
# Referencial da MANOPLA (o da v2, usado pela montagem): origem em (arm_X0 + arm_dX - grip_L, piv_Y + head_Y, piv_Z + head_Z)
# na alavanca a 0°. A extensão começa na face de fora do topo da alavanca: (arm_X1 + arm_dX, ...) -> desloca grip_L + largura.

def ext_para_manopla():
    import lib_pd as L
    return App.Placement(V(L.val("arm_X1 - arm_X0 + grip_L"), 0, 0), App.Rotation())


def manche_para_manopla():
    return ext_para_manopla().multiply(manche_placement_ext())


def _feature(nome, sh):
    import lib_pd as L
    base = L.DOC.getObject(nome[:3] + "_forma") or L.DOC.addObject("Part::Feature", nome[:3] + "_forma")
    base.Shape = sh
    base.Visibility = False
    b = L.body(nome)
    b.BaseFeature = base
    return b


def _no(sh, pl):
    s = sh.copy()
    s.transformShape(pl.toMatrix())           # rígido: não converte a geometria (transformGeometry estraga a rosca)
    return s


def build_all():
    import build_manche as BM
    BM.ref_motor()
    pm, pe_ = manche_para_manopla(), ext_para_manopla()
    out = []
    for nome, sh in zip(("R12_manopla", "R31_manopla_cima"), metades()):
        ss = sorted(sh.Solids, key=lambda x: -x.Volume)
        if len(ss) > 1:
            print("  ", nome, "pedaços soltos descartados:", [round(x.Volume, 2) for x in ss[1:]])
        out.append(_feature(nome, _no(ss[0], pm)))
    out.append(_feature("R13_painel", forma_painel()))
    out.append(_feature("R17_gatilho", _no(forma_gatilho(), pm)))
    out.append(_feature("R18_gatilho_frente", _no(forma_gatilho_frente(), pm)))
    out.append(_feature("R40_ext_braco", _no(forma_ext_braco(), pe_)))
    out.append(_feature("R41_ext_cotovelo", _no(forma_ext_cotovelo(), pe_)))
    out.append(_feature("R42_ext_colar", _no(forma_ext_colar(), pm)))
    out.append(_feature("R43_ext_manipulo", _no(forma_ext_manipulo(), pe_)))
    import build_sela as BS
    out.append(BS.suporte_analogico())
    return out


NOMES_ESQ = {"RS": "LS", "X": "Y", "POL": "E2", "A": "E1"}   # mesmo lugar no manche esquerdo (espelho)


def montar(no_manche, src, gb, t, E=False):
    """Links do manche (direito, ou o esquerdo espelhado) no conjunto da alavanca (chamado pela montagem)."""
    nm = (lambda k: NOMES_ESQ.get(k, k)) if E else (lambda k: k)
    gira = App.Placement(V(), App.Rotation(Z1, 180 if E else 0))     # o espelho troca o lado livre do analógico
    import build_manche as BM
    pm = manche_para_manopla()
    for nome in ("R17_gatilho", "R18_gatilho_frente", "R40_ext_braco", "R41_ext_cotovelo", "R42_ext_colar", "R43_ext_manipulo"):
        no_manche(t + nome[1:3], src(nome), App.Placement())
    no_manche(t + "13", src("R13_painel"), pm.multiply(painel_placement()))
    h0 = BM.ANALOGICO["h0"]
    for k, (tipo, u, v) in PAINEL.items():
        if tipo == "stick":
            no_manche(f"M_C03_{nm(k)}", gb("C03_analogico_hall"), pm.multiply(painel_placement(u, v, -RS_REBAIXO[1])).multiply(gira))
            no_manche(t + "33", gb("R33_suporte_analogico"), pm.multiply(painel_placement(u, v, -RS_REBAIXO[1] + h0)).multiply(gira))
        else:
            no_manche(f"M_C01_{nm(k)}", gb("C01_botao_M12"), pm.multiply(painel_placement(u, v, 0)))
    ext = externo()
    q, d = polegar_eixo()
    no_manche(f"M_C01_{nm('POL')}", gb("C01_botao_M12"), pm.multiply(App.Placement(q, App.Rotation(Z1, d))))
    q, d = a_eixo(ext)
    no_manche(f"M_C01_{nm('A')}", gb("C01_botao_M12"), pm.multiply(App.Placement(q - d * 1.2, App.Rotation(Z1, d))))
    m = MOTOR
    no_manche("M_C10_" + ("E" if E else "D"), gb("C10_motor_130"), pm.multiply(App.Placement(V(m["c"][0], m["c"][1], m["z"][0]), App.Rotation())))
