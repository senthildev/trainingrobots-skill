#!/usr/bin/env python3
"""Draw a straight-tuck folding carton as an SVG in millimetres.

Sizes are the internal space needed. For mock-ups: the carton supplier's
dieline replaces this one for production.
"""
import argparse
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--length", type=float, required=True, help="front panel width, mm")
    ap.add_argument("--width", type=float, required=True, help="depth, front to back, mm")
    ap.add_argument("--height", type=float, required=True, help="mm")
    ap.add_argument("--board", type=float, default=0.5, help="board thickness, mm")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if min(a.length, a.width, a.height) < 15 or not 0 < a.board <= 1.5:
        sys.exit("Each side must be at least 15 mm and the board 1.5 mm or thinner. Use a corrugated mailer for thicker board.")

    t = a.board
    L, W, H = a.length + 2 * t, a.width + 2 * t, a.height + 2 * t
    glue = min(15.0, W * 0.8)
    tuck = min(18.0, W * 0.6)
    dust = min(W * 0.7, L / 2 - 1)          # opposite dust flaps must not collide
    m = 12.0                                # page margin
    x = [m + glue]                          # crease positions
    for w in (L, W, L, W - t):              # last panel narrower so the glued edge stays inside
        x.append(x[-1] + w)
    top = m + W + tuck
    bot = top + H
    page_w, page_h = x[-1] + m, bot + W + tuck + m
    cut, crease = [], []

    def path(points):
        cut.append("M" + " L".join(f"{px:.2f},{py:.2f}" for px, py in points))

    def fold(x1, y1, x2, y2):
        crease.append(f"M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}")

    # Glue flap, joined to the back panel
    path([(x[0], top), (x[0] - glue, top + 4), (x[0] - glue, bot - 4), (x[0], bot)])
    for c in x[:4]:
        fold(c, top, c, bot)
    path([(x[4], top), (x[4], bot)])
    # Front panel: open edge at both ends, with a thumb notch at the top
    mid, n = (x[2] + x[3]) / 2, min(8.0, L / 5)
    cut.append(f"M{x[2]:.2f},{top:.2f} L{mid - n:.2f},{top:.2f} A{n:.2f},{n:.2f} 0 0 0 {mid + n:.2f},{top:.2f} L{x[3]:.2f},{top:.2f}")
    path([(x[2], bot), (x[3], bot)])
    for edge, s in ((top, -1), (bot, 1)):
        # Lid and tuck flap, on the back panel
        l, r, yl, yt = x[0], x[1], edge + s * W, edge + s * (W + tuck)
        path([(l, edge), (l + t, edge + s * 1), (l + t, yl), (l + t + 4, yt), (r - t - 4, yt), (r - t, yl), (r - t, edge + s * 1), (r, edge)])
        fold(l, edge, r, edge)
        fold(l + t, yl, r - t, yl)
        # Dust flaps, on both side panels
        for p, q in ((x[1], x[2]), (x[3], x[4])):
            path([(p, edge), (p + 1, edge + s * 3), (p + 4, edge + s * dust), (q - 4, edge + s * dust), (q - 1, edge + s * 3), (q, edge)])
            fold(p, edge, q, edge)

    names = (("BACK", x[0], x[1]), ("SIDE", x[1], x[2]), ("FRONT", x[2], x[3]), ("SIDE", x[3], x[4]))
    label = min(6.0, W / 6)
    texts = "".join(f'<text x="{(p + q) / 2:.2f}" y="{(top + bot) / 2:.2f}">{n_}</text>' for n_, p, q in names)
    panels = [(n_, p, top, q, bot) for n_, p, q in names]
    panels += [("TOP", x[0] + t, top - W, x[1] - t, top), ("BASE", x[0] + t, bot, x[1] - t, bot + W)]
    # Text-safe boxes: 3 mm inside each edge, and clear of the thumb notch on the front
    boxes = [(n_, p + 3, y1 + 3 + (n if n_ == "FRONT" else 0), q - 3, y2 - 3) for n_, p, y1, q, y2 in panels]
    safe = "".join(f'<rect x="{p:.2f}" y="{y1:.2f}" width="{q - p:.2f}" height="{y2 - y1:.2f}"/>' for _, p, y1, q, y2 in boxes)
    texts += "".join(f'<text x="{(p + q) / 2:.2f}" y="{(y1 + y2) / 2:.2f}">{n_}</text>' for n_, p, y1, q, y2 in panels[4:])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{page_w:.2f}mm" height="{page_h:.2f}mm" viewBox="0 0 {page_w:.2f} {page_h:.2f}">
<rect id="page" width="100%" height="100%" fill="#fff"/>
<g id="BLEED" inkscape:groupmode="layer" inkscape:label="BLEED 3 mm (do not print)" fill="none" stroke="#ffd9df" stroke-width="6" stroke-linejoin="round"><path d="{' '.join(cut)}"/></g>
<g id="ARTWORK" inkscape:groupmode="layer" inkscape:label="ARTWORK"/>
<g id="SAFE-AREA" inkscape:groupmode="layer" inkscape:label="SAFE-AREA (do not print)" fill="none" stroke="#2a9d4a" stroke-width="0.2" stroke-dasharray="1 1">{safe}</g>
<g id="CREASE" inkscape:groupmode="layer" inkscape:label="CREASE (do not print)" fill="none" stroke="#0068d6" stroke-width="0.35" stroke-dasharray="3 1.5"><path d="{' '.join(crease)}"/></g>
<g id="CUT" inkscape:groupmode="layer" inkscape:label="CUT (do not print)" fill="none" stroke="#d6002a" stroke-width="0.35"><path d="{' '.join(cut)}"/></g>
<g id="LABELS" inkscape:groupmode="layer" inkscape:label="LABELS (do not print)" font-family="Helvetica,Arial,sans-serif" font-size="{label:.2f}" text-anchor="middle" fill="#666">{texts}</g>
</svg>
'''
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {a.out}: flat sheet {page_w - 2 * m:.0f} x {page_h - 2 * m:.0f} mm. Red = cut, blue = crease, green = safe area, pink = bleed.")
    print("Text-safe boxes in SVG mm (x, y, width, height). TOP reads upside down in the flat view:")
    for n_, p, y1, q, y2 in boxes:
        print(f"  {n_:<6}{p:8.1f}{y1:8.1f}{q - p:8.1f}{y2 - y1:8.1f}")
    print("Print at 100% scale and test the fold with the real product before using it.")


if __name__ == "__main__":
    main()
