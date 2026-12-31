"""Animação do gatilho analógico (RT): a lâmina R17 gira no eixo M3, o ímã das costas se aproxima do SS49E,
a mola comprime; à direita, o ADS1115 com A2 em verde e a tensão lida. Gera animacoes/rt_gatilho_analogico.gif."""
import json, math, os
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
SAIDA = "/home/will/workspace/anakin_v5/animacoes/rt_gatilho_analogico.gif"
info = json.load(open(f"{M}/info_rt.json"))
PIV = np.array(info["piv"], float)
FIM = info["fim"]
VERDE, CINZA_GND, VERMELHO_5V = "#22dd55", "#9aa0a6", "#e04040"
ler = lambda n: pv.read(f"{M}/{n}.stl")
casca, r17, r18, eixo = ler("R12"), ler("R17"), ler("R18"), ler("eixo_R17")
ima, sensor = ler("ima"), ler("ss49e")
p_vcc, p_gnd, p_out = ler("ss49e_VCC"), ler("ss49e_GND"), ler("ss49e_OUT")
placa, chip = ler("ads_placa"), ler("ads_chip")
ads = info["ads"]
I, S = info["ima"], info["sensor"]


def rot_x(p, ang):
    """Gira o ponto p em torno do eixo x que passa por PIV (graus, mão direita)."""
    a = math.radians(ang)
    y, z = p[1] - PIV[1], p[2] - PIV[2]
    return np.array([p[0], PIV[1] + y * math.cos(a) - z * math.sin(a), PIV[2] + y * math.sin(a) + z * math.cos(a)])


def tensao(ang):
    """SS49E: 2,5 V sem campo, 14 mV/mT, satura em 0,86–4,21 V. Campo no eixo de um ímã Ø4 x 2 (Br ~1,2 T)."""
    face = rot_x(np.array([I["x"], I["y_face"], I["z"]]), ang)
    elem = np.array([S["x"], S["elem"], S["z"]])                  # elemento sensor ~0,5 mm atrás da face
    d = float(np.linalg.norm(face - elem))
    R, L, Br = I["r"], I["L"], 1200.0                              # mT
    B = Br / 2 * ((L + d) / math.hypot(R, L + d) - d / math.hypot(R, d))
    return min(4.21, max(0.86, 2.5 + 0.014 * B)), d


def mola(ang):
    """Mola de torção no eixo: bobina em x e duas pernas; a perna 1 gira com a lâmina, a perna 2 fica no batente."""
    t = info["torcao"]
    rm = (t["De"] - t["fio"]) / 2
    n = t["espiras"]
    w = (n + 1) * t["fio"]
    k = np.linspace(0, 1, 400)
    th = 2 * math.pi * n * k
    a1 = math.radians(t["perna1"][0] + ang)
    a2 = math.radians(t["perna2"][0])
    th = th + a2
    bob = np.c_[-w / 2 + w * k, PIV[1] + rm * np.cos(th), PIV[2] + rm * np.sin(th)]
    def perna(x, a, L):
        p0 = np.array([x, PIV[1] + rm * math.cos(a), PIV[2] + rm * math.sin(a)])
        p1 = np.array([x, PIV[1] + L * math.cos(a), PIV[2] + L * math.sin(a)])
        return pv.Line(p0, p1).tube(radius=t["fio"] / 2)
    m = pv.Spline(bob, 800).tube(radius=t["fio"] / 2)
    m = m.merge(perna(-w / 2, a2, t["perna2"][1])).merge(perna(w / 2, a1, t["perna1"][1]))
    return m, t["perna2"][0] + 360 - (t["perna1"][0] + ang)


# fileira ilustrativa de pinos do ADS1115 (A0..A3 numa borda; VDD/GND na outra)
yb = ads["y"][0] - 0.4
zs = np.linspace(ads["z"][0] + 4, ads["z"][1] - 4, 4)
AIN = [np.array([ads["x"][1] - 1.8, yb, zz]) for zz in zs]
VDD = np.array([ads["x"][0] + 1.8, yb, zs[-1]])
GNDp = np.array([ads["x"][0] + 1.8, yb, zs[-2]])


