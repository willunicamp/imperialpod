"""Depois de abrir um arquivo salvo pelo freecadcmd: cores dos Links e esconde origens/esboços."""
import FreeCAD as App
import montagem


def aplicar(doc):
    for o in doc.Objects:
        if o.TypeId in ("PartDesign::Body", "Part::Mirroring") or o.Label.startswith("txt_"):
            o.Visibility = False
        elif o.TypeId in ("App::Origin", "App::Line", "App::Plane", "App::Point", "PartDesign::SubShapeBinder") \
                or o.TypeId.startswith("Sketcher"):
            o.Visibility = False
        elif o.TypeId == "App::Link" and o.LinkedObject:
            o.Visibility = True
            vo = o.ViewObject
            vo.OverrideMaterial = True
            m = vo.ShapeAppearance[0]
            m.DiffuseColor = montagem.cor(o.LinkedObject.Name, o.Name)
            vo.ShapeAppearance = [m]
