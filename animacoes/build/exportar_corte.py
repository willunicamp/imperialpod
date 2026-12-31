"""Malhas que faltam para a vista em corte: botões M12 (A, X, B no cilindro do polegar)."""
import sys
sys.path.insert(0, "/home/will/workspace/anakin_v5/freecad")
import MeshPart
import build_alpha as BA
OUT = "/home/will/workspace/anakin_v5/animacoes/build/malhas"
salvar = lambda n, s: MeshPart.meshFromShape(Shape=s, LinearDeflection=0.1, AngularDeflection=0.3).write(f"{OUT}/{n}.stl")
ext = BA.externo()
salvar("botao_A", BA.env_a(ext))
salvar("botao_B", BA.env_polegar(ext))
salvar("botao_X", BA.env_painel()["X"])
print("ok")
