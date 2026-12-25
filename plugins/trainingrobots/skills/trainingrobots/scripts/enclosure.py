#!/usr/bin/env python3
"""Make a parametric two-part screw-together case for a circuit board, in FreeCAD.

Run with FreeCAD's own Python (macOS):
  /Applications/FreeCAD.app/Contents/Resources/bin/python enclosure.py ...
Board coordinates: origin at the board's lower-left corner, X = length, Y = width, mm.
Writes case.FCStd (editable), base/lid STEP (suppliers) and STL (printing), then checks fit.
"""
import os
import sys

# FreeCAD's modules sit next to its Python: <app>/Contents/Resources/{bin,lib}
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))), "lib"))
try:
    import FreeCAD as App
    import Mesh
    import MeshPart
    import Part
except ImportError:
    sys.exit("Run this with FreeCAD's Python: /Applications/FreeCAD.app/Contents/Resources/bin/python")

import argparse  # noqa: E402  loading FreeCAD clears earlier names, so import these after it
import os  # noqa: E402
import sys  # noqa: E402


def numbers(count):
    def parse(text):
        vals = tuple(float(v) for v in text.split(","))
        if len(vals) != count:
            raise argparse.ArgumentTypeError(f"expected {count} numbers separated by commas")
        return vals
    return parse


