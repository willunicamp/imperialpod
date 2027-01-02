"""Monta o projeto do Bambu Studio (A1) com todas as peças do Imperial Pod: uma mesa por filamento/cor,
peças orientadas para imprimir, configurações por peça. Usa como molde (molde/) o project_settings.config que o
próprio Bambu Studio gerou com os perfis da impressora, do processo e dos 6 filamentos.
Depois: bambu-studio --export-3mf imperial_pod.3mf imperial_pod_brut.3mf (regrava no formato dele) e --slice 0 (confere)."""
import glob, json, math, os, struct, sys, uuid, zipfile
import numpy as np

PROJ = "/home/will/workspace/anakin_v6"
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else f"{AQUI}/imperial_pod_brut.3mf"

# filamento (slot do projeto, 1..6) por pasta
SLOTS = [("PLA/preto", 1, "PLA preto"), ("PLA/cinza_escuro", 2, "PLA cinza escuro"), ("PLA/vermelho", 3, "PLA vermelho"),
         ("PETG/cinza_chumbo", 4, "PETG cinza chumbo"), ("PETG/preto", 5, "PETG preto"), ("PETG/branco", 6, "PETG branco")]
# ajustes que o usuário fez no Bambu Studio (27/12): suporte geral desligado e ligado só nestas peças;
# a tampa R02 sai em PETG preto (slot 5), na mesma mesa
SUPORTE_GERAL = "0"
AJUSTES = {"L03_alavanca_braco": {"enable_support": "1"}, "R03_alavanca_braco": {"enable_support": "1"},
           # v5: metades do manche deitadas na face de corte (o capuz e o cilindro do polegar ficam em balanço),
           # cotovelo em pé com a rosca na vertical (a articulação fica em balanço) e o painel curvo
           **{f"{l}{c}": {"enable_support": "1"} for l in "RL" for c in ("12_manopla", "31_manopla_cima", "41_ext_cotovelo", "13_painel")},
           "R02_base_tampa": {"extruder": "5", "enable_support": "1", "support_style": "default"}}
MEC = {"03", "04", "05", "06", "07", "08", "09", "10", "11", "16", "17", "18", "19", "20", "21", "22", "40", "41", "42", "43", "44"}
MANTER = {"12", "31", "33", "17", "18", "40", "41", "43", "44"}   # já saem na posição de impressão (run.py: _orientar)
COPIAS = {"22": 3, "33": 2}          # o suporte do analógico é o mesmo nos dois manches
# peças com orientação definida no projeto: só estas faces podem ir na mesa (vence a de maior apoio)
FACES = {"03": ([1, 0, 0], [-1, 0, 0])}      # alavanca deitada na face lateral do cubo
BED, MARGEM, GAP = 256.0, 8.0, 16.0
PASSO = BED * 1.2                          # distância entre mesas no Bambu Studio


def ler_stl(f):
    d = open(f, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    a = np.frombuffer(d, dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("x", "<u2")]), count=n, offset=84)
    return a["v"].reshape(-1, 3, 3).astype(np.float64)


def rot_para_baixo(d):
    """Rotação que leva o vetor d para -z."""
    d = d / np.linalg.norm(d)
    alvo = np.array([0, 0, -1.0])
    v = np.cross(d, alvo)
    c = float(np.dot(d, alvo))
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else np.diag([1, -1, -1.0])
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def nota(tri):
    """Área em balanço (normal apontando para baixo além de 45°, fora da mesa) e área apoiada na mesa."""
    z0 = tri[:, :, 2].min()
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a = np.linalg.norm(n, axis=1) / 2
    nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    na_mesa = (tri[:, :, 2].max(axis=1) < z0 + 0.2)
    balanco = a[(nz < -0.707) & ~na_mesa].sum()
    apoio = a[na_mesa & (nz < -0.99)].sum()
    altura = tri[:, :, 2].max() - z0
    return balanco, apoio, altura


def orientar(tri, cod):
    if cod in MANTER:
        return tri, "como exportada"
    melhor = None
    for d in FACES.get(cod, ([0, 0, -1], [0, 0, 1], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0])):
        R = rot_para_baixo(np.array(d, float))
        t = tri @ R.T
        b, ap, h = nota(t)
        chave = (-ap,) if cod in FACES else (round(b / 50), -ap, h)   # menos balanço, mais apoio, mais baixa
        if melhor is None or chave < melhor[0]:
            melhor = (chave, t, d, b, ap)
    return melhor[1], f"face {melhor[2]} na mesa, balanço {melhor[3]:.0f} mm², apoio {melhor[4]:.0f} mm²"


