"""Animação do motor de vibração do manche direito: o peso excêntrico gira conforme o PWM do pino 9 do Pro Micro
(na base), que liga o MOSFET Q1; o Q1 fecha o negativo do motor (fio 5 do chicote). Gera animacoes/motor_vibracao.gif."""
import io, json, math, os
import numpy as np
import pyvista as pv
import imageio.v2 as imageio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
SAIDA = "/home/will/workspace/anakin_v5/animacoes/motor_vibracao.gif"
info = json.load(open(f"{M}/info_motor.json"))
EIXO = np.array([info["eixo"][0], info["eixo"][1], 0.0])
VERDE, V5, CINZA = "#22dd55", "#e04040", "#9aa0a6"
ler = lambda n: pv.read(f"{M}/{n}.stl")
casca, r13 = ler("R12"), ler("R13")
corpo, eixo, peso, mais, menos = (ler(n) for n in ("motor_corpo", "motor_eixo", "motor_peso", "motor_mais", "motor_menos"))
placa_a, placa_m = ler("ads_placa"), ler("mcp_placa")


def cena_manche(ang_peso, duty, legenda, k):
    p = pv.Plotter(off_screen=True, window_size=(700, 700))
    p.set_background("white")
    tremor = np.array([math.sin(k * 2.3), math.cos(k * 3.1), math.sin(k * 1.7)]) * 0.5 * duty
    t = lambda m: m.translate(tremor, inplace=False)
    p.add_mesh(t(casca), color="#3a3b3e", opacity=0.3)
    p.add_mesh(t(placa_a), color="#5b2a86", opacity=0.35)
    p.add_mesh(t(placa_m), color="#2b3a8f", opacity=0.35)
    p.add_mesh(t(corpo), color="#c8ccd2", specular=0.5)
    p.add_mesh(t(eixo), color="#e8e8e8")
    p.add_mesh(t(peso.rotate_z(ang_peso, point=EIXO, inplace=False)), color="#b07d2b", specular=0.5)
    p.add_mesh(t(mais), color=V5)
    p.add_mesh(t(menos), color=VERDE if duty > 0 else "#2f7a45")
    z0 = info["z"][0]
    p.add_point_labels([EIXO + (0, 6, z0 - 5) + tremor, EIXO + (0, -6, z0 - 7) + tremor], ["+ 5 V", "− (fio 5 do chicote)"],
                       font_size=17, text_color="black", point_color="white", point_size=1, shape_opacity=0.8,
                       always_visible=True)
    p.add_point_labels([EIXO + (0, 0, info["peso"][1] + 3) + tremor], ["peso excêntrico"], font_size=16,
                       text_color="black", point_color="white", point_size=1, shape_opacity=0.8, always_visible=True)
    p.add_text("Motor 130 · vibração (manche direito)", position="upper_left", font_size=15, color="black")
    p.add_text(legenda, position="lower_left", font_size=13, color="black")
    p.camera.position = (220, -150, 90)
    p.camera.focal_point = (0, -6, 30)
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = 36
    img = p.screenshot(return_img=True)
    p.close()
    return img


