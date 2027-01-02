"""Animação do gatilho analógico (RT) da v6: o gatilho R17 gira no eixo M3, o ímã da cauda se aproxima do SS49E e a
mola de tração (entre a cauda e o parafuso do emblema) estica; à direita, o ADS1115 com A2 em verde e a tensão lida.
Gera animacoes/rt_gatilho_analogico.gif."""
import json, math, os
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v6/animacoes/build/malhas"
SAIDA = "/home/will/workspace/anakin_v6/animacoes/rt_gatilho_analogico.gif"
info = json.load(open(f"{M}/info_rt.json"))
PIV = np.array(info["piv"], float)
FIM = info["fim"]
VERDE, CINZA_GND, VERMELHO_5V = "#22dd55", "#9aa0a6", "#e04040"
ler = lambda n: pv.read(f"{M}/{n}.stl")
casca, r17, eixo, ancora = ler("R12"), ler("R17"), ler("eixo_R17"), ler("ancora")
ima, sensor = ler("ima"), ler("ss49e")
p_vcc, p_gnd, p_out = ler("ss49e_VCC"), ler("ss49e_GND"), ler("ss49e_OUT")
placa, chip = ler("ads_placa"), ler("ads_chip")
ads = info["ads"]
I, S = info["ima"], info["sensor"]
ANC = np.array(info["ancora"], float)


def rot_x(p, ang):
    a = math.radians(ang)
    y, z = p[1] - PIV[1], p[2] - PIV[2]
    return np.array([p[0], PIV[1] + y * math.cos(a) - z * math.sin(a), PIV[2] + y * math.sin(a) + z * math.cos(a)])


def tensao(ang):
    """SS49E: 2,5 V sem campo, 14 mV/mT, satura em 0,86–4,21 V. Campo no eixo de um ímã Ø4 x 2 (Br ~1,2 T)."""
    face = rot_x(np.array([I["x"], I["y_face"], I["z"]]), ang)
    elem = np.array([S["x"], S["elem"], S["z"]])
    d = float(np.linalg.norm(face - elem))
    R, L, Br = I["r"], I["L"], 1200.0
    B = Br / 2 * ((L + d) / math.hypot(R, L + d) - d / math.hypot(R, d))
    return min(4.21, max(0.86, 2.5 + 0.014 * B)), d


def mola(ang, De=5.0, fio=0.45, espiras=14, gancho=2.6):
    """Mola de tração: gancho na cauda (gira com o gatilho) e gancho no parafuso do emblema."""
    g = rot_x(PIV + np.array([0, info["gancho"][0], info["gancho"][1]]), ang)
    d = ANC - g
    Ltot = float(np.linalg.norm(d))
    u = d / Ltot
    v = np.cross(u, [1.0, 0, 0]); v /= np.linalg.norm(v)
    w = np.cross(u, v)
    rm = (De - fio) / 2
    p0, p1 = g + u * gancho, ANC - u * gancho
    k = np.linspace(0, 1, 600)
    th = 2 * math.pi * espiras * k
    bob = p0 + np.outer(k, p1 - p0) + rm * (np.outer(np.cos(th), v) + np.outer(np.sin(th), w))
    m = pv.Spline(bob, 1200).tube(radius=fio / 2)
    for a, b in ((g, p0 + rm * v), (ANC, p1 + rm * v)):
        m = m.merge(pv.Line(a, b).tube(radius=fio / 2))
    return m, Ltot


yb = ads["y"][0] - 0.4
zs = np.linspace(ads["z"][0] + 4, ads["z"][1] - 4, 4)
AIN = [np.array([ads["x"][1] - 1.8, yb, zz]) for zz in zs]
VDD = np.array([ads["x"][0] + 1.8, yb, zs[-1]])
GNDp = np.array([ads["x"][0] + 1.8, yb, zs[-2]])
FOCO = np.array([0.0, PIV[1] - 3, PIV[2] - 2])


def rotulo(p, pos, txt, fs=16):
    p.add_point_labels([pos], [txt], font_size=fs, text_color="black", point_color="white", point_size=1,
                       shape_opacity=0.75, always_visible=True)


