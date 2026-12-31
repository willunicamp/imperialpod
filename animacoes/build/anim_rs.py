"""Animação do analógico RS + clique R3: inclina em X, em Y, gira e clica. Em verde só o sinal que está mudando
(sensor X -> A0 do ADS1115, sensor Y -> A1, chave R3 -> GPA4 do MCP23017). Gera animacoes/rs_analogico.gif."""
import json, math, os
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
SAIDA = "/home/will/workspace/anakin_v5/animacoes/rs_analogico.gif"
I = json.load(open(f"{M}/info_rs.json"))
mcp = json.load(open(f"{M}/info.json"))["mcp"]
ads = json.load(open(f"{M}/info_rt.json"))["ads"]
VERDE, ESCURO, GND_C, V5 = "#22dd55", "#2a2a2d", "#9aa0a6", "#e04040"
PIV, EX, EY, N = (np.array(I[k], float) for k in ("piv", "ex", "ey", "n"))
INCL = 16.0                                     # graus de inclinação máxima
CLIQUE_MM = 0.8

ler = lambda n: pv.read(f"{M}/{n}.stl")
casca, r13, r33 = ler("R12"), ler("R13"), ler("R33")
quadro_rs, sx, sy, sc, haste = ler("rs_quadro"), ler("rs_sensorX"), ler("rs_sensorY"), ler("rs_clique"), ler("rs_haste")
placa_a, chip_a, placa_m, chip_m = ler("ads_placa"), ler("ads_chip"), ler("mcp_placa"), ler("mcp_chip")


def linha(b, n, x):
    yb = b["y"][0] - 0.4
    zs = np.linspace(b["z"][0] + 3, b["z"][1] - 3, n)
    return [np.array([x, yb, z]) for z in zs]


AIN = linha(ads, 4, ads["x"][1] - 1.8)
GPA = linha(mcp, 8, mcp["x"][1] - 1.8)


def cena_manche(ax, ay, aperta, ativo, legenda):
    p = pv.Plotter(off_screen=True, window_size=(700, 700))
    p.set_background("white")
    p.add_mesh(casca, color="#3a3b3e", opacity=0.08)
    p.add_mesh(r13, color="#7d8086", opacity=0.25)
    p.add_mesh(r33, color="#9aa0a6")
    p.add_mesh(quadro_rs, color=ESCURO, opacity=0.7)
    p.add_mesh(sx, color=VERDE if "X" in ativo else "#55585e")
    p.add_mesh(sy, color=VERDE if "Y" in ativo else "#55585e")
    p.add_mesh(sc, color=VERDE if "R3" in ativo else "#55585e")
    h = haste.rotate_vector(EY, ax, point=PIV, inplace=False).rotate_vector(EX, -ay, point=PIV, inplace=False)
    if aperta:
        h = h.translate(-N * CLIQUE_MM, inplace=False)
    p.add_mesh(h, color="#141416", opacity=0.85, specular=0.4)
    rot = []
    for k, chave in (("sx", "X"), ("sy", "Y"), ("sc", "R3")):
        if chave in ativo:
            rot.append((np.array(I[k]) - N * 2, {"X": "sensor X -> A0", "Y": "sensor Y -> A1", "R3": "clique R3 -> GPA4"}[chave]))
    if rot:
        p.add_point_labels([r[0] for r in rot], [r[1] for r in rot], font_size=18, text_color="black",
                           point_color="white", point_size=1, shape_opacity=0.8, always_visible=True)
    p.add_text("RS · analógico Hall + clique R3", position="upper_left", font_size=15, color="black")
    p.add_text(legenda, position="lower_left", font_size=13, color="black")
    d = N * 0.35 - EX * 0.7 - EY * 0.65
    d /= np.linalg.norm(d)
    p.camera.position = tuple(PIV + d * 220)
    p.camera.focal_point = tuple(PIV + N * 4)
    p.camera.up = tuple(N)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 30
    img = p.screenshot(return_img=True)
    p.close()
    return img


