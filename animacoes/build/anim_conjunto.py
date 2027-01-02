"""Animação dos movimentos do conjunto (as duas unidades): acelerar e frear com as alavancas (-40° a +10°), curva
(alavancas diferentes), inclinação do manche na extensão em Z (dentes de 10°) e giro do manche no colar.
Gera animacoes/conjunto_movimentos.gif."""
import glob, json, math, os
import numpy as np
import pyvista as pv
import imageio.v2 as imageio

pv.OFF_SCREEN = True
M = "/home/will/workspace/anakin_v6/animacoes/build/malhas_conj"
SAIDA = "/home/will/workspace/anakin_v6/animacoes/conjunto_movimentos.gif"
I = json.load(open(f"{M}/info.json"))
PIV = np.array(I["piv"], float)
DX = I["unit_dx"]
COT = {"D": np.array(I["cot"]), "E": np.array([-DX - I["cot"][0], I["cot"][1], I["cot"][2]])}
MO = {"D": np.array(I["manche_o"]), "E": np.array([-DX - I["manche_o"][0], I["manche_o"][1], I["manche_o"][2]])}
MD = {"D": np.array(I["manche_d"]), "E": np.array([-I["manche_d"][0], I["manche_d"][1], I["manche_d"][2]])}
INC0 = I["inclina"]

CORES = {"base": "#2b2c30", "alavanca": "#5a5d63", "cotovelo": "#202124", "manche": "#34363a", "gatilho": "#c0272d"}


def rot(eixo, ang, p):
    """Matriz 4x4: giro de ang graus em torno do eixo (unitário) que passa por p."""
    e = np.asarray(eixo, float); e /= np.linalg.norm(e)
    a = math.radians(ang)
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = p - R @ p
    return T


p = pv.Plotter(off_screen=True, window_size=(960, 720))
p.set_background("#f4f5f7")
atores = {}
for f in sorted(glob.glob(f"{M}/*__*.stl")):
    g, lado = os.path.basename(f).split("__")[0].split("_")
    cor = CORES[g]
    if "C01" in f or "C02" in f or "C04" in f or "C05" in f:
        cor = "#b8262c" if g != "base" else "#8c1d22"
    if "C03" in f or "C10" in f:
        cor = "#151516"
    a = p.add_mesh(pv.read(f), color=cor, specular=0.3, smooth_shading=True)
    atores.setdefault((g, lado), []).append(a)
mesa_ator = p.add_mesh(pv.Box(bounds=(-DX - 260, 260, -200, 160, -12, -6)), color="#c9b79c")        # tampo da mesa
txt_t = p.add_text("", position="upper_left", font_size=15, color="black")
txt_v = p.add_text("", position="lower_left", font_size=13, color="#0a5a2a")
cx = -DX / 2
p.camera.position = (cx + 560, -560, 420)
p.camera.focal_point = (cx, 0, 175)
p.camera.up = (0, 0, 1)
p.camera.parallel_projection = True
p.camera.parallel_scale = 285


def pose(estado):
    for lado in ("D", "E"):
        s = estado[lado]
        sg = 1 if lado == "D" else -1
        Ml = rot((1, 0, 0), s["alav"], PIV)
        Mi = rot((0, 1, 0), -sg * (s["incl"] - INC0), COT[lado])
        Mg = rot(MD[lado], sg * s["gira"], MO[lado])
        for g, M_ in (("alavanca", Ml), ("cotovelo", Ml @ Mi), ("manche", Ml @ Mi @ Mg), ("gatilho", Ml @ Mi @ Mg)):
            for a in atores.get((g, lado), []):
                a.user_matrix = M_


def desc(a):
    return "frente" if a < -1 else ("trás" if a > 1 else "meio")


def quadro(estado, titulo):
    pose(estado)
    txt_t.SetText(2, titulo)
    d, e = estado["D"], estado["E"]
    lado_i = "dentro" if d["incl"] >= 0 else "fora"
    txt_v.SetText(0, f"alavanca  E {e['alav']:+4.0f}° ({desc(e['alav'])})   D {d['alav']:+4.0f}° ({desc(d['alav'])})   [−40° a +10°]\n"
                     f"inclinação do manche  {abs(d['incl']):.0f}° para {lado_i}  [de 60° para fora a 90° para dentro, passos de 10°]\n"
                     f"giro no colar  {d['gira']:+.0f}°")
    p.render()
    return p.screenshot(return_img=True)


def suave(t):
    return 0.5 - 0.5 * math.cos(math.pi * t)