def cena_gatilho(ang, legenda):
    p = pv.Plotter(off_screen=True, window_size=(700, 700))
    p.set_background("white")
    p.add_mesh(casca, color="#3a3b3e", opacity=0.28)
    p.add_mesh(r18, color="#8a8d92", opacity=0.25)
    p.add_mesh(r17.rotate_x(ang, point=PIV, inplace=False), color="#d23b3b", opacity=0.55, specular=0.3)
    p.add_mesh(ima.rotate_x(ang, point=PIV, inplace=False), color="#c0c4ca", specular=0.6)
    p.add_mesh(eixo, color="#b8bcc2")
    m, Lm = mola(ang)
    p.add_mesh(m, color="#d0d4da", specular=0.6)
    p.add_mesh(sensor, color="#1b1b1d")
    p.add_mesh(p_vcc, color=VERMELHO_5V)
    p.add_mesh(p_gnd, color=CINZA_GND)
    p.add_mesh(p_out, color=VERDE)
    topo = S["z"] + 1.5 + 12
    p.add_point_labels([[S["x"] - 1.27, S["y_face"] - 1, topo + 2.0]],
                       ["SS49E · OUT (verde) -> A2"], font_size=18, text_color="black", point_color="white", point_size=1,
                       shape_opacity=0.75, always_visible=True)
    face = rot_x(np.array([I["x"], I["y_face"], I["z"]]), ang)
    p.add_point_labels([face + (0, 4, -4)], ["ímã Ø4 × 2"], font_size=16, text_color="black", point_color="white",
                       point_size=1, shape_opacity=0.75, always_visible=True)
    p.add_text("RT · gatilho de trás (analógico)", position="upper_left", font_size=15, color="black")
    p.add_text(legenda, position="lower_left", font_size=13, color="black")
    p.add_text(f"\n\nmola de torção no eixo: pernas a {Lm:.0f}° (livre 90°)", position="upper_left", font_size=11, color="#444444")
    p.camera.position = (230, -40, 140)
    p.camera.focal_point = (0, 27, 96)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 26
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
    # barra da tensão (0 a 5 V) ao lado da placa
    cz0, h = ads["z"][0] + 2, 24.0
    zt = cz0 + h * volts / 5.0
    p.add_mesh(pv.Box(bounds=(ads["x"][1] + 4, ads["x"][1] + 7, yb - 0.5, yb, cz0, cz0 + h)), color="#dddddd")
    p.add_mesh(pv.Box(bounds=(ads["x"][1] + 4, ads["x"][1] + 7, yb - 0.8, yb - 0.3, cz0, zt)), color=VERDE)
    p.add_text("ADS1115\nem pé nas costas do cabo", position="upper_left", font_size=13, color="black")
    p.add_text(f"A2 = {volts:.2f} V\n(leitura {int(volts / 0.0001875):5d})\nímã a {dist:.1f} mm do sensor",
               position="lower_left", font_size=13, color="#0a7a2a")
    p.add_text("pinos e tensão\nilustrativos", position="lower_right", font_size=9, color="#777777")
    cz = (ads["z"][0] + ads["z"][1]) / 2
    p.camera.position = (3, -200, cz - 2)
    p.camera.focal_point = (3, ads["y"][0], cz - 2)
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
    imageio.imwrite("/tmp/claude-1000/s/164410821621/scratchpad/rt_teste.png", quadro(FIM, "teste"))
    raise SystemExit

angs, legs = [], []
for i in range(6):
    angs.append(0.0); legs.append("repouso: a mola de torção no eixo segura o gatilho na trava")
for i in range(1, 17):
    angs.append(FIM * suave(i / 16)); legs.append("apertando: a cauda vai para a frente, o ímã se aproxima do SS49E")
for i in range(6):
    angs.append(FIM); legs.append("fim do curso: a lâmina encosta no batente")
for i in range(1, 9):
    angs.append(FIM * (1 - 0.5 * suave(i / 8))); legs.append("meio curso: a leitura acompanha o dedo")
for i in range(4):
    angs.append(FIM * 0.5); legs.append("meio curso: a leitura acompanha o dedo")
for i in range(1, 13):
    angs.append(FIM * 0.5 * (1 - suave(i / 12))); legs.append("soltando: a mola de torção devolve a lâmina")
for i in range(4):
    angs.append(0.0); legs.append("repouso: a mola de torção no eixo segura o gatilho na trava")

quadros = [quadro(a_, l) for a_, l in zip(angs, legs)]
imageio.mimsave(SAIDA, quadros, duration=0.08, loop=0)
imageio.imwrite(SAIDA.replace(".gif", "_fim.png"), quadros[6 + 16 + 2])
print("ok", len(quadros), "tensões", [round(tensao(a)[0], 2) for a in (0, FIM / 2, FIM)])
