"""Métricas por (r, xi) y tablas LaTeX para el informe (tablas_*.tex)."""
import os
import numpy as np
from math import gamma
from make_figs import DATA_ALL, RS, XIS, HERE, xi_s


def area(a, r):
    """Área de la superelipse |x/a|^r + |y/a|^r <= 1."""
    return 4 * a * a * gamma(1 + 1 / r) ** 2 / gamma(1 + 2 / r)


def metrics(r, xi, tol=0.5):
    a, E = DATA_ALL[(r, xi)]
    plateau = E[-1, 0]
    k = int(np.argmax(np.abs(E[:, 0] - plateau) < tol))   # primer a con E1 en la meseta del anillo 2
    m = (a > 1) & (a < 3)
    slope = np.polyfit(a[m], E[m, 0], 1)[0]
    i3 = np.argmin(np.abs(a - 3.0))
    return dict(E01=E[0, 0], E1_3=E[i3, 0], slope=slope, astar=a[k], Astar=area(a[k], r),
                plateau=plateau, gap=E[-1, 1] - E[-1, 0], amax=a[-1])


M = {key: metrics(*key) for key in DATA_ALL}

if __name__ == "__main__":
    for key in sorted(M):
        print(key, {k: round(v, 3) for k, v in M[key].items()})
    for xi in XIS:
        rows = []
        for r in RS:
            if (r, xi) not in M:
                continue
            m = M[(r, xi)]
            rows.append(f"{r} & {m['E01']:.2f} & {m['E1_3']:.2f} & {m['slope']:.1f} & {m['astar']:.1f} & {m['Astar']:.0f} & {m['plateau']:.2f} & {m['amax']:.1f} \\\\")
        with open(os.path.join(HERE, f"tabla_xi{xi_s(xi)}.tex"), "w") as f:
            f.write("\n".join(rows) + "\n")
