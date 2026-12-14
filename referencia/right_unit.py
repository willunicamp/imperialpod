"""
Controle Pod Racer - Unidade DIREITA (v1)
CAD paramétrico em CadQuery. Unidades em mm.
Eixos: X = lateral (+X = lado de fora, direita), Y = frente (+Y longe do jogador), Z = cima.
Alavanca: eixo de giro paralelo a X em (y=-40, z=34). Para frente = ângulo negativo.
"""
import cadquery as cq
import os, sys, math

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
V = cq.Vector

# ---------------- parâmetros ----------------
W, D, H, H_FRONT, Y_SLOPE = 170, 170, 60, 35, 15   # base
T = 2.4                                             # parede
SPLIT = 12                                          # altura da divisão bandeja/tampa
PIV_Y, PIV_Z = -40, 34                              # eixo da alavanca
HUB_X0, HUB_X1, HUB_R = 30, 60, 18                  # cubo
ARM_X0, ARM_X1 = 30, 52                             # braço
REST, FWD = 10, -50                                 # batentes (graus)
B608_D, B608_W = 22.2, 7.2                          # alojamento rolamento 608
GRIP_D, GRIP_CORE, GRIP_L, GRIP_BORE = 34, 31, 100, 22
HEAD = (12, 130)                                    # centro da cabeça (referencial da alavanca)
SOCK = 22.4                                         # encaixe dos espigões


def cyl(r, h, p, d=(0, 0, 1)):
    return cq.Solid.makeCylinder(r, h, V(*p), V(*d))


