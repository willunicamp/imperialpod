"""v6 - protótipo só da FORMA EXTERNA do manche direito (para aprovar antes do miolo).
Referencial do manche (o mesmo da v5): x = para fora (lado do mindinho), -x = lado do polegar, y = frente, z = cima.
Corpo da v2 (seção octogonal, ranhuras, colar embaixo); cabeça compacta com painel quadrado virado para trás;
toco octogonal do polegar com o botão A; botãozinho RB na frente do cabo; um gatilho só (RT).
FreeCADCmd -c "exec(open('/home/will/workspace/anakin_v6/freecad/proto_v6.py').read())"
"""
import math, os
import FreeCAD as App
import Part, MeshPart

V = App.Vector
OUT = "/home/will/workspace/anakin_v6/capturas/tmp/proto"
os.makedirs(OUT, exist_ok=True)

# proporções tiradas da imagem de referência (escala: cabo de 33 mm de largura, como na v2)
# corpo: (z, centro y, meia largura x, meia profundidade y, chanfro 45°)
CORPO = [(0, 0.0, 16.5, 18.5, 6.5), (20, 0.0, 16.5, 18.5, 7.0), (71, 0.0, 16.5, 18.5, 7.0), (80, -0.5, 14.5, 16.5, 6.0),
         (96, -1.5, 14.5, 15.5, 6.0), (110, -1.0, 19.0, 15.5, 6.0)]
COLAR = dict(z=(0.0, 11.0), folga=1.5)                # anel do colar embaixo
RANHURAS = dict(z0=17.0, passo=5.8, n=9, altura=3.0, prof=2.0)
CINTA = dict(z=(70.0, 79.0), folga=1.2)              # cinta no topo das ranhuras (com o bloquinho do RB na frente)
# estilo da cabeça (imagem "manche imperial"): recorte de painel nas laterais, emblema, aletas na frente
RECORTE = dict(recuo=12.5, larg=0.9, prof=0.7)   # recuo maior que o raio do arredondamento (fica na face plana)
EMBLEMA = dict(c=(18.0, 140.0), r=(9.0, 7.6, 3.0), raios=6, prof=0.8)   # emblema genérico (anel com raios)
ALETAS = dict(n=5, passo=4.2, altura=2.0, prof=1.6, x=17.0)
PARAF_PAINEL = dict(recuo=5.5, r=1.8, prof=0.8)
LEDS_PAINEL = dict(r=1.3, dx=17.0, dv=9.0)
# cabeça: perfil lateral (y, z) extrudado em x (meia largura), arredondado
CAB_LARG = 28.5
CAB_PERFIL = [(-13.0, 106.0), (14.0, 104.0), (46.0, 108.0), (54.0, 132.0), (42.0, 160.0), (12.0, 174.0), (-9.0, 170.0)]
CAB_CHANFRO = 3.5
PAINEL = dict(a=(-13.0, 106.0), b=(-9.0, 170.0), borda=3.0, raio=10.0, rebaixo=1.5)   # face do painel: de a até b
TOCO = dict(base=(-15.0, 0.0, 78.0), dir=(-0.45, -0.08, 0.89), L=30.0, meia=10.0, ch=3.5)
BOTAO_RB = dict(z=74.5, x=-7.5, r=5.5, saida=6.0, bloco=(-14.0, 5.0))   # RB na ponta do dedo médio (lado do polegar)
GATILHO = [(30, 106), (40, 106), (46, 101), (47, 94), (45, 86), (41, 82), (38, 83), (39, 88), (38, 95), (33, 101)]
GAT_LARG = 11.0


def octogono(z, yc, a, b, k):
    p = [(a - k, b), (a, b - k), (a, -b + k), (a - k, -b), (-a + k, -b), (-a, -b + k), (-a, b - k), (-a + k, b)]
    pts = [V(x, yc + y, z) for x, y in p]
    return Part.makePolygon(pts + [pts[0]])


def prisma_oct(z0, z1, yc, a, b, k):
    return Part.Face(octogono(z0, yc, a, b, k)).extrude(V(0, 0, z1 - z0))


def corpo():
    c = Part.makeLoft([octogono(*s) for s in CORPO], True, True)
    z0, z1 = COLAR["z"]
    s = CORPO[0]
    c = c.fuse(prisma_oct(z0, z1, s[1], s[2] + COLAR["folga"], s[3] + COLAR["folga"], s[4] + 0.5))
    ci = CINTA
    c = c.fuse(prisma_oct(ci["z"][0], ci["z"][1], 0.0, 16.5 + ci["folga"], 18.5 + ci["folga"], 7.0 + 0.4))
    c = c.cut(Part.makeBox(80, 80, 0.8, V(-40, -40, 5.0)).cut(prisma_oct(4, 7, 0.0, 17.2, 19.2, 6.8)))   # friso no colar
    r = RANHURAS
    for i in range(r["n"]):
        z = r["z0"] + i * r["passo"]
        anel = Part.makeBox(80, 80, r["altura"], V(-40, -40, z)).cut(
            prisma_oct(z - 1, z + r["altura"] + 1, 0.0, 16.5 - r["prof"], 18.5 - r["prof"], 7.0 - 0.5))
        c = c.cut(anel)
    return c