def melhor_giro_z(tri):
    """Gira em z para o menor retângulo envolvente (passos de 5°)."""
    xy = tri[:, :, :2].reshape(-1, 2)
    best = None
    for g in range(0, 90, 5):
        r = math.radians(g)
        M = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        p = xy @ M.T
        w, h = np.ptp(p[:, 0]), np.ptp(p[:, 1])
        if best is None or w * h < best[0] - 1e-6:
            best = (w * h, g)
    r = math.radians(best[1])
    R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return tri @ R.T


def centrar(tri):
    mn, mx = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    c = np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])
    return tri - c


def empacotar(pecas):
    """Prateleiras numa mesa de 256 x 256 (área útil com margem). pecas: lista de dicts com w, h.
    Devolve lista de mesas, cada uma lista de (peca, cx, cy, girada)."""
    util = BED - 2 * MARGEM
    mesas = []
    for p in sorted(pecas, key=lambda q: -max(q["w"], q["h"]) * min(q["w"], q["h"])):
        colocada = False
        for m in mesas:
            for giro in (False, True):
                w, h = (p["h"], p["w"]) if giro else (p["w"], p["h"])
                for s in m["prat"]:
                    if h <= s["h"] + 1e-6 and s["x"] + w <= util + 1e-6:
                        m["itens"].append((p, MARGEM + s["x"] + w / 2, MARGEM + s["y"] + h / 2, giro))
                        s["x"] += w + GAP
                        colocada = True
                        break
                if colocada:
                    break
                y0 = m["topo"]
                if y0 + h <= util + 1e-6 and w <= util + 1e-6:
                    m["prat"].append({"y": y0, "h": h, "x": w + GAP})
                    m["topo"] = y0 + h + GAP
                    m["itens"].append((p, MARGEM + w / 2, MARGEM + y0 + h / 2, giro))
                    colocada = True
                    break
            if colocada:
                break
        if not colocada:
            w, h = p["w"], p["h"]
            giro = False
            if w > util or h > util:
                raise SystemExit(f"{p['nome']} não cabe na mesa: {w:.0f} x {h:.0f}")
            mesas.append({"prat": [{"y": 0, "h": h, "x": w + GAP}], "topo": h + GAP,
                          "itens": [(p, MARGEM + w / 2, MARGEM + h / 2, giro)]})
    # centraliza o conjunto de cada mesa
    for m in mesas:
        xs = [(cx - (p["h"] if g else p["w"]) / 2, cx + (p["h"] if g else p["w"]) / 2) for p, cx, cy, g in m["itens"]]
        ys = [(cy - (p["w"] if g else p["h"]) / 2, cy + (p["w"] if g else p["h"]) / 2) for p, cx, cy, g in m["itens"]]
        dx = BED / 2 - (min(a for a, b in xs) + max(b for a, b in xs)) / 2
        dy = BED / 2 - (min(a for a, b in ys) + max(b for a, b in ys)) / 2
        m["itens"] = [(p, cx + dx, cy + dy, g) for p, cx, cy, g in m["itens"]]
    return [m["itens"] for m in mesas]


def malha_xml(oid, tri, uid):
    v = np.round(tri.reshape(-1, 3), 5)
    uv, inv = np.unique(v, axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    out = [f' <object id="{oid}" p:UUID="{uid}" type="model">\n   <mesh>\n    <vertices>\n']
    out += [f'     <vertex x="{x:.5g}" y="{y:.5g}" z="{z:.5g}"/>\n' for x, y, z in uv]
    out.append("    </vertices>\n    <triangles>\n")
    out += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in f]
    out.append("    </triangles>\n   </mesh>\n  </object>\n")
    return "".join(out), len(f)


