"""Animação do gatilho digital (RB): corte pela metade de baixo (R12), gatilho R18 apertando o micro de mouse,
terminal NA e pino GPA3 do MCP23017 destacados em verde. Gera animacoes/rb_gatilho_frente.gif."""
import json, math
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
SAIDA = "/home/will/workspace/anakin_v5/animacoes/rb_gatilho_frente.gif"
info = json.load(open(f"{M}/info.json"))
PIV = info["piv"]
CONTATO = info["contato"]                 # graus (negativo = apertando)
CLIQUE = CONTATO - 2.5                    # fim do curso: ~0,35 mm de pino
R_PINO = abs(PIV[1] - info["corpo"][1])   # distância do eixo ao pino, em y

VERDE, CINZA_GND = "#22dd55", "#9aa0a6"
ler = lambda n: pv.read(f"{M}/{n}.stl")
casca, r17, r18, eixo = ler("R12"), ler("R17"), ler("R18"), ler("eixo_R18")
corpo, pino = ler("micro_corpo"), ler("micro_pino")
t_com, t_nf, t_na = ler("micro_COM"), ler("micro_NF"), ler("micro_NA")
placa, chip = ler("mcp_placa"), ler("mcp_chip")

mcp = info["mcp"]
x, y, z, a, b, c = info["corpo"]
na_topo = np.array([x + info["term"]["NA"], y, z + c / 2 + 3.5])
com_topo = np.array([x + info["term"]["COM"], y, z + c / 2 + 3.5])
# fileira ilustrativa de pinos da placa (GPA0..7 numa borda; GND na outra): confira na sua placa
yb = mcp["y"][0] - 0.4
zs = np.linspace(mcp["z"][0] + 3, mcp["z"][1] - 3, 8)
GPA = [np.array([mcp["x"][1] - 1.8, yb, zz]) for zz in zs]
GND = np.array([mcp["x"][0] + 1.8, yb, zs[-1]])


def cena_gatilho(ang, legenda):
    p = pv.Plotter(off_screen=True, window_size=(700, 700))
    p.set_background("white")
    p.add_mesh(casca, color="#3a3b3e", specular=0.2)
    p.add_mesh(r17, color="#8a8d92", opacity=0.35)
    p.add_mesh(r18.rotate_x(ang, point=PIV, inplace=False), color="#f2b705", specular=0.3)
    p.add_mesh(eixo, color="#b8bcc2")
    empurra = max(0.0, (CONTATO - ang)) * math.pi / 180 * R_PINO
    p.add_mesh(corpo, color="#1b1b1d")
    p.add_mesh(pino.translate((0, 0, empurra), inplace=False), color="#d62828")
    p.add_mesh(t_nf, color="#c9a227")
    p.add_mesh(t_com, color=CINZA_GND)
    p.add_mesh(t_na, color=VERDE)
    p.add_point_labels([na_topo + (0, 0, 1.5), com_topo + (0, 0, 1.5)], ["NA", "COM"], font_size=22, text_color="black",
                       point_color="white", point_size=1, shape_opacity=0.75, always_visible=True)
    p.add_text("RB · gatilho da frente (digital)", position="upper_left", font_size=15, color="black")
    p.add_text(legenda, position="lower_left", font_size=13, color="black")
    p.camera.position = (230, -40, 150)
    p.camera.focal_point = (0, 41, 101)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 25
    img = p.screenshot(return_img=True)
    p.close()
    return img


def cena_placa(ativo):
    p = pv.Plotter(off_screen=True, window_size=(500, 700))
    p.set_background("#f2f3f5")
    p.add_mesh(placa, color="#2b3a8f")
    p.add_mesh(chip, color="#111111")
    for k, q in enumerate(GPA):
        p.add_mesh(pv.Sphere(radius=0.9 if k == 3 else 0.6, center=q), color=VERDE if k == 3 else "#c9a227")
    p.add_mesh(pv.Sphere(radius=0.9, center=GND), color=CINZA_GND)
    p.add_point_labels([GPA[3] + (-5.5, 0, 0), GND + (5, 0, -2.5)], ["GPA3", "GND"], font_size=22,
                       text_color="#0a7a2a" if ativo else "black", point_color="white", point_size=1,
                       shape_opacity=0.8, always_visible=True)
    p.add_text("MCP23017\nem pé nas costas do cabo", position="upper_left", font_size=13, color="black")
    p.add_text("GPA3 = 0 (apertado)" if ativo else "GPA3 = 1 (solto)", position="lower_left", font_size=14,
               color="#0a7a2a" if ativo else "#555555")
    p.add_text("posição dos pinos\nilustrativa", position="lower_right", font_size=9, color="#777777")
    cz = (mcp["z"][0] + mcp["z"][1]) / 2
    p.camera.position = (0, -200, cz)
    p.camera.focal_point = (0, mcp["y"][0], cz)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 21
    img = p.screenshot(return_img=True)
    p.close()
    return img


PLACA = {}


def quadro(ang, legenda):
    ativo = ang <= CLIQUE + 0.3
    if ativo not in PLACA:
        PLACA[ativo] = cena_placa(ativo)
    return np.hstack([cena_gatilho(ang, legenda), PLACA[ativo]])


def suave(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


import os
if os.environ.get("TESTE"):
    imageio.imwrite("/tmp/claude-1000/s/164410821621/scratchpad/rb_teste.png", quadro(CLIQUE, "teste"))
    raise SystemExit

angs, legs = [], []
for i in range(8):
    angs.append(0.0); legs.append("repouso: o braço já encosta no pino e o batente embaixo segura")
for i in range(1, 9):
    a_ = CLIQUE * suave(i / 8)
    angs.append(a_); legs.append("apertando: o braço empurra o pino (~1 mm na ponta do gancho)")
for i in range(8):
    angs.append(CLIQUE); legs.append("clique! NA fecha com COM: GPA3 vai a GND")
for i in range(1, 9):
    angs.append(CLIQUE * (1 - suave(i / 8))); legs.append("soltando: a mola do micro devolve o gatilho")
for i in range(6):
    angs.append(0.0); legs.append("repouso: o braço já encosta no pino e o batente embaixo segura")

quadros = [quadro(a_, l) for a_, l in zip(angs, legs)]
imageio.mimsave(SAIDA, quadros, duration=0.08, loop=0)
imageio.imwrite(SAIDA.replace(".gif", "_clique.png"), quadros[8 + 8 + 2])
print("ok", len(quadros))
