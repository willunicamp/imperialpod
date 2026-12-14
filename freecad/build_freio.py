"""Freio analógico (tipo manete de bicicleta, 2 dedos) na frente da manopla.
R17_freio_manete: lâmina + cubo + cauda com ímã Ø4x2 axial.
R18_freio_suporte: garfo parafusado na face frontal da caixa do polegar, com o sensor
Hall linear (SS49E) atrás de uma parede de brake_skin, mola de retorno e batente.
Coordenadas no referencial local da manopla/caixa (+Y = frente, eixo do freio vertical)."""
import lib_pd as L
from lib_pd import bx, cyl, sketch, poly, extrude

PX, PY, Z0 = "brake_px", "brake_py", "(brake_z - brake_h / 2)"
ZT = "(brake_z + brake_h / 2)"
TOPO = f"({ZT} + brake_clr + 3)"          # topo da placa superior
FUNDO = f"({Z0} - brake_clr - 4.5)"       # base da placa inferior
MAG_X = "(brake_px - brake_mag_r)"
YF = "(brake_py - brake_tail_w / 2)"       # face da cauda em repouso = face do sensor


def manete():
    b = L.body("R17_freio_manete")
    bx(b, "cauda", f"{PX} - brake_tail", PX, YF, f"{PY} + brake_tail_w / 2", Z0, ZT)
    cyl(b, "cubo", "brake_hub_R", "brake_h", (PX, PY, Z0))
    sk = sketch(b, "lamina", "XY", (0, 0, Z0))
    poly(sk, [(PX, f"{PY} - brake_t / 2"), (f"{PX} + brake_len", f"{PY} - brake_t / 2 + brake_rise"),
              (f"{PX} + brake_len", f"{PY} + brake_t / 2 + brake_rise"), (PX, f"{PY} + brake_t / 2")])
    extrude(b, "lamina_pad", sk, "brake_h")
    # pá do gatilho: mais alta fora do suporte, face côncava e ponta em gancho
    PZ0 = "(brake_z - brake_pad_h / 2)"
    back = lambda u: f"{PY} - brake_t / 2 + brake_rise * ({u}) / brake_len"     # face de trás (linha reta)
    sk = sketch(b, "pa", "XY", (0, 0, PZ0))
    poly(sk, [(f"{PX} + brake_pad_u", back("brake_pad_u")), (f"{PX} + brake_len", back("brake_len")),
              (f"{PX} + brake_len", f"{PY} + 25"), (f"{PX} + brake_pad_u", f"{PY} + 25")])
    extrude(b, "pa_pad", sk, "brake_pad_h")
    tip_back = back("brake_len")
    cyl(b, "ponta", f"(brake_face_tip - (- brake_t / 2 + brake_rise)) / 2", "brake_pad_h",
        (f"{PX} + brake_len", f"{PY} + (brake_face_tip + (- brake_t / 2 + brake_rise)) / 2", PZ0))
    cyl(b, "face_concava", "brake_face_R", "brake_pad_h + 2",
        (f"{PX} + brake_face_u", f"{PY} + brake_face_min + brake_face_R", f"{PZ0} - 1"), sub=True)
    L.DOC.recompute()
    last = b.Tip
    zt, zb = L.val("brake_z + brake_pad_h / 2"), L.val("brake_z - brake_pad_h / 2")
    x_min = L.val("brake_px + brake_pad_u + 1")
    names = L.edges_where(last.Shape, lambda e: e.BoundBox.ZLength < 1e-6 and
                          min(abs(e.BoundBox.ZMin - zt), abs(e.BoundBox.ZMin - zb)) < 1e-6 and
                          e.BoundBox.Center.x > x_min)
    f = L._new(b, "PartDesign::Fillet", "bordas")
    f.Base = (last, names)
    L.setp(f, "Radius", "brake_round")
    cyl(b, "eixo", 1.65, "brake_h + 2", (PX, PY, f"{Z0} - 1"), sub=True)
    cyl(b, "ima", "brake_mag_D / 2 + 0.1", "brake_mag_H + 0.01", (MAG_X, f"{YF} - 0.01", "brake_z"), (0, 1, 0), sub=True)
    cyl(b, "guia_mola", 1.2, 1.2, (MAG_X, f"{PY} + brake_tail_w / 2", "brake_z"), (0, 1, 0))
    return b


def suporte():
    b = L.body("R18_freio_suporte")
    bx(b, "flange", f"{PX} - 22", f"{PX} - 3", "box_Y", YF, FUNDO, TOPO)      # cabe na face lateral do octógono
    bx(b, "placa_sup", f"{PX} - 20", f"{PX} + 7", "box_Y", "brake_stop_y + 5", f"{ZT} + brake_clr", TOPO)
    bx(b, "placa_inf", f"{PX} - 20", f"{PX} + 7", "box_Y", "brake_stop_y + 5", FUNDO, f"{Z0} - brake_clr")
    bx(b, "batente", f"{PX} - 20", f"{PX} + 7", "brake_stop_y", "brake_stop_y + 5", FUNDO, TOPO)
    bx(b, "parede_tras", f"{PX} - 20", f"{PX} - 17", "box_Y", "brake_stop_y + 5", FUNDO, TOPO)
    cyl(b, "folga_cubo", "brake_hub_R + 0.5", f"brake_h + 2 * brake_clr", (PX, PY, f"{Z0} - brake_clr"), sub=True)
    cyl(b, "eixo_rosca", 1.25, 30, (PX, PY, f"{FUNDO} - 1"), sub=True)          # M3 autoatarraxante embaixo
    cyl(b, "eixo_passante", 1.7, 4, (PX, PY, f"{ZT} + brake_clr"), sub=True)    # M3 passante em cima
    bx(b, "sensor_hall", f"{MAG_X} - 2.2", f"{MAG_X} + 2.2", "box_Y - 1", f"{YF} - brake_skin",
       "brake_z - 1.7", "brake_z + 1.7", sub=True)
    cyl(b, "mola", 3.0, 4, (MAG_X, "brake_stop_y - 0.01", "brake_z"), (0, 1, 0), sub=True)
    for i, dz in enumerate(("brake_fix_dz", "-brake_fix_dz")):
        cyl(b, f"fixacao{i}", 1.25, 6, (f"{PX} - 17", "box_Y - 0.01", f"brake_z + {dz}"), (0, 1, 0), sub=True)
    return b


def build_all():
    return [manete(), suporte()]