def main():
    pecas, rel = [], []
    for pasta, slot, rotulo in SLOTS:
        for f in sorted(glob.glob(f"{PROJ}/stl/{pasta}/*.stl")):
            nome = os.path.basename(f)[:-4]
            cod = nome[1:3]
            tri, como = orientar(ler_stl(f), cod)
            tri = centrar(melhor_giro_z(tri) if cod not in MANTER else tri)
            mn, mx = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
            rel.append(f"{nome}: {como}; {mx[0]-mn[0]:.0f} x {mx[1]-mn[1]:.0f} x {mx[2]:.0f} mm")
            for k in range(COPIAS.get(cod, 1)):
                pecas.append(dict(nome=nome + (f"_{k+1}" if COPIAS.get(cod, 1) > 1 else ""), cod=cod, slot=slot,
                                  grupo=rotulo, tri=tri, w=mx[0] - mn[0], h=mx[1] - mn[1]))
    # mesas por filamento
    mesas = []
    for pasta, slot, rotulo in SLOTS:
        grupo = [p for p in pecas if p["slot"] == slot]
        if not grupo:
            continue
        # bandejas e tampas das bases em mesas separadas (a tampa sai em pé e é alta)
        sub = [[p] for p in grupo if p["cod"] in ("01", "02")] + [[p for p in grupo if p["cod"] not in ("01", "02")]]
        pk = [m for g in sub if g for m in empacotar(g)]
        for i, itens in enumerate(pk):
            mesas.append((f"{rotulo} {i+1} de {len(pk)}" if len(pk) > 1 else rotulo, slot, itens))
    n = len(mesas)
    cols = math.ceil(math.sqrt(n))

    modelo = open(f"{AQUI}/molde/3D/3dmodel.model").read()
    cab = modelo[:modelo.find("<resources>")]
    res, build, rels, cfg_obj, cfg_pl, objs_files = [], [], [], [], [], {}
    oid = 0
    ident = 100
    for ip, (nome_mesa, slot, itens) in enumerate(mesas):
        ox, oy = (ip % cols) * PASSO, -(ip // cols) * PASSO
        inst = []
        for p, cx, cy, giro in itens:
            tri = p["tri"]
            if giro:
                tri = tri @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]).T
            oid += 2
            sub, raiz = oid - 1, oid
            arq = f"3D/Objects/object_{sub}.model"
            xml, nf = malha_xml(sub, tri, f"{sub:08x}-81cb-4c03-9d28-80fed5dfa1dc")
            objs_files[arq] = (modelo[:modelo.find("<metadata")].split("<model")[0] +
                               '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
                               'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
                               'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
                               ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n ' + xml +
                               " </resources>\n <build/>\n</model>\n")
            rels.append(f' <Relationship Target="/{arq}" Id="rel-{sub}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
            res.append(f'  <object id="{raiz}" p:UUID="{raiz:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n'
                       f'    <component p:path="/{arq}" objectid="{sub}" p:UUID="{sub:04x}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                       "   </components>\n  </object>\n")
            build.append(f'  <item objectid="{raiz}" p:UUID="{raiz:08x}-b1ec-4553-aec9-835e5b724bb4" '
                         f'transform="1 0 0 0 1 0 0 0 1 {ox + cx:.4f} {oy + cy:.4f} 0" printable="1"/>\n')
            md = [("name", p["nome"]), ("extruder", str(slot))]
            if p["cod"] in MEC:
                md += [("sparse_infill_density", "40%"), ("wall_loops", "4")]
            if p["cod"] in ("12", "31"):
                md += [("support_type", "tree(auto)"), ("enable_support", "1")]
            aj = AJUSTES.get(p["nome"], {})
            md = [(k, aj.get(k, v)) for k, v in md] + [(k, v) for k, v in aj.items() if k not in dict(md)]
            cfg_obj.append(f'  <object id="{raiz}">\n' + "".join(f'    <metadata key="{k}" value="{v}"/>\n' for k, v in md) +
                           f'    <metadata face_count="{nf}"/>\n'
                           f'    <part id="{sub}" subtype="normal_part">\n      <metadata key="name" value="{p["nome"]}"/>\n'
                           '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                           f'      <mesh_stat face_count="{nf}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
                           "    </part>\n  </object>\n")
            ident += 1
            inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{raiz}"/>\n'
                        f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{ident}"/>\n    </model_instance>\n')
        cfg_pl.append(f'  <plate>\n    <metadata key="plater_id" value="{ip+1}"/>\n    <metadata key="plater_name" value="{nome_mesa}"/>\n'
                      '    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                      + "".join(inst) + "  </plate>\n")
    model = (cab + " <resources>\n" + "".join(res) + " </resources>\n <build>\n" + "".join(build) + " </build>\n</model>\n")
    cfg = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(cfg_obj) + "".join(cfg_pl) + "  <assemble>\n  </assemble>\n</config>\n"
    proj = json.load(open(f"{AQUI}/molde/Metadata/project_settings.config"))
    proj["enable_support"] = SUPORTE_GERAL
    seq = {f"plate_{i+1}": {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []} for i in range(n)}
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", open(f"{AQUI}/molde/[Content_Types].xml").read())
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("3D/_rels/3dmodel.model.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   + "".join(rels) + "</Relationships>")
        for arq, txt in objs_files.items():
            z.writestr(arq, txt)
        z.writestr("Metadata/model_settings.config", cfg)
        z.writestr("Metadata/project_settings.config", json.dumps(proj, indent=4))
        z.writestr("Metadata/filament_sequence.json", json.dumps(seq))
        z.writestr("Metadata/slice_info.config", open(f"{AQUI}/molde/Metadata/slice_info.config").read())
    print("\n".join(rel))
    print(f"\n{n} mesas:")
    for nome_mesa, slot, itens in mesas:
        print(f"  {nome_mesa}: " + ", ".join(p["nome"] for p, *_ in itens))


if __name__ == "__main__":
    main()
