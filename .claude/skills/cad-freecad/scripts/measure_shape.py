# measure_shape.py: measure FreeCAD objects and print one JSON line per object.
#
# How to use: send the whole file as the `code` argument of the freecad-mcp tool
# `execute_code` (include_screenshot false). Edit DOC and OBJECTS first.
# It runs inside FreeCAD's Python, where `App` is predefined by freecad-mcp
# (docs/execution.md). It only reads; it changes nothing in the document.
#
# APIs used (sources): Shape.Volume, Shape.Area, Shape.Solids, Shape.isValid(),
# Shape.BoundBox, Shape.CenterOfMass: FreeCAD wiki Part_TopoShape and TopoShape_API,
# FreeCAD source src/Mod/Part/App/TopoShape.pyi and src/Base/BoundBox.pyi;
# Document.getObject: src/App/Document.pyi.
#
# Status: draft. NOT run yet (FreeCAD was not installed where this was written).

import json

DOC = "SmokeTest"          # document name, from list_documents
OBJECTS = ["Plate"]        # internal object names, from get_objects
EXPECTED = {               # optional: expected values in mm / mm3, None to skip
    "Plate": {"volume": 11497.345, "bbox": (40.0, 30.0, 10.0), "solids": 1},
}
TOL_VOLUME = 0.01          # mm3, our choice (no source number)
TOL_LENGTH = 0.001         # mm, our choice (no source number)


def r3(x):
    return round(float(x), 3)


def measure(doc, name):
    obj = doc.getObject(name)
    if obj is None:
        return {"object": name, "error": "object not found"}
    if not hasattr(obj, "Shape"):
        return {"object": name, "error": "object has no Shape"}
    s = obj.Shape
    bb = s.BoundBox
    com = None
    try:
        c = s.CenterOfMass
        com = [r3(c.x), r3(c.y), r3(c.z)]
    except Exception as e:  # compounds may not have one
        com = "n/a: %s" % e
    out = {
        "object": name,
        "valid": bool(s.isValid()),
        "solids": len(s.Solids),
        "volume_mm3": r3(s.Volume),
        "area_mm2": r3(s.Area),
        "bbox_mm": [r3(bb.XLength), r3(bb.YLength), r3(bb.ZLength)],
        "bbox_min": [r3(bb.XMin), r3(bb.YMin), r3(bb.ZMin)],
        "bbox_max": [r3(bb.XMax), r3(bb.YMax), r3(bb.ZMax)],
        "center_of_mass": com,
    }
    exp = EXPECTED.get(name)
    if exp:
        checks = {}
        if exp.get("volume") is not None:
            d = out["volume_mm3"] - exp["volume"]
            checks["volume"] = {"expected": exp["volume"], "diff": r3(d), "pass": abs(d) <= TOL_VOLUME}
        if exp.get("bbox") is not None:
            diffs = [r3(a - b) for a, b in zip(out["bbox_mm"], exp["bbox"])]
            checks["bbox"] = {"expected": list(exp["bbox"]), "diff": diffs,
                              "pass": all(abs(d) <= TOL_LENGTH for d in diffs)}
        if exp.get("solids") is not None:
            checks["solids"] = {"expected": exp["solids"], "pass": out["solids"] == exp["solids"]}
        checks["valid"] = {"expected": True, "pass": out["valid"]}
        out["checks"] = checks
        out["all_pass"] = all(c["pass"] for c in checks.values())
    return out


_doc = App.getDocument(DOC)  # noqa: F821  (App is provided by FreeCAD / freecad-mcp)
for _name in OBJECTS:
    print(json.dumps(measure(_doc, _name), ensure_ascii=False))