def bx(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def L(y, z):  # referencial da alavanca -> mundo
    return (y + PIV_Y, z + PIV_Z)


def rot(shape, ang):
    return shape.rotate(V(0, PIV_Y, PIV_Z), V(1, PIV_Y, PIV_Z), ang)


# =============== BASE ===============
prof = [(-D / 2, 0), (D / 2, 0), (D / 2, H_FRONT), (Y_SLOPE, H), (-D / 2, H)]


def top_z(y):
    return H if y <= Y_SLOPE else H - (y - Y_SLOPE) * (H - H_FRONT) / (D / 2 - Y_SLOPE)


outer = (cq.Workplane("YZ", origin=(-W / 2, 0, 0)).polyline(prof).close().extrude(W)
         .edges("|Z").fillet(10).faces(">Z").edges().chamfer(2.5))
inner = (cq.Workplane("YZ", origin=(-W / 2 + T, 0, 0)).polyline(prof).close()
         .offset2D(-T, "intersection").extrude(W - 2 * T).edges("|Z").fillet(10 - T))
inner_s = inner.val()
body = outer.val().cut(inner_s)

# parafusos de canto (tampa)
corners = [(sx * 76, sy * 76) for sx in (-1, 1) for sy in (-1, 1)]
for (x, y) in corners:
    body = body.fuse(cyl(4, 80, (x, y, SPLIT)).intersect(inner_s))
    body = body.cut(cyl(1.25, 80, (x, y, SPLIT)))

# --- recortes nas paredes ---
body = body.cut(cyl(3.6, 20, (45, -D / 2 - 5, PIV_Z), (0, 1, 0)))     # fricção (M6)
body = body.cut(bx(-63, -47, -D / 2 - 5, -D / 2 + 5, 4, 16))          # saída USB
body = body.cut(cyl(2, 20, (-30, -D / 2 - 5, 24), (0, 1, 0)))         # furo do reset
body = body.cut(bx(-W / 2 - 5, -W / 2 + 5, -28.3, -11.7, 24, 40.6))   # keystone RJ45 (14.6 x 16.6)

# --- divisão ---
tray = body.intersect(bx(-200, 200, -200, 200, -1, SPLIT))
cover = body.intersect(bx(-200, 200, -200, 200, SPLIT, 200))

# =============== ALAVANCA (cubo + braço + cabeça) ===============
def lever_solid():
    hub = cyl(HUB_R, HUB_X1 - HUB_X0, (HUB_X0, *L(0, 0)), (1, 0, 0))
    arm_pts = [(-11, 0), (11, 0), (14, 80), (27, 120), (0, 128), (-9, 95)]
    arm = (cq.Workplane("YZ", origin=(ARM_X0, 0, 0))
           .polyline([L(*p) for p in arm_pts]).close().extrude(ARM_X1 - ARM_X0).val())
    head = cyl(20, ARM_X1 - ARM_X0, (ARM_X0, *L(*HEAD)), (1, 0, 0))
    ear = (cq.Workplane("YZ", origin=(30, 0, 0)).polyline(
        [L(-5, -5), L(5, 5), L(20.5, -13.5), L(13.5, -20.5)]).close().extrude(6).val())
    ear = ear.fuse(cyl(5, 6, (30, *L(17, -17)), (1, 0, 0)))
    s = hub.fuse(arm).fuse(head).fuse(ear)
    s = s.cut(cyl(4.15, 100, (0, *L(0, 0)), (1, 0, 0)))                  # furo M8
    s = s.cut(cyl(1.8, 20, (28, *L(17, -17)), (1, 0, 0)))                 # gancho da mola
    s = s.cut(cyl(SOCK / 2, 16, (ARM_X0 - 1, *L(*HEAD)), (1, 0, 0)))     # encaixe manopla
    s = s.cut(cyl(4, 30, (42, *L(HEAD[0] + 2, HEAD[1] - 2)), (0, -1, 0)))  # passagem do cabo
    s = s.cut(cyl(1.3, 25, (35, *L(HEAD[0], HEAD[1] + 22)), (0, 0, -1)))   # parafuso M3 trava
    for zc, yc in [(30, -7), (60, -6.5), (92, -5)]:                      # fendas p/ abraçadeira
        s = s.cut(bx(0, 100, L(yc - 1.5, 0)[0], L(yc + 1.5, 0)[0], L(0, zc - 2)[1], L(0, zc + 2)[1]))
    return s


lever = lever_solid()

# fenda na tampa calculada pelo curso real
ys = []
slab = bx(-200, 200, -200, 200, 51, 61)
for a in range(FWD, REST + 1, 5):
    bb = rot(lever, a).intersect(slab).BoundingBox()
    if bb.ylen > 0:
        ys += [bb.ymin, bb.ymax]
SLOT_Y0, SLOT_Y1 = min(ys) - 0.6, max(ys) + 0.6
SX0, SX1 = ARM_X0 - 1.5, ARM_X1 + 1.5
cover = cover.fuse(bx(SX0 - 3, SX1 + 3, SLOT_Y0 - 3, SLOT_Y1 + 3, H - T - 3, H - 0.5).intersect(inner_s.fuse(bx(-200, 200, -200, 200, H - T, H))))
cover = cover.cut(bx(SX0, SX1, SLOT_Y0, SLOT_Y1, 40, 80))

# --- tampa: furos e detalhes ---
STICK = (-42, -22)
cover = cover.cut(cyl(13, 20, (*STICK, H - 10)))                      # analógico R
for dx in (-15, 15):
    for dy in (-15, 15):
        p = (STICK[0] + dx, STICK[1] + dy)
        cover = cover.fuse(cyl(3, 6, (*p, H - T - 6)))
        cover = cover.cut(cyl(1.1, 7, (*p, H - T - 6.5)))
MENU = (-62, -64)
cover = cover.cut(cyl(6.1, 20, (*MENU, H - 10)))                       # botão Menu 12mm
# frisos de painel
for y in (-70, 5):
    cover = cover.cut(bx(-W / 2 + 6, -5, y, y + 1, H - 0.6, H + 1))
cover = cover.cut(bx(-6, -5, -70, 6, H - 0.6, H + 1))
# rebites
for x in range(-75, 80, 15):
    for y in (-78,):
        cover = cover.fuse(cq.Solid.makeSphere(1.6, V(x, y, H), angleDegrees1=0))
for x in (-75, -60, -45, -30, -15):
    cover = cover.fuse(cq.Solid.makeSphere(1.6, V(x, 10, H), angleDegrees1=0))
# grelha de ventilação na rampa (decorativa, rasa)
ang = math.atan2(H - H_FRONT, D / 2 - Y_SLOPE)
for i in range(6):
    x = -62 + i * 9
    g = bx(x, x + 4, -18, 18, -0.8, 6).rotate(V(0, 0, 0), V(1, 0, 0), -math.degrees(ang))
    cover = cover.cut(g.translate(V(0, 50, top_z(50))))

# --- bandeja: piso, fixações, suportes ---
for (x, y) in corners:
    tray = tray.fuse(cyl(4, SPLIT - T, (x, y, T)).intersect(inner_s))
    tray = tray.cut(cyl(1.7, 30, (x, y, -1)))
    tray = tray.cut(cyl(3.2, 3, (x, y, -0.01)))
# lábio de alinhamento
lip_o = (cq.Workplane("YZ", origin=(-W / 2 + T + 0.25, 0, 0)).polyline(prof).close()
         .offset2D(-T - 0.25, "intersection").extrude(W - 2 * T - 0.5).edges("|Z").fillet(7.3).val())
lip_i = (cq.Workplane("YZ", origin=(-W / 2 + T + 1.45, 0, 0)).polyline(prof).close()
         .offset2D(-T - 1.45, "intersection").extrude(W - 2 * T - 2.9).edges("|Z").fillet(6.1).val())
lip = lip_o.cut(lip_i).intersect(bx(-200, 200, -200, 200, SPLIT, SPLIT + 3))
for (x, y) in corners:
    lip = lip.cut(cyl(5, 10, (x, y, SPLIT - 1)))
tray = tray.fuse(lip)
# furos dos mancais (2 por mancal), bloco de fricção, suporte do sensor
for x in (24.5, 65.5):
    for y in (-65, -15):
        tray = tray.cut(cyl(1.7, 10, (x, y, -1))).cut(cyl(3.2, 1.8, (x, y, -0.01)))
for x in (33, 57):
    tray = tray.cut(cyl(1.7, 10, (x, -73, -1))).cut(cyl(3.2, 1.8, (x, -73, -0.01)))
tray = tray.cut(cyl(1.7, 10, (-8, -40, -1))).cut(cyl(3.2, 1.8, (-8, -40, -0.01)))
# poste da mola
tray = tray.fuse(bx(30, 36, 26, 34, T, 21)).cut(cyl(1.8, 10, (28, 30, 16), (1, 0, 0)))
# berço do Pro Micro
for x0 in (-65.7, -45.8):
    tray = tray.fuse(bx(x0, x0 + 1.5, -81, -46, T, T + 5))
tray = tray.fuse(bx(-65.7, -44.3, -46, -44.5, T, T + 5))
# rebaixos para pés de borracha
for sx in (-1, 1):
    for sy in (-1, 1):
        tray = tray.cut(cyl(6.2, 1, (sx * 62, sy * 62, -0.01)))

# =============== MANCAIS ===============
def bearing_block(x_outer, sign):
    # sign=+1 -> face externa em x_outer, bloco cresce para dentro (-X)
    x0, x1 = (x_outer - 9, x_outer) if sign > 0 else (x_outer, x_outer + 9)
    s = bx(x0, x1, -60, -20, T, PIV_Z)
    s = s.fuse(cyl(20, 9, (x0, PIV_Y, PIV_Z), (1, 0, 0)).intersect(bx(x0, x1, -60, -20, T, 80)))
    for y0 in (-70, -20):
        s = s.fuse(bx(x0, x1, y0, y0 + 10, T, T + 4))
    for y in (-65, -15):
        s = s.cut(cyl(1.3, 10, ((x0 + x1) / 2, y, T - 1)))
    s = s.cut(cyl(7, 20, (x0 - 1, PIV_Y, PIV_Z), (1, 0, 0)))
    if sign > 0:
        s = s.cut(cyl(B608_D / 2, B608_W + 0.01, (x1 - B608_W, PIV_Y, PIV_Z), (1, 0, 0)))
    else:
        s = s.cut(cyl(B608_D / 2, B608_W + 0.01, (x0 - 0.01, PIV_Y, PIV_Z), (1, 0, 0)))
    return s


bearing_R = bearing_block(70, +1)   # face externa em x=70 (lado da cabeça do parafuso)
bearing_L = bearing_block(20, -1)   # face externa em x=20 (lado do sensor)
spacer = cyl(6, 2.8, (0, 0, 0)).cut(cyl(4.2, 5, (0, 0, -1)))

# =============== FRICÇÃO ===============
fblock = bx(31, 59, -80, -66, T, 44)
fblock = fblock.fuse(bx(31, 59, -66, -60, T, 26.5))
for x0 in (31, 55):
    fblock = fblock.fuse(bx(x0, x0 + 4, -66, -60, 26.5, 42))
fblock = fblock.cut(cyl(3.3, 30, (45, -90, PIV_Z), (0, 1, 0)))
fblock = fblock.cut(bx(39.8, 50.2, -75.2, -69.6, PIV_Z - 5.9, 50))       # porca M6
for x in (33, 57):
    fblock = fblock.cut(cyl(1.3, 12, (x, -73, T - 1)))
fpad = bx(35.4, 54.6, -66, -57.6, 27, 41).cut(cyl(HUB_R + 0.3, 100, (0, PIV_Y, PIV_Z), (1, 0, 0)))
knob = cyl(14, 14, (0, 0, 0))
for i in range(16):
    a = i * 2 * math.pi / 16
    knob = knob.cut(cyl(1.6, 16, (14.4 * math.cos(a), 14.4 * math.sin(a), 3)))
knob = knob.cut(cq.Workplane("XY").polygon(6, 10.2 / math.cos(math.pi / 6)).extrude(5).val().translate(V(0, 0, 9.01)))
knob = knob.cut(cyl(3.3, 20, (0, 0, -1)))

# =============== SENSOR ===============
mag_cap = cyl(8, 10, (0, 0, 0)).cut(cyl(3.45, 6.9, (0, 0, 3.11))).cut(cyl(3.075, 2.6, (0, 0, -0.01)))
sbr = bx(-5, -2, -56, -24, 14, 54)
sbr = sbr.fuse(bx(-16, -2, -56, -24, T, T + 3))
for y0 in (-56, -27):
    sbr = sbr.fuse(cq.Workplane("XZ", origin=(0, y0 + 3, 0)).polyline(
        [(-14, T + 3), (-5, T + 3), (-5, 30)]).close().extrude(3).val())
sbr = sbr.cut(bx(-12.5, -3.5, -41.7, -38.3, -1, 20))                        # rasgo de ajuste (M3)
for y in (PIV_Y - 9, PIV_Y + 9):
    sbr = sbr.cut(bx(-10, 5, y - 1.1, y + 1.1, PIV_Z - 8, PIV_Z + 8))       # rasgos M2 p/ placa
sbr = sbr.cut(bx(-2.6, -1, PIV_Y - 0.4, PIV_Y + 0.4, 50, 60))               # marca do centro
sbr = sbr.cut(bx(-2.6, -1, -60, -20, PIV_Z - 0.4, PIV_Z + 0.4).intersect(bx(-9, 9, -60, -50, 0, 99)))

# =============== MANOPLA (referencial local: eixo X, face da caixa em x=0) ===============
grip = cyl(GRIP_CORE / 2, GRIP_L, (0, 0, 0), (1, 0, 0))
for x0 in (0, GRIP_L - 4):
    grip = grip.fuse(cyl(GRIP_D / 2 + 1, 4, (x0, 0, 0), (1, 0, 0)))
x = 8
while x + 5 < GRIP_L - 6:
    grip = grip.fuse(cyl(GRIP_D / 2, 5, (x, 0, 0), (1, 0, 0)))
    x += 9
for x0, ln in ((-12, 12), (GRIP_L, 16)):
    grip = grip.fuse(cyl(11, ln, (x0, 0, 0), (1, 0, 0)))
grip = grip.cut(cyl(GRIP_BORE / 2, GRIP_L, (0, 0, 0), (1, 0, 0)))
grip = grip.cut(cyl(7.5, GRIP_L + 40, (-20, 0, 0), (1, 0, 0)))
grip = grip.cut(cyl(1.3, 30, (-6, 0, -15)))
grip = grip.cut(cyl(1.3, 30, (GRIP_L + 5, 0, -15)))

# =============== CAIXA DO POLEGAR (A B X Y) ===============
BX0, BX1, BY, BZ0, BZ1 = -44, 0, 23, -32, 28
tbox_o = cq.Workplane("XY").box(BX1 - BX0, 2 * BY, BZ1 - BZ0, centered=False).translate((BX0, -BY, BZ0)).edges().fillet(6).val()
tbox_i = (cq.Workplane("XY").box(BX1 - BX0 - 2 * T, 2 * BY - 2 * T, BZ1 - BZ0 - T + 10, centered=False)
          .translate((BX0 + T, -BY + T, BZ0 - 10)).edges("|Z").fillet(3.6).val())
tbox = tbox_o.cut(tbox_i)
tbox = tbox.fuse(cyl(14, 12, (-12, 0, 0), (1, 0, 0)).intersect(tbox_o))
tbox = tbox.cut(cyl(SOCK / 2, 13, (-12, 0, 0), (1, 0, 0)))
tbox = tbox.cut(cyl(1.3, 20, (-6, 0, -20)))
ABXY = {"Y": (-22, 13), "A": (-22, -13), "X": (-35, 0), "B": (-9, 0)}
for k, (x, y) in ABXY.items():
    tbox = tbox.cut(cyl(5.25, 10, (x, y, BZ1 - 5)))
for (x, y) in ((-8, 16), (-36, -16)):
    tbox = tbox.fuse(cyl(3, BZ1 - T - 17.4, (x, y, 17.4)))
    tbox = tbox.cut(cyl(1.1, 7, (x, y, 17.0)))
tbox = tbox.cut(cyl(4.2, 10, (-22, -BY - 2, 10), (0, 1, 0)))               # botão boost (traseira)
tbox = tbox.cut(bx(-5, 5, 2.8, 15.2, -29.2, -14.8))                         # janela do gatilho RB
for y in (-BY + T, BY - T - 7):
    tbox = tbox.fuse(bx(-25.5, -18.5, y, y + 7, BZ0, BZ0 + 10))
    tbox = tbox.cut(cyl(1.25, 12, (-22, y + 3.5, BZ0 - 1)))
tlid = (cq.Workplane("XY").box(BX1 - BX0 - 2 * T - 0.5, 2 * BY - 2 * T - 0.5, T, centered=False)
        .translate((BX0 + T + 0.25, -BY + T + 0.25, BZ0)).edges("|Z").fillet(3.3).val())
for y in (-BY + T + 3.5, BY - T - 3.5):
    tlid = tlid.cut(cyl(1.7, 5, (-22, y, BZ0 - 1)))
plunger = bx(0, 12, 0, 11.6, 0, 13.6).fuse(bx(0, 1.5, -2, 13.6, -2, 15.6))
plunger = cq.Workplane().add(plunger).edges(">X").fillet(2).val()


def cap(letter):
    c = cyl(4.95, 7.2, (0, 0, 0)).fuse(cyl(6.2, 1.2, (0, 0, 0)))
    c = c.cut(cyl(1.85, 2.5, (0, 0, -0.01)))
    try:
        t = cq.Workplane("XY").workplane(offset=7.2 - 0.6).text(letter, 6, 0.61, combine=False, halign="center", valign="center").val()
        c = c.cut(t)
    except Exception as e:
        print("texto falhou", e)
    return c


caps = {k: cap(k) for k in ABXY}

# =============== EXPORTAÇÃO ===============
parts = {
    "R01_base_bandeja": tray,
    "R02_base_tampa": cover,
    "R03_alavanca_braco": lever,
    "R04_mancal_externo": bearing_R,
    "R05_mancal_interno": bearing_L,
    "R06_espacador_x2": spacer,
    "R07_tampa_do_ima": mag_cap,
    "R08_suporte_sensor": sbr,
    "R09_bloco_friccao": fblock,
    "R10_pastilha_friccao": fpad,
    "R11_knob_friccao": knob,
    "R12_manopla": grip,
    "R13_caixa_polegar": tbox,
    "R14_tampa_caixa": tlid,
    "R15_gatilho_RB": plunger,
}
for k, c in caps.items():
    parts[f"R16_tecla_{k}"] = c

for name, s in parts.items():
    assert s.isValid(), name
    cq.exporters.export(cq.Workplane().add(s), f"{OUT}/{name}.stl", tolerance=0.03, angularTolerance=0.15)
    print(name, "ok", [round(v, 1) for v in (s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen)])

# --- montagem para preview (alavanca em repouso) ---
def to_world(s):
    hy, hz = L(*HEAD)
    return rot(s.translate(V(ARM_X0 - GRIP_L, hy, hz)), REST)


asm = {
    "base_bandeja": tray, "base_tampa": cover,
    "alavanca": rot(lever, REST),
    "mancais": bearing_R.fuse(bearing_L),
    "friccao": fblock.fuse(fpad),
    "knob": knob.rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(45, -D / 2 - 1, PIV_Z)),
    "sensor": sbr.fuse(mag_cap.rotate(V(0, 0, 0), V(0, 1, 0), 90).translate(V(12, PIV_Y, PIV_Z))),
    "manopla": to_world(grip),
    "caixa": to_world(tbox),
    "teclas": to_world(caps["A"].translate(V(*ABXY["A"], BZ1 - T - 1.2)).fuse(caps["B"].translate(V(*ABXY["B"], BZ1 - T - 1.2)))
                       .fuse(caps["X"].translate(V(*ABXY["X"], BZ1 - T - 1.2))).fuse(caps["Y"].translate(V(*ABXY["Y"], BZ1 - T - 1.2)))),
    "gatilho": to_world(plunger.rotate(V(0, 0, 0), V(0, 0, 1), 180).translate(V(6, 14.6, -29))),
}
os.makedirs(f"{OUT}/_asm", exist_ok=True)
for k, s in asm.items():
    cq.exporters.export(cq.Workplane().add(s), f"{OUT}/_asm/{k}.stl", tolerance=0.2, angularTolerance=0.4)
step = cq.Assembly()
for k, s in asm.items():
    step.add(cq.Workplane().add(s), name=k)
step.save(f"{OUT}/unidade_direita_montagem.step")
print("slot", SLOT_Y0, SLOT_Y1)