def cena_gatilho(ang, legenda):
    p = pv.Plotter(off_screen=True, window_size=(700, 700))
    p.set_background("white")
    p.add_mesh(casca, color="#3a3b3e", opacity=0.25)
    p.add_mesh(r17.rotate_x(ang, point=PIV, inplace=False), color="#d23b3b", opacity=0.6, specular=0.3)
    p.add_mesh(ima.rotate_x(ang, point=PIV, inplace=False), color="#c0c4ca", specular=0.6)
    p.add_mesh(eixo, color="#b8bcc2")
    p.add_mesh(ancora, color="#b8bcc2")
    m, Lm = mola(ang)
    p.add_mesh(m, color="#d0d4da", specular=0.6)
    p.add_mesh(sensor, color="#1b1b1d")
    p.add_mesh(p_vcc, color=VERMELHO_5V)
    p.add_mesh(p_gnd, color=CINZA_GND)
    p.add_mesh(p_out, color=VERDE)
    rotulo(p, [S["x"], S["y_face"] + 2, S["topo"] + 14], "SS49E: OUT (verde) -> A2", 15)
    face = rot_x(np.array([I["x"], I["y_face"], I["z"]]), ang)
    rotulo(p, face + (0, 7, -5), "ímã Ø4 × 2")
    rotulo(p, (ANC + rot_x(PIV + np.array([0, info["gancho"][0], info["gancho"][1]]), ang)) / 2 + np.array([0, -9, 0]), "mola de tração", 15)
    p.add_text("RT · gatilho analógico", position="upper_left", font_size=15, color="black")
    p.add_text(legenda, position="lower_left", font_size=13, color="black")
    p.add_text(f"\n\nmola: {Lm:.1f} mm entre os ganchos", position="upper_left", font_size=11, color="#444444")
    p.camera.position = tuple(FOCO + (230, -30, 25))
    p.camera.focal_point = tuple(FOCO)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 40
    img = p.screenshot(return_img=True)
    p.close()
    return img


def cena_placa(volts, dist):
    p = pv.Plotter(off_screen=True, window_size=(500, 700))
    p.set_background("#f2f3f5")
    p.add_mesh(placa, color="#5b2a86")
    p.add_mesh(chip, color="#111111")
    for k, q in enumerate(AIN):
        p.add_mesh(pv.Sphere(radius=0.9 if k == 2 else 0.6, center=q), color=VERDE if k == 2 else "#c9a227")
    p.add_mesh(pv.Sphere(radius=0.8, center=VDD), color=VERMELHO_5V)
    p.add_mesh(pv.Sphere(radius=0.8, center=GNDp), color=CINZA_GND)
    p.add_point_labels([AIN[2] + (-4.5, 0, 0), VDD + (4.5, 0, 0), GNDp + (4.5, 0, 0)], ["A2", "VDD", "GND"],
                       font_size=20, text_color="black", point_color="white", point_size=1, shape_opacity=0.8,
                       always_visible=True)
    cz0, h = ads["z"][0] + 2, 24.0
    zt = cz0 + h * volts / 5.0
    p.add_mesh(pv.Box(bounds=(ads["x"][1] + 4, ads["x"][1] + 7, yb - 0.5, yb, cz0, cz0 + h)), color="#dddddd")
    p.add_mesh(pv.Box(bounds=(ads["x"][1] + 4, ads["x"][1] + 7, yb - 0.8, yb - 0.3, cz0, zt)), color=VERDE)
    p.add_text("ADS1115\nna cabeça, rente à parede de cima", position="upper_left", font_size=13, color="black")
    p.add_text(f"A2 = {volts:.2f} V\n(leitura {int(volts / 0.0001875):5d})\nímã a {dist:.1f} mm do sensor",
               position="lower_left", font_size=13, color="#0a7a2a")
    p.add_text("pinos e tensão\nilustrativos", position="lower_right", font_size=9, color="#777777")
    cz = (ads["z"][0] + ads["z"][1]) / 2
    cx = (ads["x"][0] + ads["x"][1]) / 2 + 3
    p.camera.position = (cx, -200, cz - 2)
    p.camera.focal_point = (cx, ads["y"][0], cz - 2)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 24
    img = p.screenshot(return_img=True)
    p.close()
    return img


def quadro(ang, legenda):
    v, d = tensao(ang)
    return np.hstack([cena_gatilho(ang, legenda), cena_placa(v, d)])


def suave(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


if os.environ.get("TESTE"):
    imageio.imwrite(os.environ["TESTE"], np.vstack([quadro(0, "repouso"), quadro(FIM, "fim")]))
    raise SystemExit

angs, legs = [], []
R0 = "repouso: a mola de tração puxa a cauda contra a trava"
for i in range(6):
    angs.append(0.0); legs.append(R0)
for i in range(1, 17):
    angs.append(FIM * suave(i / 16)); legs.append("apertando: a cauda vai para a frente e o ímã se aproxima do SS49E")
for i in range(6):
    angs.append(FIM); legs.append("fim do curso: a cauda encosta no apoio do sensor")
for i in range(1, 9):
    angs.append(FIM * (1 - 0.5 * suave(i / 8))); legs.append("meio curso: a leitura acompanha o dedo")
for i in range(4):
    angs.append(FIM * 0.5); legs.append("meio curso: a leitura acompanha o dedo")
for i in range(1, 13):
    angs.append(FIM * 0.5 * (1 - suave(i / 12))); legs.append("soltando: a mola devolve o gatilho")
for i in range(4):
    angs.append(0.0); legs.append(R0)

quadros = [quadro(a_, l) for a_, l in zip(angs, legs)]
imageio.mimsave(SAIDA, quadros, duration=0.08, loop=0)
imageio.imwrite(SAIDA.replace(".gif", "_fim.png"), quadros[6 + 16 + 2])
print("ok", len(quadros), "tensões", [round(tensao(a)[0], 2) for a in (0, FIM / 2, FIM)])