def cena_placas(ax, ay, aperta, ativo):
    vx = 1.65 + 1.2 * ax / INCL
    vy = 1.65 + 1.2 * ay / INCL
    p = pv.Plotter(off_screen=True, window_size=(500, 700))
    p.set_background("#f2f3f5")
    p.add_mesh(placa_a, color="#5b2a86"); p.add_mesh(chip_a, color="#111111")
    p.add_mesh(placa_m, color="#2b3a8f"); p.add_mesh(chip_m, color="#111111")
    for k, q in enumerate(AIN):
        on = (k == 0 and "X" in ativo) or (k == 1 and "Y" in ativo)
        p.add_mesh(pv.Sphere(radius=0.9 if on else 0.6, center=q), color=VERDE if on else "#c9a227")
    for k, q in enumerate(GPA):
        on = k == 4 and "R3" in ativo
        p.add_mesh(pv.Sphere(radius=0.9 if on else 0.6, center=q), color=VERDE if on else "#c9a227")
    p.add_point_labels([AIN[0] + (-4.5, 0, 0), AIN[1] + (-4.5, 0, 0), GPA[4] + (-5.5, 0, 0)], ["A0", "A1", "GPA4"],
                       font_size=18, text_color="black", point_color="white", point_size=1, shape_opacity=0.8,
                       always_visible=True)
    p.add_point_labels([[0, ads["y"][0] - 1, ads["z"][0] + 1.5], [0, mcp["y"][0] - 1, mcp["z"][1] - 1.5]],
                       ["ADS1115", "MCP23017"], font_size=16, text_color="white", point_color="white", point_size=1,
                       shape_opacity=0.0, always_visible=True)
    p.add_text("placas nas costas do cabo", position="upper_left", font_size=13, color="black")
    p.add_text(f"A0 (X) = {vx:.2f} V\nA1 (Y) = {vy:.2f} V\nGPA4 (R3) = {0 if aperta else 1}", position="lower_left",
               font_size=13, color="#0a7a2a")
    p.add_text("pinos e tensões\nilustrativos", position="lower_right", font_size=9, color="#777777")
    cz = (ads["z"][0] + mcp["z"][1]) / 2
    p.camera.position = (0, -200, cz)
    p.camera.focal_point = (0, ads["y"][0], cz)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 31
    img = p.screenshot(return_img=True)
    p.close()
    return img


def quadro(ax, ay, aperta, ativo, legenda):
    return np.hstack([cena_manche(ax, ay, aperta, ativo, legenda), cena_placas(ax, ay, aperta, ativo)])


if os.environ.get("TESTE"):
    imageio.imwrite("/tmp/claude-1000/s/164410821621/scratchpad/rs_teste.png", quadro(INCL, 0, False, "X", "teste"))
    raise SystemExit

seq = []
for i in range(4):
    seq.append((0, 0, False, "", "centro: os dois eixos em 1,65 V (meio de 3,3 V)"))
for i in range(24):
    seq.append((INCL * math.sin(2 * math.pi * i / 24), 0, False, "X", "eixo X: o sensor X lê o ímã da haste -> A0"))
for i in range(24):
    seq.append((0, INCL * math.sin(2 * math.pi * i / 24), False, "Y", "eixo Y: o sensor Y -> A1"))
for i in range(20):
    t = 2 * math.pi * i / 20
    seq.append((INCL * math.cos(t), INCL * math.sin(t), False, "XY", "girando: X e Y juntos"))
for i in range(3):
    seq.append((0, 0, False, "", "centro"))
for i in range(8):
    seq.append((0, 0, True, "R3", "clique: a haste desce e fecha a chave R3 -> GPA4 vai a GND"))
for i in range(5):
    seq.append((0, 0, False, "", "solto: GPA4 volta a 1"))

quadros = [quadro(*s) for s in seq]
imageio.mimsave(SAIDA, quadros, duration=0.08, loop=0)
imageio.imwrite(SAIDA.replace(".gif", "_x.png"), quadros[4 + 6])
print("ok", len(quadros))