def est(aD=0.0, aE=0.0, inc=INC0, gira=0.0):
    return {"D": dict(alav=aD, incl=inc, gira=gira), "E": dict(alav=aE, incl=inc, gira=gira)}


quadros = []


def trecho(de, ate, n, titulo, chave=None):
    for i in range(1, n + 1):
        t = suave(i / n)
        e = {l: {k: de[l][k] + (ate[l][k] - de[l][k]) * t for k in de[l]} for l in ("D", "E")}
        if chave == "dentes":                       # a inclinação só trava em múltiplos de 10°
            for l in e:
                e[l]["incl"] = round(e[l]["incl"] / 10) * 10
        quadros.append(quadro(e, titulo))


def pausa(e, n, titulo):
    for _ in range(n):
        quadros.append(quadro(e, titulo))


if os.environ.get("FOTO"):                     # imagem parada das bases (capturas/bases_topo.png)
    p.window_size = (1600, 900)
    p.set_background("white")
    mesa_ator.SetVisibility(False)
    txt_t.SetText(2, ""); txt_v.SetText(0, "")
    pose(est(0, 0))
    p.add_light(pv.Light(position=(cx - 300, -600, 900), focal_point=(cx, 0, 100), intensity=0.55))
    p.camera.position = (cx - 150, -620, 760); p.camera.focal_point = (cx, 0, 95); p.camera.up = (0, 0, 1)
    p.camera.parallel_scale = 300
    p.render(); p.screenshot(os.environ["FOTO"])
    raise SystemExit
if os.environ.get("TESTE"):
    ims = [quadro(est(0, 0, 0), "0"), quadro(est(0, 0, 90), "90"), quadro(est(-40, -40, 90), "90 -50"), quadro(est(0, 0, -60), "-60")]
    imageio.imwrite(os.environ["TESTE"], np.vstack([np.hstack(ims[:2]), np.hstack(ims[2:])]))
    raise SystemExit

s0 = est(0, 0)
pausa(s0, 6, "Repouso: alavancas no meio")
trecho(s0, est(-40, -40), 16, "Acelerar: empurra as duas alavancas para a frente")
pausa(est(-40, -40), 5, "Fim do curso para a frente (−40°)")
trecho(est(-40, -40), est(10, 10), 18, "Frear / ré: puxa as duas para trás")
pausa(est(10, 10), 5, "Fim do curso para trás (+10°)")
trecho(est(10, 10), est(0, 0), 8, "Volta ao meio")
trecho(s0, est(-40, 0), 12, "Curva para a esquerda (modo Pod): direita na frente")
trecho(est(-40, 0), est(0, -40), 16, "Curva para a direita: esquerda na frente")
trecho(est(0, -40), s0, 10, "Volta ao meio")
pausa(s0, 4, "Extensão em Z: solta o manípulo, muda o dente, aperta")
trecho(s0, est(0, 0, 0), 8, "Manche em pé (0°): mais alto", "dentes")
pausa(est(0, 0, 0), 5, "Manche em pé (0°): mais alto")
trecho(est(0, 0, 0), est(0, 0, -60), 10, "Para fora: até 60°", "dentes")
pausa(est(0, 0, -60), 4, "Para fora: até 60°")
trecho(est(0, 0, -60), est(0, 0, 90), 28, "Para dentro, até deitar (90°, paralelo à mesa)", "dentes")
pausa(est(0, 0, 90), 6, "Deitado (90°): apoiado no batente + pino de trava")
trecho(est(0, 0, 90), est(-40, -40, 90), 12, "Deitado: acelerar (−40°)")
trecho(est(-40, -40, 90), est(10, 10, 90), 14, "Deitado: frear / ré (+10°)")
trecho(est(10, 10, 90), est(0, 0, 90), 6, "Deitado: volta ao meio")
trecho(est(0, 0, 90), s0, 12, "Volta aos 30° de fábrica", "dentes")
trecho(s0, est(0, 0, INC0, 35), 10, "Colar: solta, gira o manche, aperta")
trecho(est(0, 0, INC0, 35), est(0, 0, INC0, -35), 14, "Colar: solta, gira o manche, aperta")
trecho(est(0, 0, INC0, -35), s0, 8, "Colar: solta, gira o manche, aperta")
trecho(s0, est(-40, -40, 0), 12, "Manche em pé e alavancas na frente (sem colisão)")
pausa(est(-40, -40, 0), 4, "Manche em pé e alavancas na frente (sem colisão)")
trecho(est(-40, -40, 0), s0, 12, "Repouso")
imageio.mimsave(SAIDA, quadros, duration=0.07, loop=0)
print("ok", len(quadros))