def esquema(duty, fase):
    on = duty > 0
    cor = VERDE if on else "#bbbbbb"
    fig = plt.figure(figsize=(5, 7), dpi=100)
    ax = fig.add_axes([0, 0.3, 1, 0.7]); ax.set_xlim(0, 10); ax.set_ylim(0, 14); ax.axis("off")
    caixa = lambda x, y, w, h, txt, fc: (ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", fc=fc, ec="black", lw=1.2)),
                                         ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=10))
    ax.text(0.2, 13.5, "Base direita", fontsize=12, weight="bold")
    caixa(0.3, 10.5, 3.0, 2.2, "Pro Micro\npino 9 (PWM)", "#e8e8f8")
    caixa(4.6, 10.8, 1.6, 1.4, "R1\n100 Ω", "#f4f4f4")
    caixa(7.2, 9.8, 2.4, 2.6, "Q1\nAO3400\nG  D  S", "#f4f4f4")
    ax.plot([3.3, 4.6], [11.5, 11.5], color=cor, lw=3); ax.plot([6.2, 7.2], [11.5, 11.5], color=cor, lw=3)
    ax.text(8.4, 9.3, "S → GND", ha="center", fontsize=9)
    ax.plot([8.4, 8.4], [9.8, 7.2], color=cor, lw=3)
    ax.text(8.6, 8.4, "D", fontsize=9)
    ax.text(0.2, 7.6, "chicote JST 6 vias (pela alavanca)", fontsize=10, style="italic")
    caixa(0.3, 5.8, 9.3, 1.2, "1: 5 V   2: GND   3: SDA   4: SCL   5: MOT−   6: INT", "#fff6d8")
    ax.add_patch(FancyBboxPatch((6.55, 5.85), 1.55, 1.1, boxstyle="round,pad=0.02", fc="none", ec=cor, lw=3))
    ax.plot([8.4, 8.4], [7.2, 7.0], color=cor, lw=3)
    ax.text(0.2, 4.6, "Manche direito", fontsize=12, weight="bold")
    caixa(3.4, 1.4, 3.2, 2.2, "Motor 130\n+        −", "#e9ecef")
    ax.plot([1.3, 1.3, 3.4], [5.8, 2.5, 2.5], color=V5, lw=3); ax.text(0.4, 3.2, "5 V", color=V5, fontsize=10)
    ax.plot([7.3, 7.3, 6.6], [5.8, 2.5, 2.5], color=cor, lw=3)
    ax.text(5.0, 0.4, "D1 1N4148 em paralelo (faixa no 5 V)", ha="center", fontsize=8.5, color="#555555")
    bx = fig.add_axes([0.12, 0.06, 0.82, 0.19])
    tt = np.linspace(0, 4, 800)
    bx.plot(tt, ((tt % 1) < duty).astype(float) * 5, color=VERDE if on else "#999999", lw=2)
    bx.set_ylim(-0.5, 5.8); bx.set_yticks([0, 5]); bx.set_xticks([])
    bx.set_title(f"pino 9: PWM {int(duty * 100)} %  ·  {fase}", fontsize=11, color="#0a7a2a" if on else "#555555")
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig); buf.seek(0)
    return imageio.imread(buf)[:, :, :3]


ESQ = {}


def quadro(ang, duty, fase, legenda, k):
    if (duty, fase) not in ESQ:
        ESQ[(duty, fase)] = esquema(duty, fase)
    return np.hstack([cena_manche(ang, duty, legenda, k), ESQ[(duty, fase)]])


FASES = [(0.0, "desligado", "parado: Q1 aberto, o negativo do motor fica solto", 8),
         (0.35, "vibração fraca", "PWM baixo: o peso gira devagar, tremor leve", 24),
         (1.0, "vibração forte", "PWM alto: o peso gira rápido, o manche treme", 24),
         (0.0, "desligado", "parou: o 10 kΩ mantém o gate em 0 V", 8)]

if os.environ.get("TESTE"):
    imageio.imwrite("/tmp/claude-1000/s/164410821621/scratchpad/motor_teste.png", quadro(30, 1.0, "vibração forte", "teste", 3))
    raise SystemExit

quadros, ang, k = [], 0.0, 0
for duty, fase, leg, n in FASES:
    for i in range(n):
        ang += 47 * duty               # passo por quadro (aparente; o real é bem mais rápido)
        quadros.append(quadro(ang, duty, fase, leg, k)); k += 1
imageio.mimsave(SAIDA, quadros, duration=0.08, loop=0)
imageio.imwrite(SAIDA.replace(".gif", "_forte.png"), quadros[8 + 24 + 5])
print("ok", len(quadros))
