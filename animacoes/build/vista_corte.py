"""Vista em corte do manche direito: metade R12 (lado do polegar) vista pelo plano de corte, com todas as peças no
lugar. Gera animacoes/corte_manche.png (lateral), corte_manche_34.png e corte_manche_giro.gif."""
import json, math
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
A = "/home/will/workspace/anakin_v5/animacoes"
ler = lambda n: pv.read(f"{M}/{n}.stl")
rt = json.load(open(f"{M}/info_rt.json"))
PIV = np.array(rt["piv"], float)

LATAO, PRETO, CINZA = "#c9a227", "#1b1b1d", "#b8bcc2"
PECAS = [  # (malha, cor, opacidade)
    ("R12", "#45474c", 1.0), ("R13", "#8a8d92", 0.35), ("R33", "#9aa0a6", 1.0),
    ("rs_quadro", "#2a2a2d", 1.0), ("rs_sensorX", "#55585e", 1.0), ("rs_sensorY", "#55585e", 1.0),
    ("rs_clique", "#55585e", 1.0), ("rs_haste", PRETO, 1.0),
    ("botao_X", LATAO, 1.0), ("botao_A", LATAO, 1.0), ("botao_B", LATAO, 1.0),
    ("R17", "#d23b3b", 1.0), ("eixo_R17", CINZA, 1.0), ("ima", "#dfe3e8", 1.0), ("ss49e", PRETO, 1.0),
    ("ss49e_VCC", "#e04040", 1.0), ("ss49e_GND", "#9aa0a6", 1.0), ("ss49e_OUT", "#22dd55", 1.0),
    ("R18", "#f2b705", 1.0), ("eixo_R18", CINZA, 1.0), ("micro_corpo", PRETO, 1.0), ("micro_pino", "#d62828", 1.0),
    ("micro_COM", "#9aa0a6", 1.0), ("micro_NF", "#c9a227", 1.0), ("micro_NA", "#22dd55", 1.0),
    ("motor_corpo", "#c8ccd2", 1.0), ("motor_eixo", "#e8e8e8", 1.0), ("motor_peso", "#b07d2b", 1.0),
    ("motor_mais", "#e04040", 1.0), ("motor_menos", "#22dd55", 1.0),
    ("ads_placa", "#5b2a86", 1.0), ("ads_chip", "#111111", 1.0), ("mcp_placa", "#2b3a8f", 1.0), ("mcp_chip", "#111111", 1.0),
]
MALHAS = {n: ler(n) for n, _, _ in PECAS}


def mola_torcao():
    t = rt["torcao"]
    rm, n, w = (t["De"] - t["fio"]) / 2, t["espiras"], (t["espiras"] + 1) * t["fio"]
    k = np.linspace(0, 1, 400)
    th = 2 * math.pi * n * k + math.radians(t["perna2"][0])
    m = pv.Spline(np.c_[-w / 2 + w * k, PIV[1] + rm * np.cos(th), PIV[2] + rm * np.sin(th)], 800).tube(radius=t["fio"] / 2)
    for x, (a, L) in ((-w / 2, t["perna1"]), (w / 2, t["perna2"])):
        a = math.radians(a)
        m = m.merge(pv.Line([x, PIV[1] + rm * math.cos(a), PIV[2] + rm * math.sin(a)],
                            [x, PIV[1] + L * math.cos(a), PIV[2] + L * math.sin(a)]).tube(radius=t["fio"] / 2))
    return m


def centro(*nomes):
    return np.mean([MALHAS[n].center for n in nomes], axis=0)


ROTULOS = [
    (centro("rs_quadro", "rs_haste"), "analógico RS + clique R3"),
    (centro("botao_X"), "botão X (painel)"),
    (centro("botao_B"), "botão B (cilindro do polegar)"),
    (centro("botao_A"), "botão A (dedo médio)"),
    (centro("R18"), "RB: gatilho da frente"),
    (centro("micro_corpo"), "micro de mouse (RB)"),
    (centro("R17"), "RT: gatilho analógico"),
    (PIV, "mola de torção no eixo"),
    (centro("ss49e"), "SS49E + ímã"),
    (centro("motor_corpo", "motor_peso"), "motor 130 (vibração)"),
    (centro("mcp_placa"), "MCP23017"),
    (centro("ads_placa"), "ADS1115"),
]


def cena(az, el, w=1100, h=1300, rotulos=True, titulo=None):
    p = pv.Plotter(off_screen=True, window_size=(w, h))
    p.set_background("white")
    for n, cor, op in PECAS:
        p.add_mesh(MALHAS[n], color=cor, opacity=op, specular=0.25, smooth_shading=n.startswith("R1"))
    p.add_mesh(mola_torcao(), color="#dfe3e8", specular=0.7)
    if rotulos:
        p.add_point_labels([r[0] for r in ROTULOS], [r[1] for r in ROTULOS], font_size=17, text_color="black",
                           point_color="#22dd55", point_size=9, render_points_as_spheres=True, shape_opacity=0.82,
                           always_visible=True)
    p.add_text(titulo or "Manche direito em corte (metade do lado do polegar)", position="upper_left", font_size=15,
               color="black")
    f = np.array([0.0, 8.0, 64.0])
    d = np.array([math.cos(math.radians(el)) * math.cos(math.radians(az)),
                  math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))])
    p.camera.position = tuple(f + d * 400)
    p.camera.focal_point = tuple(f)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 80
    img = p.screenshot(return_img=True)
    p.close()
    return img


imageio.imwrite(f"{A}/corte_manche.png", cena(0, 5))
imageio.imwrite(f"{A}/corte_manche_34.png", cena(-35, 20))
quadros = [cena(-10 - 30 * math.sin(2 * math.pi * i / 48), 12, 660, 780, rotulos=False, titulo="Manche direito em corte")
           for i in range(48)]
imageio.mimsave(f"{A}/corte_manche_giro.gif", quadros, duration=0.08, loop=0)
print("ok")
