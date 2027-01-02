"""v6 - manche "imperial": corpo octogonal com ranhuras (da v2) e cabeça compacta arredondada com painel quadrado
(forma aprovada em capturas/v6_03_proto.png; o protótipo de forma está em proto_v6.py).
Referencial do MANCHE (o mesmo da v5; lado direito, o esquerdo é o espelho em x):
  z = para cima ao longo do cabo (z = 0 na base do cabo), y = para a frente (gatilho), x = para FORA (lado do mínimo)
Comandos do direito (só peças já compradas):
  polegar: painel da cabeça = analógico RS (R3 no clique) em cima, B e X (M12) embaixo; A (M12) no topo do toco octogonal
  indicador: gatilho único RT (analógico: ímã Ø4 x 2 na cauda + SS49E no apoio da frente; volta por mola de TRAÇÃO
             entre a cauda e um parafuso M3 na cabeça, escondida)
  médio: RB = botão M12 direto na frente do braço, no topo das ranhuras
  vibração: motor 130 em pé no fundo do cabo; ADS1115 e MCP23017 em pé nas costas do cabo, acima do motor
Peças impressas:
  R12_manopla       metade de DENTRO da casca (x < 0, lado do polegar; leva o toco do A)
  R31_manopla_cima  metade de FORA (x > 0)
  R13_painel        placa plana do painel (3 mm), presa por 4 M2 nos cantos; copo do analógico como na v5
  R17_gatilho (RT), R18_botao_rb (tampinha do RB), R33_suporte_analogico (o da v2)
  R40..R43          extensão em Z da v5 (sem mudança; vêm do build_alpha)
Ferragens: 5 M3 x 16 + porcas (metades; o da cabeça segura também a mola), 1 M3 x 25 + porca (eixo do gatilho),
           4 M2 x 8 (placa do painel), 2 M2 x 6 (suporte do analógico),
           mola de tração Ø5, fio 0,4 a 0,5, ~17 mm com os ganchos.
"""
import math
import functools
import FreeCAD as App
import Part
import build_alpha as BA
from build_alpha import (EXT, PE, _ext_dir, cotovelo_c, manche_placement_ext, ext_para_manopla, manche_para_manopla,
                         forma_ext_braco, forma_ext_cotovelo, forma_ext_colar, forma_ext_manipulo, _feature, _no)

V = App.Vector
ALPHA = True                          # a montagem chama montar() daqui (como na v5)
V6 = True
X1, Y1, Z1 = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ============================== forma externa (do protótipo aprovado) ==============================
# corpo: (z, centro y, meia largura x, meia profundidade y, chanfro 45°)
# acima das ranhuras as costas inclinam para a frente e entram no plano das costas da cabeça (sem degrau)
CORPO = [(0, 0.0, 16.5, 18.5, 6.5), (20, 0.0, 16.5, 18.5, 7.0), (71, 0.0, 16.5, 18.5, 7.0), (86, 1.15, 17.3, 17.35, 7.0),
         (96, 2.85, 19.5, 17.15, 7.5), (104, 4.925, 23.5, 18.075, 8.5), (112, 6.95, 27.0, 19.05, 9.5),
         (122, 8.2, 28.3, 18.8, 10.0), (130, 8.8, 28.3, 18.2, 10.0)]
COLAR = dict(z=(0.0, 11.0), folga=1.5)
RANHURAS = dict(z0=17.0, passo=5.8, n=9, altura=3.0, prof=2.0)
CINTA = dict(z=(70.0, 79.0), folga=1.2)
CAB_LARG = 28.5                        # meia largura da cabeça
CAB_INCL = 5.0                         # cabeça inclinada para a frente (graus), girando na quina de baixo das costas
CAB_PIVO = (-13.0, 106.0)


def _incl(y, z):
    a = math.radians(CAB_INCL)
    dy, dz = y - CAB_PIVO[0], z - CAB_PIVO[1]
    return (round(CAB_PIVO[0] + dy * math.cos(a) + dz * math.sin(a), 3), round(CAB_PIVO[1] - dy * math.sin(a) + dz * math.cos(a), 3))


CAB_PERFIL = [_incl(*p) for p in [(-13.0, 106.0), (14.0, 104.0), (46.0, 108.0), (54.0, 132.0), (42.0, 160.0), (12.0, 174.0), (-9.0, 170.0)]]
CAB_RAIO = 11.0                        # arredondamento das arestas da cabeça
TOCO = dict(base=(-17.5, 0.0, 76.0), dir=(-0.55, -0.08, 0.83), L=27.0, meia=11.0, ch=3.8, parede=2.2, topo=2.5)
# estilo (cortes rasos na casca)
RECORTE = dict(recuo=12.5, larg=0.9, prof=0.7)
EMBLEMA = dict(r=(9.0, 7.6, 4.2), raios=6, prof=0.8)       # centro = parafuso da mola (TORRES[0])
ALETAS = dict(n=5, passo=4.2, larg=2.0, prof=1.4, comp=14.0)   # rasgos verticais na frente da cabeça