def opening(text):
    side, _, rest = text.partition(",")
    if side not in ("left", "right", "front", "back"):
        raise argparse.ArgumentTypeError("side must be left, right, front or back")
    return (side,) + numbers(4)(rest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--length", type=float, required=True)
    ap.add_argument("--width", type=float, required=True)
    ap.add_argument("--thickness", type=float, default=1.6, help="board thickness")
    ap.add_argument("--above", type=float, required=True, help="space needed above the board")
    ap.add_argument("--below", type=float, default=4, help="space below the board (standoff height)")
    ap.add_argument("--hole", type=numbers(2), action="append", default=[], metavar="X,Y", help="board mounting hole; repeat")
    ap.add_argument("--opening", type=opening, action="append", default=[], metavar="SIDE,CENTRE,Z,W,H",
                    help="connector opening: centre along that side and height above the board's top face; repeat")
    ap.add_argument("--wall", type=float, default=2)
    ap.add_argument("--clearance", type=float, default=0.5, help="gap around the board")
    ap.add_argument("--fit", type=float, default=0.3, help="gap between lid lip and walls")
    ap.add_argument("--board-step", help="STEP from kicad-cli, used for a real interference check")
    ap.add_argument("--out", required=True, help="output folder")
    a = ap.parse_args()
    if min(a.length, a.width) < 15 or min(a.above, a.below, a.thickness, a.wall) <= 0:
        ap.error("the board must be at least 15 x 15 mm, and heights and wall above zero")
    os.makedirs(a.out, exist_ok=True)

    V, box, cyl = App.Vector, Part.makeBox, Part.makeCylinder
    w, c, boss = a.wall, a.clearance, 7.0           # boss: lid screw post, M3 into 2.5 mm pilot
    x0, y0 = -c - boss, -c                          # inside corner; posts sit beyond the board ends
    il, iw = a.length + 2 * (c + boss), a.width + 2 * c
    ih = a.below + a.thickness + a.above
    lip = 2.0
    ih += lip                                       # lip never takes the space asked for above the board
    ztop = a.below + a.thickness

    base = box(il + 2 * w, iw + 2 * w, ih + w, V(x0 - w, y0 - w, -w))
    vertical = [e for e in base.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99]
    base = base.makeFillet(w, vertical)
    base = base.cut(box(il, iw, ih, V(x0, y0, 0)))
    posts = [(x0 + boss / 2, y0 + boss / 2), (x0 + il - boss / 2, y0 + boss / 2),
             (x0 + boss / 2, y0 + iw - boss / 2), (x0 + il - boss / 2, y0 + iw - boss / 2)]
    for px, py in posts:
        base = base.fuse(cyl(boss / 2, ih - lip, V(px, py, 0)))
        base = base.fuse(box(boss / 2, boss, ih - lip, V(x0 if px < a.length / 2 else px, py - boss / 2, 0)))
        base = base.cut(cyl(1.25, 10, V(px, py, ih - lip - 10)))
    for hx, hy in a.hole:                           # M2.5 screw into 2.0 mm pilot
        base = base.fuse(cyl(2.75, a.below, V(hx, hy, 0)))
        base = base.cut(cyl(1.0, a.below, V(hx, hy, 0)))
    warn = []
    for side, mid, z, ow, oh in a.opening:
        z0, deep = ztop + z, w + boss + c + 1
        if z0 + oh > ih - lip:
            warn.append(f"{side} opening reaches the lid lip: raise --above or lower the opening")
        if side in ("left", "right"):
            cutter = box(deep, ow, oh, V(x0 - w - 1 if side == "left" else x0 + il + w + 1 - deep, mid - ow / 2, z0))
            if mid - ow / 2 < y0 + boss or mid + ow / 2 > y0 + iw - boss:
                warn.append(f"{side} opening cuts into a lid screw post: move it or widen the case")
            else:
                warn.append(f"{side} connector sits {boss + c + w:.1f} mm behind the outside face; front or back is only {c + w:.1f} mm")
        else:
            cutter = box(ow, w + 2, oh, V(mid - ow / 2, y0 - w - 1 if side == "front" else y0 + iw - 1, z0))
        base = base.cut(cutter)
    base = base.removeSplitter()

    lid = box(il + 2 * w, iw + 2 * w, w, V(x0 - w, y0 - w, ih))
    lid = lid.makeFillet(w, [e for e in lid.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])
    f = a.fit
    ring = box(il - 2 * f, iw - 2 * f, lip - 0.2, V(x0 + f, y0 + f, ih - lip + 0.2))
    ring = ring.cut(box(il - 2 * f - 2 * boss, iw - 2 * f - 2 * w, lip, V(x0 + f + boss, y0 + f + w, ih - lip)))
    lid = lid.fuse(ring)
    for px, py in posts:
        lid = lid.cut(cyl(1.7, w + lip + 2, V(px, py, ih - lip - 1)))
    lid = lid.removeSplitter()

    board = box(a.length, a.width, a.thickness, V(0, 0, a.below))
    for hx, hy in a.hole:
        board = board.cut(cyl(1.35, a.thickness, V(hx, hy, a.below)))
    envelope = box(a.length, a.width, a.above, V(0, 0, ztop))

    bad = []

    def check(label, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'}  {label}{': ' + detail if detail else ''}")
        if not ok:
            bad.append(label)

    for name, s in (("base", base), ("lid", lid)):
        check(f"{name} is one closed solid", s.isValid() and len(s.Solids) == 1 and s.isClosed())
    check("lid and base do not overlap", base.common(lid).Volume < 0.01, f"{base.common(lid).Volume:.2f} mm3")
    clash = board.common(base).Volume + board.common(lid).Volume
    check("board fits", clash < 0.01, f"{clash:.2f} mm3 overlap")
    clash = envelope.common(base).Volume + envelope.common(lid).Volume
    check("space above the board is clear", clash < 0.01, f"{clash:.2f} mm3 overlap")

    doc = App.newDocument("Case")
    parts = [("Base", base), ("Lid", lid), ("Board", board)]
    if a.board_step:
        real = Part.read(a.board_step)
        pcb = max(real.Solids, key=lambda s: s.BoundBox.XLength * s.BoundBox.YLength).BoundBox
        check("board file matches the sizes given",
              abs(pcb.XLength - a.length) < 0.2 and abs(pcb.YLength - a.width) < 0.2,
              f"{pcb.XLength:.1f} x {pcb.YLength:.1f} mm")
        real.translate(V(-pcb.XMin, -pcb.YMin, a.below - pcb.ZMin))
        clash = sum(real.common(s).Volume for s in (base, lid))
        check("real board and parts clear the case", clash < 0.01, f"{clash:.2f} mm3 overlap")
        parts[2] = ("Board", real)
    for name, s in parts:
        doc.addObject("Part::Feature", name).Shape = s
    doc.recompute()
    doc.saveAs(os.path.join(os.path.abspath(a.out), "case.FCStd"))

    for name, s in (("base", base), ("lid", lid)):
        step, stl = (os.path.join(a.out, f"{name}.{e}") for e in ("step", "stl"))
        s.exportStep(step)
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.3).write(stl)
        back, mesh = Part.read(step), Mesh.Mesh(stl)
        check(f"{name}.step reads back the same", abs(back.Volume - s.Volume) < 0.001 * s.Volume)
        check(f"{name}.stl is watertight", mesh.isSolid() and abs(mesh.Volume - s.Volume) < 0.01 * s.Volume)

    b = base.fuse(lid).BoundBox
    print(f"Outside size {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f} mm; "
          f"plastic {(base.Volume + lid.Volume) / 1000:.1f} cm3")
    for m in warn:
        print("CHECK", m)
    print("Fasteners: 4 x M3 self-tapping for the lid, M2.5 for the board. Print the lid flat side down.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
