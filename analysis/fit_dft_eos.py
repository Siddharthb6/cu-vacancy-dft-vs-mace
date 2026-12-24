import numpy as np
from ase.eos import EquationOfState
from ase.units import GPa

a, _, E = np.loadtxt("../vasp/03b_ev_scan/ev.txt", skiprows=1, unpack=True)
V = a**3 / 4        # fcc, one atom per primitive cell

v0, e0, B = EquationOfState(V, E, eos="birchmurnaghan").fit()
print(f"PBE: a0 = {(4*v0)**(1/3):.4f} A, B0 = {B/GPa:.1f} GPa, E0 = {e0:.4f} eV/atom")