# ============================== miolo ==============================
W = 2.8                                # parede
Z_MIOLO = 8.0                          # abaixo disso o cabo é maciço (pé)
# cavidade do cabo: mesma forma do corpo, parede de 4 na região das ranhuras (ranhura de 2 + 2 de parede)
CAV = [(Z_MIOLO, 0.0, 12.5, 14.5, 5.5)] + [(z, yc, a - (4.0 if z <= 71 else W), b - (4.0 if z <= 71 else W), k - 1.5)
                                           for z, yc, a, b, k in CORPO if z >= 71]
# painel: placa plana de 3 mm num rebaixo de 4,5 (fica 1,5 abaixo da borda); cantos concêntricos ao arredondamento
PAINEL = dict(borda=4.5, rebaixo=4.5, placa_t=3.0, folga=0.2, chanfro=0.8,
              aba=2.0, aba_t=2.5, paraf_recuo=4.5, paraf_r=3.5, paraf_L=8.0)
# comandos do painel (x, v): v ao longo do painel (para cima); placement com z = normal para fora
PAINEL_BOT = {"RS": ("stick", 0.0, 9.0), "B": ("M12", -11.5, -14.0), "X": ("M12", 11.5, -14.0)}
LEDS_PAINEL = dict(r=1.3, dx=17.0, dv=7.0)          # pontos decorativos nos cantos de cima da placa
RS_REBAIXO = (14.0, 4.0)               # rebaixo do analógico na placa (raio, fundo)
RS_CHANFRO = 1.5
COPO = dict(parede=2.0, fundo=3.0)
# gatilho (RT): eixo M3 em x; perfil (dy, dz) relativo ao eixo; cauda para cima com o ímã na frente
GAT = dict(piv=_incl(33.0, 114.0), larg=11.0, boss_r=4.5, folga=0.5, curso=18.0)
GAT_PERFIL = [(-3.0, 15.5), (3.0, 15.5), (3.0, 2.0), (6.5, -3.0), (8.5, -9.0), (8.0, -15.0), (9.0, -21.0), (12.5, -26.5),
              (10.5, -29.5), (6.0, -27.5), (3.0, -22.0), (1.0, -15.0), (-1.0, -9.0), (-4.5, -3.5), (-4.5, 0.0), (-3.0, 2.0)]
GAT_IMA = 9.0                          # z relativo do ímã (Ø4 x 2, na face da frente da cauda)
GAT_GANCHO = (round(13.0 * math.sin(math.radians(CAB_INCL)), 3), round(13.0 * math.cos(math.radians(CAB_INCL)), 3), 0.8)  # furo do gancho da mola na cauda (y, z relativos, raio), girado com a cabeça
GAT_APOIO = dict(y0=8.0, z=(4.0, 14.0), larg=12.0)     # apoio do SS49E na frente da cauda (também batente do curso)
SS49E = dict(larg=4.3, esp=1.8, alt=3.3, pele=0.8)
GAT_TRAVA = dict(y=(-7.5, -3.2), z=(4.0, 8.5))         # travessa atrás da cauda: batente de repouso
GAT_FENDA = dict(y=(-6.5, 9.0), z0=95.0, dz=2.0)
# RB: botão M12 direto na frente do braço, no centro (furo dividido entre as metades), porca por dentro;
# a faixa das ranhuras em volta do botão fica lisa
RB = dict(x=-6.3, z=70.0, face=18.5, porca_r=8.6, liso=(-16.5, 3.5, 61.0, 79.0), almofada_r=9.0)
# deslocado para o lado do polegar (ponta do dedo médio): furo todo na R12; uma almofada rente à frente (y = face)
# preenche o chanfro embaixo da tampa, para a aba do botão apoiar plana
# motor 130 em pé no fundo (planos em x), placas nas costas acima dele
MOTOR_C = (0.0, 4.0)
MOTOR_Z0 = 8.5
PLACAS = {"MCP23017": dict(larg=21.0, z=(81.0, 106.0))}
# ADS1115 na cabeça, encostado na parede de cima da frente: 28 mm em x (atravessa o corte), 18 mm ao longo da parede;
# fios soldados direto na placa (sem barra de pinos), componentes para dentro. Preso por 2 trilhos nas bordas
ADS_CAB = dict(larg=28.0, alt=18.0, s0=7.0, folga_parede=0.2, solda=1.0, pcb=1.6, comp=2.5, trilho=2.5, encaixe=1.0,
               folga=0.15)
PLACA_X = 1.0                          # deslocadas para fora (longe do botão A, que entra pelo toco)
PLACA_Y = (-4.4, -2.8)                 # face de trás e da frente da PCB (componentes para trás, soldas para a frente)
TRILHO = dict(larg=2.5, encaixe=1.0, folga=0.15)
# torres M3 (y, z, x da cabeça, x da porca, vão no meio): a primeira é a âncora da mola (gancho no vão)
TORRES = [_incl(21.5, 141.0) + (-7.0, 7.0, 3.2), _incl(32.0, 150.0) + (-6.0, 6.0, 0.0), (8.0, 58.0, -6.0, 6.0, 0.0),
          (9.0, 4.0, -6.0, 6.0, 0.0), (-10.0, 48.5, -6.0, 6.0, 0.0)]
