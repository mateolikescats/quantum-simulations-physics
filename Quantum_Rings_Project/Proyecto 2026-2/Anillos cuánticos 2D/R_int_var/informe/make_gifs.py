"""GIFs armados con los PNG del plotter HTML (plotter_png/frame_r{r}_xi{xi}.png, ejes fijos
x = 0.1–9.9 nm, y = -50–200 meV), para que todos los cuadros sean comparables.

  gifs/cambio_r_xi{xi}.gif   alterna r = 2 → 3 → 4 a separación fija
  gifs/barrido_a_xi{xi}.gif  barre a: potencial (izquierda) y espectro del plotter con cursor (derecha)
"""
import io
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from make_figs import DATA_ALL, RS, XIS, HERE, xi_s, draw_map, state_color

PNG = os.path.join(HERE, "plotter_png")
GIFS = os.path.join(HERE, "gifs")
os.makedirs(GIFS, exist_ok=True)

# Área de datos de los PNG exportados (1100x580 a escala 3x), medida sobre los ejes
L, R, T, B = 184, 2878, 111, 1576
X0, X1, Y0, Y1 = 0.1, 9.9, -50.0, 200.0


def to_px(a, E):
    return L + (a - X0) / (X1 - X0) * (R - L), T + (Y1 - E) / (Y1 - Y0) * (B - T)


def font(size):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def frame_path(r, xi):
    return os.path.join(PNG, f"frame_r{r}_xi{xi_s(xi)}.png")


def available(xi):
    return [r for r in RS if (r, xi) in DATA_ALL and os.path.exists(frame_path(r, xi))]


def gif_palette(sample):
    """Paleta común: los 20 colores exactos de los estados, grises, el mapa de potencial y el resto
    adaptado a un cuadro de muestra."""
    from make_figs import CMAP, NSTATES
    cols = [tuple(int(round(255 * c)) for c in matplotlib.colors.to_rgb(state_color(i))) for i in range(NSTATES)]
    cols += [(int(v), int(v), int(v)) for v in np.linspace(0, 255, 24)]
    cols += [tuple(int(255 * c) for c in CMAP(t)[:3]) for t in np.linspace(0, 1, 48)]
    extra = sample.convert("RGB").quantize(colors=256 - len(cols), method=Image.Quantize.MEDIANCUT).getpalette()
    flat = [v for c in cols for v in c] + extra[:3 * (256 - len(cols))]
    pimg = Image.new("P", (1, 1))
    pimg.putpalette(flat + [0] * (768 - len(flat)))
    return pimg


def save_gif(frames, path, ms):
    pimg = gif_palette(frames[len(frames) // 2])
    pal = [f.convert("RGB").quantize(palette=pimg, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=ms, loop=0, optimize=False)


def gif_cambio_r(xi, scale=0.5):
    rs = available(xi)
    frames = []
    for r in rs:
        im = Image.open(frame_path(r, xi)).convert("RGB")
        frames.append(im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS))
    save_gif(frames, os.path.join(GIFS, f"cambio_r_xi{xi_s(xi)}.gif"), 1600)


def potential_tile(a, r, xi, size):
    fig, ax = plt.subplots(figsize=(4, 4), dpi=size / 4)
    draw_map(ax, a, r, xi, zoom=14, title=f"Potencial, r = {r}, a = {a:.1f} nm")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB").resize((size, size), Image.LANCZOS)


def gif_barrido_a(xi, step=0.2, out_scale=0.3):
    rs = available(xi)
    bases = {r: Image.open(frame_path(r, xi)).convert("RGB") for r in rs}
    W, H = bases[rs[0]].size
    tile = H
    f_big = font(44)
    frames = []
    for a in np.round(np.arange(0.2, 9.81, step), 1):
        canvas = Image.new("RGB", (tile + W, H * len(rs)), "white")
        for k, r in enumerate(rs):
            ar, E = DATA_ALL[(r, xi)]
            j = int(np.argmin(np.abs(ar - min(a, ar[-1]))))
            aa = ar[j]
            canvas.paste(potential_tile(aa, r, xi, tile), (0, k * H))
            im = bases[r].copy()
            d = ImageDraw.Draw(im)
            x, _ = to_px(aa, 0)
            d.line([(x, T), (x, B)], fill=(31, 35, 40), width=8)
            for i in range(E.shape[1]):
                if np.isfinite(E[j, i]) and Y0 <= E[j, i] <= Y1:
                    _, y = to_px(aa, E[j, i])
                    rad = 30 if i == 0 else 15
                    col = tuple(int(255 * c) for c in matplotlib.colors.to_rgb(state_color(i)))
                    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col, outline="white", width=4)
            if a > ar[-1] + 1e-9:
                d.text((x + 30, T + 30), f"a máx = {ar[-1]:.1f} nm", fill=(87, 96, 106), font=f_big)
            canvas.paste(im, (tile, k * H))
        frames.append(canvas.resize((int(canvas.width * out_scale), int(canvas.height * out_scale)), Image.LANCZOS))
    save_gif(frames, os.path.join(GIFS, f"barrido_a_xi{xi_s(xi)}.gif"), 220)


if __name__ == "__main__":
    import sys
    xis = [float(v) for v in sys.argv[1:]] or XIS
    for xi in xis:
        gif_cambio_r(xi)
        gif_barrido_a(xi)
        print("GIFs ξ =", xi_s(xi), "r =", available(xi))
