"""Peças da animação do motor de vibração (referencial do manche)."""
import sys, os, json
sys.path.insert(0, "/home/will/workspace/anakin_v6/freecad")
import FreeCAD as App
import Part, MeshPart
import build_alpha as BA
V = App.Vector
OUT = "/home/will/workspace/anakin_v6/animacoes/build/malhas"
salvar = lambda n, s: MeshPart.meshFromShape(Shape=s, LinearDeflection=0.1, AngularDeflection=0.3).write(f"{OUT}/{n}.stl")
m = BA.MOTOR
(x, y), (z0, z1) = m["c"], m["z"]
h = m["plano"] / 2
corpo = Part.makeCylinder(m["D"] / 2, z1 - z0, V(x, y, z0)).common(Part.makeBox(2 * h, 40, z1 - z0, V(x - h, y - 20, z0)))
salvar("motor_corpo", corpo)
salvar("motor_eixo", Part.makeCylinder(1.0, m["peso"][1] - z1 - 1, V(x, y, z1)))
peso = Part.makeCylinder(8.0, 8.0, V(x, y, m["peso"][0] + 1.5)).common(Part.makeBox(20, 20, 20, V(x - 10, y, m["peso"][0])))
salvar("motor_peso", peso)
salvar("motor_mais", Part.makeBox(2.5, 0.5, 4, V(x - 1.25, y + 4.5, z0 - 4)))
salvar("motor_menos", Part.makeBox(2.5, 0.5, 4, V(x - 1.25, y - 5.0, z0 - 4)))
json.dump(dict(eixo=[x, y], z=[z0, z1], peso=m["peso"]), open(f"{OUT}/info_motor.json", "w"))
print("ok")
