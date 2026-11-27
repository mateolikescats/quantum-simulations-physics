"""Figuras y GIFs del caso R_int_var: barrera central superelíptica de exponente r.

Lee las tablas en ../data/r{r}_xi{xi}.txt (exportadas de COMSOL) y genera:
  figs/  espectros, comparaciones entre r, potencial, resumen del estado base
  gifs/  animaciones del cambio con r y con el radio interno a
  (los espectros del informe y de R_int_var se exportan con el plotter HTML, ver make_gifs.py)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm, hsv_to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.animation import FuncAnimation, PillowWriter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
FIGS = os.path.join(HERE, "figs")
GIFS = os.path.join(HERE, "gifs")
os.makedirs(FIGS, exist_ok=True)
os.makedirs(GIFS, exist_ok=True)

RS = [2, 3, 4]
XIS = [2.5, 5, 7.5, 10]
NSTATES = 20

# --- Parámetros del modelo (dmodel.xml) ---
V0 = 228.0                     # meV
R1, R2, R3 = 10.0, 16.0, 24.0  # nm
A_REG = 0.2                    # nm
KC = 1439.964547 / 12.5        # e^2/(4 pi eps0 eps_r) en meV nm, eps_r = 12.5 (Coulomb donador-electrón)
AMAX = {2: 9.9, 3: 8.6, 4: 8.1}

# --- Estilo ---
INK, INK2, MUTED, GRID = "#1f2328", "#57606a", "#8c959f", "#e6e8eb"
RCOL = {2: "#2a78d6", 3: "#eb6834", 4: "#1baf7a"}   # slots categóricos 1-3 (validados)
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "savefig.facecolor": "white", "figure.facecolor": "white",
    "legend.frameon": False,
})

# Paleta de estados del plotter HTML (BASE_COLORS + hsl(i*47, 62%, 42%))
BASE = ['#1D5B9E', '#C8872B', '#1F8A70', '#B23A48', '#7B4B94', '#3E7CB1']


def hsl(h, s, l):
    c = (1 - abs(2 * l - 1)) * s
    hp = (h % 360) / 60
    x = c * (1 - abs(hp % 2 - 1))
    r, g, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(hp) % 6]
    m = l - c / 2
    return (r + m, g + m, b + m)


def state_color(i):
    return BASE[i] if i < len(BASE) else hsl(i * 47, 0.62, 0.42)


def state_label(i):
    return "State 1 (ground)" if i == 0 else f"State {i + 1}"


def xi_s(xi):
    return f"{xi:g}"


# --- Datos ---
def load(r, xi):
    """Devuelve a (nA,) y E (nA, 20) en meV, estados ordenados por energía."""
    d = np.loadtxt(os.path.join(DATA, f"r{r}_xi{xi_s(xi)}.txt"), comments="%")
    ecol = 2 if d.shape[1] == 4 else 3      # tablas del XML: 4 columnas; exportadas: 7
    a_all = np.round(d[:, 0], 6)
    av = np.unique(a_all)
    av = av[av < R1 - 1e-9]                 # a = 10 nm cierra el anillo 1 (sin sentido físico)
    E = np.full((len(av), NSTATES), np.nan)
    for k, a in enumerate(av):
        e = np.sort(d[a_all == a, ecol])[:NSTATES] * 1e3
        E[k, :len(e)] = e
    return av, E


DATA_ALL = {}
for r in RS:
    for xi in XIS:
        f = os.path.join(DATA, f"r{r}_xi{xi_s(xi)}.txt")
        if os.path.exists(f):
            DATA_ALL[(r, xi)] = load(r, xi)
print("tablas cargadas:", sorted(DATA_ALL))


# --- Potencial ---
def confinement(X, Y, a, r):
    """Potencial de confinamiento (meV): 0 en los anillos, V0 en las barreras (sin donadores)."""
    rho2 = X ** 2 + Y ** 2
    se = (np.abs(X) / a) ** r + (np.abs(Y) / a) ** r
    ring1 = (se >= 1) & (rho2 <= R1 ** 2)
    ring2 = (rho2 >= R2 ** 2) & (rho2 <= R3 ** 2)
    return np.where(ring1 | ring2, 0.0, V0)


def potential(X, Y, a, r, xi):
    """Energía potencial total del electrón (meV): confinamiento + dos donadores en (±xi/2, 0)."""
    x0 = xi / 2
    return (confinement(X, Y, a, r) - KC / np.sqrt((X - x0) ** 2 + Y ** 2 + A_REG ** 2)
            - KC / np.sqrt((X + x0) ** 2 + Y ** 2 + A_REG ** 2))


def superellipse(a, r, n=400):
    s = np.linspace(0, 2 * np.pi, n)
    return a * np.sign(np.cos(s)) * np.abs(np.cos(s)) ** (2 / r), a * np.sign(np.sin(s)) * np.abs(np.sin(s)) ** (2 / r)


# Divergente: naranja (pozos de Coulomb, V<0) - neutro (anillo, V=0) - azul (barrera V0)
CMAP = LinearSegmentedColormap.from_list("vdiv", ["#a8431b", "#eb6834", "#f6c3a8", "#f4f3f0", "#9ec5f4", "#2a78d6", "#0d366b"])
VNORM = TwoSlopeNorm(vmin=-200, vcenter=0, vmax=V0)
L_MAP = 26.0
_g = np.linspace(-L_MAP, L_MAP, 521)
GX, GY = np.meshgrid(_g, _g)


def draw_map(ax, a, r, xi, zoom=L_MAP, cbar=False, title=None):
    """Mapa del confinamiento (azul: barrera V0, claro: anillos) con los donadores marcados."""
    V = confinement(GX, GY, a, r)
    im = ax.imshow(V, extent=[-L_MAP, L_MAP, -L_MAP, L_MAP], origin="lower", cmap=CMAP, norm=VNORM, interpolation="bilinear")
    sx, sy = superellipse(a, r)
    ax.plot(sx, sy, color=INK, lw=0.8)
    for R in (R1, R2, R3):
        t = np.linspace(0, 2 * np.pi, 300)
        ax.plot(R * np.cos(t), R * np.sin(t), color=INK, lw=0.5, alpha=0.6)
    ax.plot([-xi / 2, xi / 2], [0, 0], "o", ms=6, mfc="#eb6834", mec="white", mew=1.0)
    ax.set_xlim(-zoom, zoom); ax.set_ylim(-zoom, zoom)
    ax.set_aspect("equal"); ax.grid(False)
    ax.set_xlabel("x (nm)"); ax.set_ylabel("y (nm)")
    if title:
        ax.set_title(title, fontsize=10)
    if cbar:
        cb = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
        cb.set_label("V (meV)")
        cb.outline.set_visible(False)
    return im


def spectrum(ax, r, xi, lw=1.6, legend=True, ylim=(-50, 200)):
    a, E = DATA_ALL[(r, xi)]
    for i in range(NSTATES):
        ax.plot(a, E[:, i], color=state_color(i), lw=lw, solid_capstyle="round")
    ax.set_xlim(0, 10)
    ax.set_ylim(*ylim)
    ax.set_xlabel("Radius Inner Ring (nm)")
    ax.set_ylabel("Energy (meV)")
    if legend:
        h = [Line2D([], [], marker="o", ls="", ms=9, mfc=state_color(i), mec="none", label=state_label(i)) for i in range(NSTATES)]
        ax.legend(handles=h, loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=9, handletextpad=0.3, labelspacing=0.55)


# ===== 1) Espectros individuales (estilo del plotter) =====
def fig_spectra():
    for (r, xi) in DATA_ALL:
        fig, ax = plt.subplots(figsize=(13.2, 6.96), dpi=150)
        spectrum(ax, r, xi)
        a, _ = DATA_ALL[(r, xi)]
        ax.set_xlim(a[0], a[-1])
        ttl = f"Donor-Pair Energy Levels vs. Radius Inner Ring (ξ = {xi_s(xi)} nm) (r = {r})"
        ax.set_title(ttl, family="DejaVu Sans Mono", fontsize=14, pad=12)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGS, f"spec_r{r}_xi{xi_s(xi)}.png"), dpi=150)
        plt.close(fig)


# ===== 2) Comparación entre r para una misma separación =====
def fig_compare():
    for xi in XIS:
        rs = [r for r in RS if (r, xi) in DATA_ALL]
        fig, axs = plt.subplots(1, len(rs), figsize=(4.4 * len(rs) + 1.6, 4.6), sharey=True, dpi=150)
        for k, (ax, r) in enumerate(zip(np.atleast_1d(axs), rs)):
            spectrum(ax, r, xi, lw=1.3, legend=(k == len(rs) - 1))
            ax.axvline(AMAX[r], color=MUTED, lw=0.8, ls=":")
            ax.set_title(f"r = {r}", fontsize=11)
            if k:
                ax.set_ylabel("")
        fig.suptitle(f"Espectro vs. radio interno, ξ = {xi_s(xi)} nm", fontweight="bold", color=INK)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGS, f"cmp_xi{xi_s(xi)}.png"))
        plt.close(fig)

        # Cuatro estados más bajos, un panel por estado, r como color
        fig, axs = plt.subplots(2, 2, figsize=(10, 6.4), sharex=True, dpi=150)
        for i, ax in enumerate(axs.flat):
            for r in rs:
                a, E = DATA_ALL[(r, xi)]
                ax.plot(a, E[:, i], color=RCOL[r], lw=2, label=f"r = {r}")
            ax.set_title(f"E{i + 1}", fontsize=10, loc="left")
            ax.set_xlim(0, 10)
            if i >= 2:
                ax.set_xlabel("Radio interno a (nm)")
            if i % 2 == 0:
                ax.set_ylabel("Energía (meV)")
        axs[0, 0].legend(loc="lower right")
        fig.suptitle(f"Cuatro estados más bajos, ξ = {xi_s(xi)} nm", fontweight="bold", color=INK)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGS, f"low_xi{xi_s(xi)}.png"))
        plt.close(fig)


# ===== 3) Potencial para cada separación =====
A_POT = 6.0


def fig_potential():
    s = np.linspace(-14, 14, 2801)
    for xi in XIS:
        fig = plt.figure(figsize=(12, 7.6), dpi=150)
        gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1], hspace=0.32, wspace=0.28)
        for k, r in enumerate(RS):
            ax = fig.add_subplot(gs[0, k])
            draw_map(ax, A_POT, r, xi, zoom=14, title=f"r = {r}")
        fig.legend(handles=[Patch(color=CMAP(VNORM(V0)), label=f"Barrera, V = V0 = {V0:g} meV"),
                            Patch(facecolor=CMAP(VNORM(0)), edgecolor=MUTED, label="Anillos, V = 0"),
                            Line2D([], [], marker="o", ls="", ms=7, mfc="#eb6834", mec="white", label="Donadores")],
                   loc="upper center", bbox_to_anchor=(0.5, 0.955), ncol=3, fontsize=9)

        ax = fig.add_subplot(gs[1, 0:2])
        for r in RS:
            Vd = confinement(s / np.sqrt(2), s / np.sqrt(2), A_POT, r)
            ax.plot(s, Vd, color=RCOL[r], lw=2, label=f"r = {r}  (borde en {A_POT * 2 ** (0.5 - 1 / r):.2f} nm)")
        ax.set_xlabel("Distancia al centro sobre la diagonal x = y (nm)")
        ax.set_ylabel("V (meV)")
        ax.set_ylim(-20, 260); ax.set_xlim(-14, 14)
        ax.set_title(f"Confinamiento sobre la diagonal, a = {A_POT:g} nm", fontsize=10, loc="left")
        ax.legend(loc="center", fontsize=8.5, bbox_to_anchor=(0.5, 0.45))

        ax = fig.add_subplot(gs[1, 2])
        Vc = confinement(s, 0 * s, A_POT, 2)
        ax.fill_between(s, 0, Vc, color=CMAP(VNORM(70)), lw=0, label="Confinamiento")
        ax.plot(s, np.clip(potential(s, 0 * s, A_POT, 2, xi), -300, None), color=INK, lw=1.4, label="Con donadores")
        ax.set_xlabel("x (nm), y = 0")
        ax.set_ylim(-300, 260); ax.set_xlim(-14, 14)
        ax.set_title(f"Eje x, a = {A_POT:g} nm (igual para todo r)", fontsize=10, loc="left")
        ax.legend(loc="lower right", fontsize=8.5)
        fig.suptitle(f"Energía potencial, ξ = {xi_s(xi)} nm (donadores en x = ±{xi / 2:g} nm)", fontweight="bold", color=INK, y=1.0)
        fig.savefig(os.path.join(FIGS, f"pot_xi{xi_s(xi)}.png"), bbox_inches="tight")
        plt.close(fig)


def fig_geometry():
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.3), dpi=150)
    t = np.linspace(0, 2 * np.pi, 400)
    for ax, a in zip(axs, [3, 6, 8]):
        for r in RS:
            sx, sy = superellipse(a, r)
            ax.plot(sx, sy, color=RCOL[r], lw=2, label=f"r = {r}")
        ax.plot(R1 * np.cos(t), R1 * np.sin(t), color=INK, lw=1)
        ax.set_aspect("equal"); ax.set_xlim(-11, 11); ax.set_ylim(-11, 11)
        ax.set_title(f"a = {a} nm", fontsize=10)
        ax.set_xlabel("x (nm)")
    axs[0].set_ylabel("y (nm)")
    axs[0].legend(loc="lower left", fontsize=8.5)
    fig.suptitle("Borde de la barrera central |x/a|^r + |y/a|^r = 1 dentro del anillo de radio 10 nm", fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "geometria_r.png"))
    plt.close(fig)


# ===== 4) Resumen del estado base y del desdoblamiento =====
def fig_summary():
    for key, fn, ylab, ttl in [(0, "ground_all.png", "E1 (meV)", "Estado base E1 vs. radio interno"),
                               (1, "split_all.png", "E2 − E1 (meV)", "Desdoblamiento E2 − E1 vs. radio interno")]:
        fig, axs = plt.subplots(2, 2, figsize=(10, 6.6), sharex=True, dpi=150)
        for ax, xi in zip(axs.flat, XIS):
            for r in RS:
                if (r, xi) not in DATA_ALL:
                    continue
                a, E = DATA_ALL[(r, xi)]
                y = E[:, 0] if key == 0 else E[:, 1] - E[:, 0]
                ax.plot(a, y, color=RCOL[r], lw=2, label=f"r = {r}")
            ax.set_title(f"ξ = {xi_s(xi)} nm", fontsize=10, loc="left")
            ax.set_xlim(0, 10)
            if key == 1:
                ax.set_yscale("log")
        for ax in axs[1]:
            ax.set_xlabel("Radio interno a (nm)")
        for ax in axs[:, 0]:
            ax.set_ylabel(ylab)
        axs[0, 0].legend(loc="best")
        fig.suptitle(ttl, fontweight="bold", color=INK)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGS, fn))
        plt.close(fig)


# ===== 5) GIFs =====
def gif_r_cycle(xi):
    """Para una separación fija, alterna r = 2 → 3 → 4: potencial (a = 6 nm) + espectro."""
    fig = plt.figure(figsize=(12, 4.8), dpi=90)
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 2.1], wspace=0.22)
    axm, axs = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    rs = [r for r in RS if (r, xi) in DATA_ALL]

    def frame(k):
        r = rs[k % len(rs)]
        axm.clear(); axs.clear()
        draw_map(axm, A_POT, r, xi, zoom=14, title=f"Potencial, a = {A_POT:g} nm")
        spectrum(axs, r, xi, lw=1.4, legend=False)
        axs.axvline(A_POT, color=MUTED, lw=0.8, ls=":")
        axs.set_title(f"Espectro, ξ = {xi_s(xi)} nm", fontsize=10)
        fig.suptitle(f"r = {r}", fontweight="bold", color=RCOL[r], fontsize=15)
        return []

    ani = FuncAnimation(fig, frame, frames=len(rs), blit=False)
    ani.save(os.path.join(GIFS, f"cambio_r_xi{xi_s(xi)}.gif"), writer=PillowWriter(fps=0.7))
    plt.close(fig)


def gif_a_sweep(xi):
    """Barrido en a: columnas r = 2, 3, 4; arriba el potencial, abajo el espectro con el cursor en a."""
    rs = [r for r in RS if (r, xi) in DATA_ALL]
    fig = plt.figure(figsize=(13, 7.4), dpi=80)
    gs = fig.add_gridspec(2, len(rs), height_ratios=[1, 1.05], hspace=0.3, wspace=0.25)
    axm = [fig.add_subplot(gs[0, k]) for k in range(len(rs))]
    axs = [fig.add_subplot(gs[1, k]) for k in range(len(rs))]
    for k, r in enumerate(rs):
        spectrum(axs[k], r, xi, lw=1.1, legend=False)
        axs[k].set_title(f"r = {r}", fontsize=10, color=RCOL[r])
        if k:
            axs[k].set_ylabel("")
    cursors = [ax.axvline(0, color=INK, lw=1) for ax in axs]
    dots = [ax.scatter([], [], s=14, color=INK, zorder=5) for ax in axs]
    gdots = [ax.scatter([], [], s=60, color=state_color(0), edgecolor="white", linewidth=1.2, zorder=6) for ax in axs]
    a_frames = np.round(np.arange(0.2, 9.81, 0.2), 1)

    def frame(a):
        for k, r in enumerate(rs):
            ar, E = DATA_ALL[(r, xi)]
            aa = min(a, ar[-1])
            axm[k].clear()
            draw_map(axm[k], aa, r, xi, zoom=14, title=f"r = {r}, a = {aa:.1f} nm" + ("  (máx.)" if a > ar[-1] else ""))
            j = np.argmin(np.abs(ar - aa))
            cursors[k].set_xdata([ar[j], ar[j]])
            dots[k].set_offsets(np.c_[np.full(NSTATES, ar[j]), E[j]])
            gdots[k].set_offsets([[ar[j], E[j, 0]]])
        fig.suptitle(f"Barrido del radio interno, ξ = {xi_s(xi)} nm", fontweight="bold", color=INK)
        return []

    ani = FuncAnimation(fig, frame, frames=a_frames, blit=False)
    ani.save(os.path.join(GIFS, f"barrido_a_xi{xi_s(xi)}.gif"), writer=PillowWriter(fps=5))
    plt.close(fig)


if __name__ == "__main__":
    import sys
    what = sys.argv[1:] or ["figs", "gifs"]
    if "figs" in what:
        fig_geometry(); fig_compare(); fig_potential(); fig_summary()
        print("figuras listas")
    if "gifs" in what:
        for xi in XIS:
            gif_r_cycle(xi)
            gif_a_sweep(xi)
            print("gifs ξ =", xi)