def _plano_painel():
    (ya, za), (yb, zb) = PAINEL["a"], PAINEL["b"]
    u = V(0, yb - ya, zb - za); L = u.Length; u.normalize()
    n = V(0, -u.z, u.y)                       # normal para trás/cima
    return V(0, (ya + yb) / 2, (za + zb) / 2), u, n, L


def cabeca():
    pts = [V(-CAB_LARG, y, z) for y, z in CAB_PERFIL]
    h = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(2 * CAB_LARG, 0, 0))
    for raio in (11.0, 10.0, 9.0, 8.0, 7.0, 6.0, 5.0):
        try:
            h = h.makeFillet(raio, h.Edges)
            print("cabeça arredondada com raio", raio)
            break
        except Exception as e:
            print("arredondamento", raio, "falhou")
    c, u, n, L = _plano_painel()                # rebaixo da placa do painel (quadrado de cantos redondos)
    p = PAINEL
    w, hh = CAB_LARG - p["borda"], L / 2 - p["borda"]
    r = p["raio"]
    placa = Part.makeBox(2 * (w - r), 2 * hh, 5, V(-(w - r), -hh, 0)).fuse(Part.makeBox(2 * w, 2 * (hh - r), 5, V(-w, -(hh - r), 0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            placa = placa.fuse(Part.makeCylinder(r, 5, V(sx * (w - r), sy * (hh - r), 0)))
    rot = App.Rotation(V(1, 0, 0), u, n, "ZXY")
    placa.Placement = App.Placement(c - n * p["rebaixo"], rot)
    placa_painel = h.common(placa)
    h = h.cut(placa)
    # recorte de painel e emblema nas duas laterais (faces planas em x = +-CAB_LARG)
    perfil = Part.Face(Part.makePolygon([V(0, y, z) for y, z in CAB_PERFIL] + [V(0, *CAB_PERFIL[0])]))
    rc = RECORTE
    try:
        f1 = perfil.makeOffset2D(-rc["recuo"], join=2)
        f2 = perfil.makeOffset2D(-rc["recuo"] - rc["larg"], join=2)
        anel = f1.cut(f2)
        for sx in (-1, 1):
            x0 = CAB_LARG - rc["prof"] if sx > 0 else -CAB_LARG - 5
            t = anel.extrude(V(rc["prof"] + 5, 0, 0)); t.translate(V(x0, 0, 0))
            h = h.cut(t)
    except Exception as e:
        print("recorte falhou:", e)
    em = EMBLEMA
    (ye, ze), (r0, r1, r2) = em["c"], em["r"]
    emb = Part.makeCylinder(r0, 1, V(0, ye, ze), V(1, 0, 0)).cut(Part.makeCylinder(r1, 1, V(0, ye, ze), V(1, 0, 0)))
    emb = emb.fuse(Part.makeCylinder(r2, 1, V(0, ye, ze), V(1, 0, 0)).cut(Part.makeCylinder(r2 - 1.0, 1, V(0, ye, ze), V(1, 0, 0))))
    for i in range(em["raios"]):                       # raios entre o círculo de dentro e o anel
        a_ = 2 * math.pi * i / em["raios"] + math.pi / 2
        raio = Part.makeBox(1, r1 - r2 + 0.4, 1.6, V(0, -0.2 + r2, -0.8))
        raio.rotate(V(0, 0, 0), V(1, 0, 0), math.degrees(a_))
        raio.translate(V(0, ye, ze))
        emb = emb.fuse(raio)
    for sx in (-1, 1):
        t = emb.copy(); t.scale(1.0)
        t.translate(V(CAB_LARG - em["prof"] if sx > 0 else -CAB_LARG - 1 + em["prof"], 0, 0))
        h = h.cut(t)
    # aletas horizontais na frente da cabeça (face de baixo da frente, entre os pontos 2 e 3 do perfil)
    (ya, za), (yb, zb) = CAB_PERFIL[2], CAB_PERFIL[3]
    u = V(0, yb - ya, zb - za); Lf = u.Length; u.normalize(); nf = V(0, u.z, -u.y)     # normal para fora (frente)
    if nf.y < 0:
        nf = nf * -1
    al = ALETAS
    for i in range(al["n"]):
        m = V(0, ya, za) + u * (Lf / 2 + (i - (al["n"] - 1) / 2) * al["passo"])
        caixa = Part.makeBox(2 * al["x"], al["altura"], 10, V(-al["x"], -al["altura"] / 2, -al["prof"]))
        caixa.Placement = App.Placement(m, App.Rotation(V(1, 0, 0), u, nf, "ZXY"))
        h = h.cut(caixa)
    # parafusos nos cantos da placa e pontos de LED (decorativos)
    pp = PARAF_PAINEL
    rot_ = rot
    base = c - n * p["rebaixo"] + n * p["rebaixo"]       # face de cima da placa
    enfeites = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = base + rot_.multVec(V(sx * (w - pp["recuo"]), sy * (hh - pp["recuo"]), 0))
            enfeites.append(("paraf", Part.makeCylinder(pp["r"], 0.9, q - n * 0.6, n)))
            placa_painel = placa_painel.cut(Part.makeCylinder(pp["r"] + 0.4, pp["prof"], q - n * pp["prof"] + n * 0.01, n))
    le = LEDS_PAINEL
    for sx in (-1, 1):
        q = base + rot_.multVec(V(sx * le["dx"], hh - le["dv"], 0))
        enfeites.append(("led", Part.makeCylinder(le["r"], 0.8, q - n * 0.6, n)))
        placa_painel = placa_painel.cut(Part.makeCylinder(le["r"] + 0.3, 0.8, q - n * 0.8 + n * 0.01, n))
    salvar("placa_painel", placa_painel)
    import functools
    salvar("parafusos_painel", functools.reduce(lambda a_, b_: a_.fuse(b_), [e for k, e in enfeites if k == "paraf"]))
    salvar("leds_painel", functools.reduce(lambda a_, b_: a_.fuse(b_), [e for k, e in enfeites if k == "led"]))
    return h, (c - n * p["rebaixo"], rot, w, hh)


def toco():
    t = TOCO
    d = V(*t["dir"]); d.normalize()
    b = V(*t["base"])
    s = Part.Face(octogono(0, 0, t["meia"], t["meia"], t["ch"])).extrude(V(0, 0, t["L"] + 14))
    s.Placement = App.Placement(b - d * 14, App.Rotation(V(0, 0, 1), d))
    tampa = Part.makeCylinder(6.0, 4.0, b + d * t["L"], d).fuse(Part.makeCylinder(7.5, 1.5, b + d * t["L"], d))
    return s, tampa


def gatilho():
    pts = [V(-GAT_LARG / 2, y, z) for y, z in GATILHO]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(GAT_LARG, 0, 0))


def salvar(nome, sh):
    MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.08, AngularDeflection=0.25).write(f"{OUT}/{nome}.stl")


c = corpo()
h, (pc, prot, w, hh) = cabeca()
t, tampa = toco()
casca = c.fuse(h).fuse(t)
# botões do painel (visuais): analógico em cima, B (vermelho) e X (azul) embaixo
loc = lambda x, v, s=0.0: pc + prot.multVec(V(x, v, s))
nrm = prot.multVec(V(0, 0, 1))
salvar("casca", casca)
salvar("gatilho", gatilho())
salvar("toco_botao", tampa)
salvar("rs_base", Part.makeCylinder(11.0, 3.0, loc(0.0, hh - 14.0), nrm))
salvar("rs_haste", Part.makeCylinder(3.0, 6.0, loc(0.0, hh - 14.0, 2.5), nrm).fuse(Part.makeCylinder(8.0, 3.5, loc(0.0, hh - 14.0, 7.5), nrm)))
for nome, x in (("botao_B", -12.5), ("botao_X", 12.5)):
    salvar(nome, Part.makeCylinder(5.5, 2.8, loc(x, -hh + 11.5), nrm).fuse(Part.makeCylinder(7.5, 0.8, loc(x, -hh + 11.5), nrm)))
fy = 18.5                                          # botão RB num bloquinho na frente do cabo
rb = BOTAO_RB
bx0, bx1 = rb["bloco"]
bloco = Part.makeBox(bx1 - bx0, rb["saida"] + 2, CINTA["z"][1] - CINTA["z"][0] + 4, V(bx0, fy - 2, CINTA["z"][0] - 2))
try:
    bloco = bloco.makeFillet(1.2, bloco.Edges)
except Exception:
    pass
casca = casca.fuse(bloco)
salvar("casca", casca)
salvar("botao_RB", Part.makeCylinder(rb["r"], 2.0, V(rb["x"], fy + rb["saida"], rb["z"]), V(0, 1, 0)).fuse(Part.makeCylinder(rb["r"] + 1.5, 0.6, V(rb["x"], fy + rb["saida"], rb["z"]), V(0, 1, 0))))
salvar("pe", Part.makeCylinder(13.0, 14.0, V(0, 0, -14.0)))
print("ok casca válida", casca.isValid(), "sólidos", len(casca.Solids), "cabeça x", 2 * CAB_LARG, "painel", round(2 * w, 1), "x", round(2 * hh, 1))
