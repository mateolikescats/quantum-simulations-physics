"""Convierte data/r{r}_xi{xi}.txt al formato de 4 columnas que se copia de la tabla de COMSOL al plotter HTML."""
import os, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "plotter_in")
os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(os.path.join(HERE, "..", "data", "r*_xi*.txt"))):
    d = np.loadtxt(f, comments="%")
    ecol, vcol = (2, 1) if d.shape[1] == 4 else (3, 2)
    d = d[d[:, 0] < 10 - 1e-9]          # a = 10 nm cierra el anillo 1
    with open(os.path.join(OUT, os.path.basename(f)), "w") as g:
        g.write("a\tValor propio\tEnergía (eV)\tRadio anillo interno (nm)\n")
        for row in d:
            g.write(f"{row[0]:.10g}\t{row[vcol]:.17g}\t{row[ecol]:.17g}\t{row[0]:.10g}\n")
    print(os.path.basename(f), len(d))
