import os
import numpy as np
from ase.build import bulk
from ase.eos import EquationOfState
from ase.units import GPa
from mace.calculators import mace_mp

MODEL = os.path.expanduser("~/mace_models/2023-12-03-mace-128-L1_epoch-199.model")
calc = mace_mp(model=MODEL, default_dtype="float64", device="cpu")

a_list = np.arange(3.55, 3.721, 0.01)
V, E = [], []
for a in a_list:
    cu = bulk("Cu", "fcc", a=a)
    cu.calc = calc
    V.append(cu.get_volume())
    E.append(cu.get_potential_energy())

np.savetxt("ev_mace.txt", np.c_[a_list, V, E], fmt="%.6f",
           header="a(A)  V(A^3/atom)  E(eV/atom)")

v0, e0, B = EquationOfState(V, E, eos="birchmurnaghan").fit()
print(f"MACE-MP-0: a0 = {(4*v0)**(1/3):.4f} A, B0 = {B/GPa:.1f} GPa, E0 = {e0:.4f} eV/atom")
