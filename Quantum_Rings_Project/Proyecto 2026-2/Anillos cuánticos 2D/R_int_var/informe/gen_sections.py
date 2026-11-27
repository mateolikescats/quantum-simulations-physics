"""Escribe secciones.tex: una sección por separación con todos los r, más el resumen global."""
import os
from make_figs import RS, XIS, HERE, xi_s
from metrics import M

VDD = {2.5: 44.65, 5: 22.32, 7.5: 14.88, 10: 11.16}
out = []
w = out.append

for xi in XIS:
    rs = [r for r in RS if (r, xi) in M]
    m = {r: M[(r, xi)] for r in rs}
    s = xi_s(xi)
    w(f"% {'=' * 60}\n\\section{{Separación $\\xi={s}\\nm$}}\n% {'=' * 60}\n")
    w(f"Donadores en $x=\\pm{xi / 2:g}\\nm$, $\\Vdd={VDD[xi]:.2f}\\meV$.\n")
    w(f"\\begin{{figure}}[H]\n  \\centering\n  \\includegraphics[width=0.97\\textwidth]{{pot_xi{s}.png}}\n"
      f"  \\caption{{Potencial para $\\xi={s}\\nm$ y $a=6\\nm$. Arriba: confinamiento (barrera central, anillo 1, barrera, anillo 2) y donadores. Abajo: confinamiento sobre la diagonal, donde el borde central se aleja al subir $r$, y potencial total sobre el eje $x$.}}\n  \\label{{fig:pot{s}}}\n\\end{{figure}}\n")
    w("\\begin{figure}[H]\n  \\centering")
    for r in rs:
        w(f"  \\begin{{subfigure}}{{0.82\\textwidth}}\\centering\n"
          f"    \\includegraphics[width=\\linewidth]{{plotter_png/spec_r{r}_xi{s}.png}}\\caption{{$r={r}$}}\n  \\end{{subfigure}}")
    w(f"  \\caption{{Espectro vs.\\ radio interno para $\\xi={s}\\nm$ (graficador HTML, eje $y$ fijo "
      f"de $-50$ a $200\\meV$).}}\n  \\label{{fig:spec{s}}}\n\\end{{figure}}\n")
    w(f"\\begin{{figure}}[H]\n  \\centering\n  \\includegraphics[width=0.85\\textwidth]{{low_xi{s}.png}}\n"
      f"  \\caption{{$E_1$ a $E_4$ para $\\xi={s}\\nm$, un panel por estado y un color por exponente.}}\n"
      f"  \\label{{fig:low{s}}}\n\\end{{figure}}\n")
    rows = open(os.path.join(HERE, f"tabla_xi{s}.tex")).read().strip()
    w(f"\\tablametricas{{{rows}}}\n")

    e0 = [m[r]["E01"] for r in rs]
    a_s = ", ".join(f"{m[r]['astar']:.1f}" for r in rs)
    A_s = ", ".join(f"{m[r]['Astar']:.0f}" for r in rs)
    e3 = ", ".join(f"{m[r]['E1_3']:.1f}" for r in rs)
    w("\\paragraph{Lectura.}")
    w(f"Con $a=0.1\\nm$, $E_1\\approx{e0[0]:.1f}\\meV$ para todo $r$. Al subir $r$ la rampa es más "
      f"empinada ($E_1(a{{=}}3\\nm)={e3}\\meV$) y el codo se adelanta ($a^\\ast={a_s}\\nm$), con casi la "
      f"misma área de barrera ($A(a^\\ast)\\approx{A_s}\\nm^2$). En la meseta, "
      f"$E_1={m[rs[0]]['plateau']:.2f}\\meV$ y $E_2-E_1\\approx{m[rs[0]]['gap']:.2f}\\meV$ para todo $r$.\n")
    if xi == 5:
        w("\\paragraph{Densidad del estado base ($r=2$).} El electrón pasa de los donadores "
          "($a\\le4.3\\nm$) al anillo 2 ($a\\ge5.1\\nm$), con un estado repartido cerca del codo.\n")
        w("\\begin{figure}[H]\n  \\centering")
        for a in ["1", "4.3", "4.7", "5.1"]:
            w(f"  \\dens{{dens_r2_xi5_a{a.replace('.', 'p')}.png}}{{$a={a}\\nm$}}")
        w("  \\caption{$|\\psi_1|^2$ para $r=2$, $\\xi=5\\nm$.}\n  \\label{fig:dens5}\n\\end{figure}\n")
    w("\\clearpage\n")

# --- Resumen global ---
w("% " + "=" * 60 + "\n\\section{Comparación entre separaciones}\n% " + "=" * 60 + "\n")
w("\\begin{figure}[H]\n  \\centering\n  \\includegraphics[width=0.9\\textwidth]{ground_all.png}\n"
  "  \\caption{Estado base $E_1$ vs.\\ $a$ para las cuatro separaciones y los tres exponentes.}\n"
  "  \\label{fig:ground}\n\\end{figure}\n")
w("\\begin{figure}[H]\n  \\centering\n  \\includegraphics[width=0.9\\textwidth]{split_all.png}\n"
  "  \\caption{Desdoblamiento $E_2-E_1$ (escala logarítmica). La caída marca el codo $a^\\ast$; la "
  "meseta final $\\approx1.2$--$1.45\\meV$ es el primer estado rotacional del anillo 2.}\n"
  "  \\label{fig:split}\n\\end{figure}\n")
w("\\begin{center}\\small\n\\begin{tabular}{@{}c" + "cc" * len(RS) + "@{}}\n\\toprule\n"
  " & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{$r={r}$}}" for r in RS) + " \\\\\n"
  "$\\xi$ (nm) & " + " & ".join("$a^\\ast$ (nm) & $A(a^\\ast)$ (nm$^2$)" for _ in RS) + " \\\\\n\\midrule")
for xi in XIS:
    cells = []
    for r in RS:
        if (r, xi) in M:
            cells += [f"{M[(r, xi)]['astar']:.1f}", f"{M[(r, xi)]['Astar']:.0f}"]
        else:
            cells += ["--", "--"]
    w(f"{xi_s(xi)} & " + " & ".join(cells) + " \\\\")
w("\\bottomrule\n\\end{tabular}\n\\end{center}\n")

with open(os.path.join(HERE, "secciones.tex"), "w") as f:
    f.write("\n".join(out))
print("secciones.tex escrito")