TORRE_R = 4.0
FIO = dict(r=3.5, de=(0.0, 0.0, -9.0), ate=(-6.5, -9.5, Z_MIOLO + 1.0))    # cabo de 6 vias: do centro do pé para trás


# ============================== utilidades ==============================

def octogono(z, yc, a, b, k):
    p = [(a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k), (-a + k, b)]
    pts = [V(x, yc + y, z) for x, y in p]
    return Part.makePolygon(pts + [pts[0]])


def prisma_oct(z0, z1, yc, a, b, k):
    return Part.Face(octogono(z0, yc, a, b, k)).extrude(V(0, 0, z1 - z0))


def _ret_arred(w, h, r, z0, z1):
    """Retângulo de cantos redondos |x| <= w, |y| <= h, de z0 a z1 (local)."""
    r = max(min(r, w - 0.01, h - 0.01), 0.05)
    b = Part.makeBox(2 * (w - r), 2 * h, z1 - z0, V(-(w - r), -h, z0)).fuse(
        Part.makeBox(2 * w, 2 * (h - r), z1 - z0, V(-w, -(h - r), z0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.fuse(Part.makeCylinder(r, z1 - z0, V(sx * (w - r), sy * (h - r), z0)))
    return b.removeSplitter()


def _uniao(lst):
    lst = [s for s in lst if s is not None]
    return functools.reduce(lambda a, b: a.fuse(b), lst[1:], lst[0]) if len(lst) > 1 else lst[0]


def _cil_x(y, z, r, x0=-45.0, x1=45.0):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), X1)


def _hex_x(af, L, base):
    r = af / math.sqrt(3)
    hx = Part.Face(Part.makePolygon([V(0, r * math.cos(math.radians(60 * k + 30)), r * math.sin(math.radians(60 * k + 30)))
                                     for k in range(7)])).extrude(X1 * L)
    hx.translate(base)
    return hx


def _arredonda(sh, raios):
    for r in raios:
        try:
            return sh.makeFillet(r, sh.Edges)
        except Exception:
            continue
    print("   arredondamento falhou:", raios)
    return sh


# ============================== painel: referencial ==============================

def _plano_painel():
    """Plano da face de trás da cabeça (do primeiro ao último ponto do perfil): centro, u (para cima), n (para fora), L."""
    (ya, za), (yb, zb) = CAB_PERFIL[0], CAB_PERFIL[-1]
    u = V(0, yb - ya, zb - za)
    L = u.Length
    u.normalize()
    n = V(0, -u.z, u.y)
    return V(0, (ya + yb) / 2, (za + zb) / 2), u, n, L


def painel_dims():
    _, _, _, L = _plano_painel()
    p = PAINEL
    return CAB_LARG - p["borda"], L / 2 - p["borda"], CAB_RAIO - p["borda"]    # meia largura, meia altura, raio do canto


def painel_placement(x=0.0, v=0.0, w=0.0):
    """z local = normal para fora; w = 0 na face de cima da placa (1,5 abaixo da borda da cabeça)."""
    c, u, n, _ = _plano_painel()
    topo = PAINEL["rebaixo"] - PAINEL["placa_t"]
    return App.Placement(c + X1 * x + u * v + n * (w - topo), App.Rotation(X1, u, n, "ZXY"))


def _pp(sh, x=0.0, v=0.0, w=0.0):
    return _no(sh, painel_placement(x, v, w))


def parafusos_painel():
    w0, hh, _ = painel_dims()
    r = PAINEL["paraf_recuo"]
    return [(sx * (w0 - r), sy * (hh - r)) for sx in (-1, 1) for sy in (-1, 1)]


# ============================== forma externa ==============================

def corpo():
    c = Part.makeLoft([octogono(*s) for s in CORPO], True, True)
    z0, z1 = COLAR["z"]
    s = CORPO[0]
    c = c.fuse(prisma_oct(z0, z1, s[1], s[2] + COLAR["folga"], s[3] + COLAR["folga"], s[4] + 0.5))
    c = c.cut(Part.makeBox(80, 80, 0.8, V(-40, -40, 5.0)).cut(prisma_oct(4, 7, 0.0, 17.2, 19.2, 6.8)))   # friso no colar
    r = RANHURAS
    for i in range(r["n"]):
        z = r["z0"] + i * r["passo"]
        anel = Part.makeBox(80, 80, r["altura"], V(-40, -40, z)).cut(
            prisma_oct(z - 1, z + r["altura"] + 1, 0.0, 16.5 - r["prof"], 18.5 - r["prof"], 7.0 - 0.5))
        c = c.cut(anel)
    x0, x1, z0, z1 = RB["liso"]
    liso = Part.makeLoft([octogono(*s) for s in CORPO], True, True).common(Part.makeBox(x1 - x0, 30, z1 - z0, V(x0, 0, z0)))
    r = RB
    almofada = Part.makeCylinder(r["almofada_r"], 8.0, V(r["x"], r["face"] - 8.0, r["z"]), Y1)
    return c.fuse([liso, almofada]).removeSplitter()


def _perfil_face(off=0.0):
    f = Part.Face(Part.makePolygon([V(0, y, z) for y, z in CAB_PERFIL] + [V(0, *CAB_PERFIL[0])]))
    return f.makeOffset2D(off, join=2) if off else f


def cabeca():
    h = _perfil_face().extrude(V(2 * CAB_LARG, 0, 0))
    h.translate(V(-CAB_LARG, 0, 0))
    # a aresta de baixo das costas fica viva: as costas do pescoço continuam o plano do painel sem degrau
    yb, zb = CAB_PERFIL[0]
    viva = [e for e in h.Edges if all(abs(v.Point.y - yb) < 0.01 and abs(v.Point.z - zb) < 0.01 for v in e.Vertexes)]
    arestas = [e for e in h.Edges if not any(e.isSame(v) for v in viva)]
    for r in (CAB_RAIO, CAB_RAIO - 1, CAB_RAIO - 2):
        try:
            h2 = h.makeFillet(r, arestas)
        except Exception:
            continue
        # aresta viva com arredondamento pequeno (não forma bico nos cantos)
        ev = [e for e in h2.Edges if abs(e.BoundBox.YMax - yb) < 0.3 and abs(e.BoundBox.ZMin - zb) < 0.3
              and e.BoundBox.XLength > 10]
        for rv in (3.0, 2.0):
            try:
                return h2.makeFillet(rv, ev)
            except Exception:
                continue
        return h2
    print("   arredondamento da cabeça falhou")
    return _arredonda(h, (CAB_RAIO, CAB_RAIO - 1, CAB_RAIO - 2))


def _toco_eixo():
    t = TOCO
    d = V(*t["dir"])
    d.normalize()
    return V(*t["base"]), d


def toco():
    t = TOCO
    b, d = _toco_eixo()
    s = Part.Face(octogono(0, 0, t["meia"], t["meia"], t["ch"])).extrude(V(0, 0, t["L"] + 14))
    s.Placement = App.Placement(b - d * 14, App.Rotation(Z1, d))
    return s


def toco_topo():
    b, d = _toco_eixo()
    return b + d * TOCO["L"], d


def externo():
    return corpo().fuse([cabeca(), toco()]).removeSplitter()


# ============================== cavidades e reforços ==============================

def cav_corpo():
    return Part.makeLoft([octogono(*s) for s in CAV], True, True)


def cav_cabeca():
    h = _perfil_face(-W).extrude(V(2 * (CAB_LARG - W), 0, 0))
    h.translate(V(-(CAB_LARG - W), 0, 0))
    return _arredonda(h, (CAB_RAIO - W, CAB_RAIO - W - 1, CAB_RAIO - W - 2, 5.0))


def cav_toco():
    t = TOCO
    b, d = _toco_eixo()
    m = t["meia"] - t["parede"]
    s = Part.Face(octogono(0, 0, m, m, t["ch"] - 0.9)).extrude(V(0, 0, t["L"] + 14 - t["topo"]))
    s.Placement = App.Placement(b - d * 14, App.Rotation(Z1, d))
    return s


def aba_painel():
    """Degrau que apoia a placa (borda de 2 mm em volta + 4 bossas dos M2), no referencial do painel."""
    p = PAINEL
    w0, hh, rp = painel_dims()
    t = p["placa_t"]
    fora = _ret_arred(w0 + 4, hh + 4, rp + 4, -t - p["aba_t"], -t)
    dentro = _ret_arred(w0 - p["aba"], hh - p["aba"], rp - p["aba"], -t - p["aba_t"] - 1, -t + 1)
    s = fora.cut(dentro)
    for x, v in parafusos_painel():
        s = s.fuse(Part.makeCylinder(p["paraf_r"], p["paraf_L"], V(x, v, -t - p["paraf_L"])))
    return _pp(s)


def bossas_gatilho():
    yp, zp = GAT["piv"]
    a = GAT["larg"] / 2 + GAT["folga"]
    return [_cil_x(yp, zp, GAT["boss_r"], a, 45.0), _cil_x(yp, zp, GAT["boss_r"], -45.0, -a)]


def colunas():
    out = []
    for y, z, _, _, vao in TORRES:
        if vao:
            out += [_cil_x(y, z, TORRE_R, vao, 45.0), _cil_x(y, z, TORRE_R, -45.0, -vao)]
        else:
            out.append(_cil_x(y, z, TORRE_R))
    return out


def apoio_ss49e():
    yp, zp = GAT["piv"]
    a = GAT_APOIO
    return Part.makeBox(a["larg"], 30, a["z"][1] - a["z"][0], V(-a["larg"] / 2, yp + a["y0"], zp + a["z"][0]))


def trava_gatilho():
    yp, zp = GAT["piv"]
    t = GAT_TRAVA
    return Part.makeBox(90, t["y"][1] - t["y"][0], t["z"][1] - t["z"][0], V(-45, yp + t["y"][0], zp + t["z"][0]))


def env_motor(folga=0.0):
    import build_manche as BM
    m = BM.MOTOR
    h = m["plano"] / 2 + folga
    L0 = m["u1"] - m["u0"]
    x, y = MOTOR_C
    corpo_ = Part.makeCylinder(m["D"] / 2 + folga, L0, V(x, y, MOTOR_Z0)).common(
        Part.makeBox(2 * h, 30, L0, V(x - h, y - 15, MOTOR_Z0)))
    p0, p1 = m["peso"]
    return corpo_.fuse(Part.makeCylinder(m["R_peso"] + folga, p1 - p0, V(x, y, MOTOR_Z0 + p0 - m["u0"])))


def nervuras_motor():
    import build_manche as BM
    m = BM.MOTOR
    out = []
    furo = env_motor(m["folga"])
    canal = Part.makeBox(9, 7, 80, V(FIO["ate"][0] - 4.5, FIO["ate"][1] - 3.5, 0))
    for u0, u1 in m["nervuras"]:
        z0 = MOTOR_Z0 + u0 - m["u0"]
        out.append(Part.makeBox(60, 60, u1 - u0, V(-30, -30, z0)).cut(furo).cut(canal))
    return out


def env_placas():
    out = {}
    for k, p in PLACAS.items():
        a = p["larg"] / 2
        z0, z1 = p["z"]
        py = p.get("y", PLACA_Y)
        pcb = Part.makeBox(2 * a, py[1] - py[0], z1 - z0, V(-a, py[0], z0))
        comp = Part.makeBox(2 * a - 3, 5.5, z1 - z0 - 3, V(-a + 1.5, py[0] - 5.5, z0 + 1.5))     # componentes
        sold = Part.makeBox(2 * a - 3, 1.0, z1 - z0 - 3, V(-a + 1.5, py[1], z0 + 1.5))          # soldas
        out[k] = pcb.fuse([comp, sold])
        out[k].translate(V(p.get("x", PLACA_X), 0, 0))
    out["ADS1115"] = env_ads_cab()
    return out


def _ads_frame():
    """Referencial da placa do ADS na cabeça: x, u (ao longo da parede, para a frente e para baixo), n (para dentro)."""
    (ya, za), (yb, zb) = CAB_PERFIL[5], CAB_PERFIL[4]
    u = V(0, yb - ya, zb - za)
    u.normalize()
    n = V(0, -u.z, u.y)
    if n.z > 0:
        n = n * -1
    a = ADS_CAB
    o = V(0, ya, za) + u * a["s0"] + n * W
    x = u.cross(n)                         # base direita (x, u, n); a placa é simétrica em x
    return App.Placement(o, App.Rotation(App.Matrix(x.x, u.x, n.x, 0, x.y, u.y, n.y, 0, x.z, u.z, n.z, 0, 0, 0, 0, 1)))


def env_ads_cab():
    a = ADS_CAB
    hx = a["larg"] / 2
    n0 = a["folga_parede"]
    sold = Part.makeBox(2 * hx - 3, a["alt"] - 3, a["solda"], V(-hx + 1.5, 1.5, n0))
    pcb = Part.makeBox(2 * hx, a["alt"], a["pcb"], V(-hx, 0, n0 + a["solda"]))
    comp = Part.makeBox(2 * hx - 3, a["alt"] - 3, a["comp"], V(-hx + 1.5, 1.5, n0 + a["solda"] + a["pcb"]))
    return _no(sold.fuse([pcb, comp]), _ads_frame())


def trilhos_ads_cab():
    a = ADS_CAB
    hx = a["larg"] / 2
    n_pcb = a["folga_parede"] + a["solda"]
    out = []
    for borda, sgn in ((0.0, -1), (a["alt"], 1)):
        s_a, s_b = sorted((borda - sgn * a["encaixe"], borda + sgn * a["trilho"]))
        t = Part.makeBox(2 * hx + 3, s_b - s_a, n_pcb + a["pcb"] + 1.5 + 0.5, V(-hx - 1.5, s_a, -0.5))
        g_a, g_b = sorted((borda - sgn * (a["encaixe"] + 1), borda + sgn * a["folga"]))
        t = t.cut(Part.makeBox(2 * hx + 3 + 2, g_b - g_a, a["pcb"] + 2 * a["folga"], V(-hx - 2.5, g_a, n_pcb - a["folga"])))
        out.append(_no(t, _ads_frame()))
    return out


def trilhos():
    corpo_ = Part.makeLoft([octogono(*s) for s in CORPO], True, True)
    out = []
    tr = TRILHO
    for p in PLACAS.values():
        a = p["larg"] / 2
        z0, z1 = p["z"]
        py = p.get("y", PLACA_Y)
        for s in (-1, 1):
            xa, xb = sorted((s * (a - tr["encaixe"]), s * (a + 8)))
            px = p.get("x", PLACA_X)
            xa, xb = xa + px, xb + px
            t = Part.makeBox(xb - xa, py[1] - py[0] + 2 * tr["larg"], z1 - z0, V(xa, py[0] - tr["larg"], z0))
            ga, gb = sorted((s * (a - tr["encaixe"] - 1), s * (a + tr["folga"])))
            ga, gb = ga + px, gb + px
            t = t.cut(Part.makeBox(gb - ga, py[1] - py[0] + 2 * tr["folga"], z1 - z0 + 2,
                                   V(ga, py[0] - tr["folga"], z0 - 1)))
            out.append(t.common(corpo_))          # só dentro do cabo (não invade o toco do botão A)
    return out


def rb_placement():
    """Placement do M12 do RB: origem na face de fora, z local para a frente."""
    r = RB
    return App.Placement(V(r["x"], r["face"], r["z"]), App.Rotation(Z1, Y1))


def furos_rb():
    import lib_pd as L
    r = RB
    out = [Part.makeCylinder(L.val("btn12_hole / 2"), 12.0, V(r["x"], r["face"] - 10.0, r["z"]), Y1)]
    out.append(Part.makeCylinder(r["porca_r"], 10.0, V(r["x"], r["face"] - 3.0 - 10.0, r["z"]), Y1))   # porca por dentro (parede de 3 no botão)
    return out


def reforcos():
    return [aba_painel(), apoio_ss49e(), trava_gatilho()] + bossas_gatilho() + colunas() + \
        nervuras_motor() + trilhos() + trilhos_ads_cab()


# ============================== gatilho ==============================

def forma_gatilho():
    yp, zp = GAT["piv"]
    a = GAT["larg"] / 2
    pts = [V(-a, yp + dy, zp + dz) for dy, dz in GAT_PERFIL]
    g = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(X1 * 2 * a)
    g = g.fuse(_cil_x(yp, zp, GAT["boss_r"], -a, a)).removeSplitter()
    g = g.cut(_cil_x(yp, zp, 1.75))                                                          # eixo M3
    g = g.cut(Part.makeCylinder(2.05, 2.2, V(0, yp + 3.0 - 2.1, zp + GAT_IMA), Y1))           # ímã Ø4 x 2
    gy, gz, gr = GAT_GANCHO
    g = g.cut(_cil_x(yp + gy, zp + gz, gr))                                                  # gancho da mola
    return g


def env_gatilho(ang=0.0):
    g = forma_gatilho()
    if ang:
        g.rotate(V(0, *GAT["piv"]), X1, ang)
    return g


def mola_pontos(ang=0.0):
    """Centro do gancho na cauda (girado) e da âncora (parafuso da primeira torre)."""
    yp, zp = GAT["piv"]
    gy, gz, _ = GAT_GANCHO
    a = math.radians(ang)
    g = V(0, yp + gy * math.cos(a) - gz * math.sin(a), zp + gy * math.sin(a) + gz * math.cos(a))
    return g, V(0, TORRES[0][0], TORRES[0][1])


def env_mola(ang=0.0, r=2.5):
    g, a = mola_pontos(ang)
    d = a - g
    return Part.makeCylinder(r, d.Length, g, d)


def env_ss49e():
    yp, zp = GAT["piv"]
    s = SS49E
    y0 = yp + GAT_APOIO["y0"] + s["pele"]
    return Part.makeBox(s["larg"], s["esp"], s["alt"], V(-s["larg"] / 2, y0, zp + GAT_IMA - s["alt"] / 2))


# ============================== furos ==============================

def furos():
    out = []
    # cabo: do centro do pé (canal da extensão) para trás, até a cavidade
    a, b = V(*FIO["de"]), V(*FIO["ate"])
    out.append(Part.makeCylinder(FIO["r"], (b - a).Length, a, b - a))
    # torres M3: cabeça embutida do lado de dentro (x < 0), porca sextavada do lado de fora
    for y, z, xc, xp, _ in TORRES:
        out.append(_cil_x(y, z, 1.7))
        out.append(_cil_x(y, z, 3.1, -60.0, xc))
        out.append(_hex_x(5.7, 60.0, V(xp, y, z)))
    # eixo do gatilho: M3 x 25 de dentro para fora, porca do lado de fora
    yp, zp = GAT["piv"]
    a_ = GAT["larg"] / 2 + GAT["folga"]
    out.append(_cil_x(yp, zp, 1.7))
    out.append(_cil_x(yp, zp, 3.1, -60.0, -a_ - 4.0))
    out.append(_hex_x(5.7, 60.0, V(a_ + 4.0, yp, zp)))
    # fenda do gatilho no fundo da cabeça
    f = GAT_FENDA
    out.append(Part.makeBox(2 * a_, f["y"][1] - f["y"][0], zp + f["dz"] - f["z0"], V(-a_, yp + f["y"][0], f["z0"])))
    # SS49E no apoio: rasgo aberto para cima (fios)
    s = SS49E
    y0 = yp + GAT_APOIO["y0"] + s["pele"]
    z0 = zp + GAT_IMA - s["alt"] / 2
    out.append(Part.makeBox(s["larg"], s["esp"], zp + GAT_APOIO["z"][1] - z0 + 1, V(-s["larg"] / 2, y0, z0)))
    # botão A no topo do toco
    q, d = toco_topo()
    import lib_pd as L
    out.append(Part.makeCylinder(L.val("btn12_hole / 2"), 12.0, q - d * 10.0, d))
    out.append(Part.makeCylinder(7.0, 20.0, q - d * 30.0, d))          # passagem do corpo e dos pinos do A pela parede do pescoço
    out += furos_rb()
    # painel: rebaixo da placa e furos-guia dos M2
    p = PAINEL
    w0, hh, rp = painel_dims()
    out.append(_pp(_ret_arred(w0, hh, rp, -p["placa_t"], 30.0)))
    for x, v in parafusos_painel():
        out.append(_pp(Part.makeCylinder(0.8, p["paraf_L"] + 0.5, V(x, v, -p["placa_t"] - p["paraf_L"]))))
    return out


def estilo(ext_):
    """Cortes rasos: recorte de painel e emblema nas laterais da cabeça, aletas na frente."""
    out = []
    rc = RECORTE
    try:
        anel = _perfil_face(-rc["recuo"]).cut(_perfil_face(-rc["recuo"] - rc["larg"]))
        for sx in (-1, 1):
            x0 = CAB_LARG - rc["prof"] if sx > 0 else -CAB_LARG - 5
            t = anel.extrude(V(rc["prof"] + 5, 0, 0))
            t.translate(V(x0, 0, 0))
            out.append(t)
    except Exception as e:
        print("   recorte falhou:", e)
    em = EMBLEMA
    ye, ze = TORRES[0][0], TORRES[0][1]
    r0, r1, r2 = em["r"]
    emb = _cil_x(ye, ze, r0, 0, 1).cut(_cil_x(ye, ze, r1, 0, 1))
    emb = emb.fuse(_cil_x(ye, ze, r2, 0, 1).cut(_cil_x(ye, ze, r2 - 1.0, 0, 1)))
    for i in range(em["raios"]):
        a = 2 * math.pi * i / em["raios"] + math.pi / 2
        raio = Part.makeBox(1, r1 - r2 + 0.4, 1.6, V(0, r2 - 0.2, -0.8))
        raio.rotate(V(), X1, math.degrees(a))
        raio.translate(V(0, ye, ze))
        emb = emb.fuse(raio)
    for sx in (-1, 1):
        t = emb.copy()
        t.translate(V(CAB_LARG - em["prof"] if sx > 0 else -CAB_LARG - 1 + em["prof"], 0, 0))
        out.append(t)
    (ya, za), (yb, zb) = CAB_PERFIL[2], CAB_PERFIL[3]
    u = V(0, yb - ya, zb - za)
    Lf = u.Length
    u.normalize()
    nf = V(0, u.z, -u.y)
    if nf.y < 0:
        nf = nf * -1
    al = ALETAS
    for i in range(al["n"]):
        m = V(0, ya, za) + u * (Lf / 2 + (i - (al["n"] - 1) / 2) * al["passo"])
        caixa = Part.makeBox(al["larg"], al["comp"], 10, V(-al["larg"] / 2, -al["comp"] / 2, -al["prof"]))
        m = V(0, ya, za) + u * (Lf / 2) + X1 * ((i - (al["n"] - 1) / 2) * al["passo"])
        caixa.Placement = App.Placement(m, App.Rotation(X1, u, nf, "ZXY"))
        out.append(caixa)
    return out


# ============================== casca e metades ==============================

def casca():
    ext_ = externo()
    cav = _uniao([cav_corpo(), cav_cabeca(), cav_toco()])
    for r in reforcos():
        cav = cav.cut(r)
    sh = ext_.cut(cav)
    sh = sh.fuse(BA.pe())
    for f in furos() + estilo(ext_) + BA.furos_pe_flange():
        sh = sh.cut(f)
    if len(sh.Solids) > 1:                 # descarta lascas soltas dos cortes
        sh = max(sh.Solids, key=lambda so: so.Volume)
    return sh


def _chave_cache(nome):
    import hashlib, os
    h = hashlib.sha1()
    pasta = os.path.dirname(os.path.abspath(__file__))
    import params
    h.update(repr(params.PARAMS).encode())
    for m in ("build_v6", "build_alpha", "build_manche", "lib_pd"):
        with open(os.path.join(pasta, m + ".py"), "rb") as f:
            h.update(f.read())
    return os.path.join(pasta, ".cache", f"{nome}_{h.hexdigest()[:12]}.brep")


def _do_cache(nome, calcular):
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


def casca_cache():
    return _do_cache("casca_v6", casca)


def metades():
    sh = casca_cache()
    fora = Part.makeBox(300, 400, 400, V(0, -200, -100))
    return sh.cut(fora), sh.common(fora)


# ============================== placa do painel (referencial de painel_placement()) ==============================

def forma_painel():
    import build_manche as BM
    import lib_pd as L
    p = PAINEL
    w0, hh, rp = painel_dims()
    f = p["folga"]
    placa = _ret_arred(w0 - f, hh - f, rp - f, -p["placa_t"], 0.0)
    try:
        placa = placa.makeChamfer(p["chanfro"], [e for e in placa.Edges if abs(e.BoundBox.ZMin) < 0.01 and abs(e.BoundBox.ZMax) < 0.01])
    except Exception:
        pass
    r, fundo = RS_REBAIXO
    k = RS_CHANFRO
    cp, cf = COPO["parede"], COPO["fundo"]
    h0 = BM.ANALOGICO["h0"]
    for nome, (tipo, x, v) in PAINEL_BOT.items():
        if tipo == "M12":
            placa = placa.cut(Part.makeCylinder(L.val("btn12_hole / 2"), 20, V(x, v, -10)))
            continue
        zt, zb = -fundo - cf, -fundo + h0
        add = Part.makeCylinder(r + cp, fundo + cf, V(x, v, zt))
        for dx, dy in ((13, 9), (-13, -9)):
            add = add.fuse(Part.makeCylinder(2.5, zt - zb + 0.01, V(x + dx, v + dy, zb)))
        placa = placa.fuse(add)
        cut = Part.makeCylinder(r, fundo + 10, V(x, v, -fundo))
        cut = cut.fuse(Part.makeCone(r, r + k + 5, k + 5, V(x, v, -k)))
        cut = cut.fuse(Part.makeCylinder(L.val("ls_D / 2"), 20, V(x, v, -15)))
        for dx, dy in ((13, 9), (-13, -9)):
            cut = cut.fuse(Part.makeCylinder(0.8, 7, V(x + dx, v + dy, zb - 0.01)))
        placa = placa.cut(cut)
    for x, v in parafusos_painel():                                  # M2 escareado
        placa = placa.cut(Part.makeCylinder(1.1, 10, V(x, v, -5)))
        placa = placa.cut(Part.makeCone(1.1, 2.3, 1.2, V(x, v, -1.2)))
    le = LEDS_PAINEL
    for sx in (-1, 1):                                               # pontos decorativos (pintar de vermelho)
        placa = placa.cut(Part.makeCylinder(le["r"], 0.6, V(sx * le["dx"], hh - le["dv"], -0.6)))
    return placa


def forma_painel_global():
    return _pp(forma_painel())


# ============================== peças e montagem ==============================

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
    out.append(_feature("R40_ext_braco", _no(forma_ext_braco(), pe_)))
    out.append(_feature("R41_ext_cotovelo", _no(forma_ext_cotovelo(), pe_)))
    out.append(_feature("R42_ext_colar", _no(forma_ext_colar(), pm)))
    out.append(_feature("R44_aba_pe", _no(BA.forma_pe_flange(), pm)))
    out.append(_feature("R43_ext_manipulo", _no(forma_ext_manipulo(), pe_)))
    import build_sela as BS
    out.append(BS.suporte_analogico())
    return out


NOMES_ESQ = {"RS": "LS", "X": "Y", "B": "E2", "A": "E1", "RB": "LB"}   # mesmo lugar no manche esquerdo (espelho)


def montar(no_manche, src, gb, t, E=False):
    """Links do manche (direito, ou o esquerdo espelhado) no conjunto da alavanca (chamado pela montagem)."""
    nm = (lambda k: NOMES_ESQ.get(k, k)) if E else (lambda k: k)
    gira = App.Placement(V(), App.Rotation(Z1, 180 if E else 0))     # o espelho troca o lado livre do analógico
    import build_manche as BM
    pm = manche_para_manopla()
    for nome in ("R17_gatilho", "R40_ext_braco", "R41_ext_cotovelo", "R42_ext_colar", "R43_ext_manipulo", "R44_aba_pe"):
        no_manche(t + nome[1:3], src(nome), App.Placement())
    no_manche(t + "13", src("R13_painel"), pm.multiply(painel_placement()))
    h0 = BM.ANALOGICO["h0"]
    for k, (tipo, x, v) in PAINEL_BOT.items():
        if tipo == "stick":
            no_manche(f"M_C03_{nm(k)}", gb("C03_analogico_hall"), pm.multiply(painel_placement(x, v, -RS_REBAIXO[1])).multiply(gira))
            no_manche(t + "33", gb("R33_suporte_analogico"), pm.multiply(painel_placement(x, v, -RS_REBAIXO[1] + h0)).multiply(gira))
        else:
            no_manche(f"M_C01_{nm(k)}", gb("C01_botao_M12"), pm.multiply(painel_placement(x, v, 0)))
    q, d = toco_topo()
    no_manche(f"M_C01_{nm('A')}", gb("C01_botao_M12"), pm.multiply(App.Placement(q, App.Rotation(Z1, d))))
    no_manche(f"M_C01_{nm('RB')}", gb("C01_botao_M12"), pm.multiply(rb_placement()))
    import build_manche as BM2
    m = BM2.MOTOR
    no_manche("M_C10_" + ("E" if E else "D"), gb("C10_motor_130"), pm.multiply(App.Placement(V(MOTOR_C[0], MOTOR_C[1], MOTOR_Z0), App.Rotation())))
