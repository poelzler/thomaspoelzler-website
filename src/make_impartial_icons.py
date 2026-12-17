#!/usr/bin/env python3
"""Favicon der IMPARTIAL-Seite (msca-impartial.eu): Waage der Gerechtigkeit, stilisiert nach dem Titelbild
(Justitia mit schräg hängender Waage und runden Schalen), weiß auf der Akzentfarbe der Seite.

Schreibt nach src/assets/impartial/img/:
  favicon.svg           Vorlage (für Browser mit SVG-Unterstützung und Google)
  favicon.ico           16, 32 und 48 px (Standardadresse /favicon.ico)
  apple-touch-icon.png  180 px, Vollfläche ohne Rundung (iPhone/iPad legen die Rundung selbst an)

Aufruf: python3 src/make_impartial_icons.py   (braucht rsvg-convert aus librsvg)
Geometrie anpassen: Parameter von svg() ändern und das Skript neu laufen lassen.
"""
import math
import os
import struct
import subprocess

ACCENT = "#938965"   # --accent in assets/impartial/css/impartial.css
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "impartial", "img")


def n(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def svg(theta=16, half_beam=17.5, drop=14.0, pan=8.0, pivot_y=20.0, shift=0.75, beam=3.8, string=2.0,
        post=3.8, finial_r=3.4, finial_y=11.5, hub_r=3.6, base=(20, 50, 24, 4.4), full_bleed=False, scale=1.0):
    """Waage auf 64 x 64: Balken um theta Grad geneigt (links oben, wie im Titelbild), Schalen als Halbkreise an
    dreieckigen Schnüren, Ständer mit Knauf und Fuß. full_bleed/scale: Fassung für das iPhone-Symbol."""
    t = math.radians(theta)
    dx, dy = half_beam * math.cos(t), half_beam * math.sin(t)
    ax, ay = 32 - dx, pivot_y - dy      # linkes Balkenende (oben)
    bx, by = 32 + dx, pivot_y + dy      # rechtes Balkenende (unten)
    base_x, base_y, base_w, base_h = base
    if scale == 1.0:
        tr = "translate(0 %s)" % n(shift)
    else:                                # um die Mitte verkleinern, damit Ränder frei bleiben
        tr = "translate(32 32) scale(%s) translate(-32 %s)" % (n(scale), n(shift - 32))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">',
         '<title>Scales of justice</title>',
         '<rect width="64" height="64"%s fill="%s"/>' % ("" if full_bleed else ' rx="14"', ACCENT),
         '<g fill="#fff" transform="%s">' % tr,
         '<rect x="%s" y="%s" width="%s" height="%s"/>' % (n(32 - post / 2), n(finial_y), n(post), n(base_y - finial_y)),
         '<circle cx="32" cy="%s" r="%s"/>' % (n(finial_y), n(finial_r)),
         '<rect x="%s" y="%s" width="%s" height="%s" rx="%s"/>' % (n(base_x), n(base_y), n(base_w), n(base_h), n(base_h / 2)),
         '<g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">',
         '<path d="M%s %sL%s %s" stroke-width="%s"/>' % (n(ax), n(ay), n(bx), n(by), n(beam))]
    for cx, cy in ((ax, ay), (bx, by)):
        o.append('<path d="M%s %sL%s %sL%s %s" stroke-width="%s"/>' % (
            n(cx - pan), n(cy + drop), n(cx), n(cy), n(cx + pan), n(cy + drop), n(string)))
    o.append('</g>')
    for cx, cy in ((ax, ay), (bx, by)):
        o.append('<path d="M%s %sA%s %s 0 0 0 %s %sZ"/>' % (n(cx - pan), n(cy + drop), n(pan), n(pan), n(cx + pan), n(cy + drop)))
    o.append('<circle cx="32" cy="%s" r="%s"/>' % (n(pivot_y), n(hub_r)))
    o.append('</g>')
    o.append('</svg>')
    return "\n".join(o) + "\n"


def render(svg_text, size):
    """PNG-Bytes (mit Transparenz) in der gewünschten Kantenlänge."""
    return subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)], input=svg_text.encode(),
                          capture_output=True, check=True).stdout


def ico(frames):
    """ICO-Datei aus PNG-Bildern [(größe, png_bytes), ...]."""
    head = struct.pack("<HHH", 0, 1, len(frames))
    offset = 6 + 16 * len(frames)
    entries, data = b"", b""
    for size, png in frames:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    return head + entries + data


def main():
    favicon = svg()
    with open(os.path.join(OUT, "favicon.svg"), "w") as fh:
        fh.write(favicon)
    with open(os.path.join(OUT, "favicon.ico"), "wb") as fh:
        fh.write(ico([(s, render(favicon, s)) for s in (16, 32, 48)]))
    with open(os.path.join(OUT, "apple-touch-icon.png"), "wb") as fh:
        fh.write(render(svg(full_bleed=True, scale=0.86), 180))
    print("geschrieben nach", OUT)


if __name__ == "__main__":
    main()
