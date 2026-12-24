import os
import numpy as np
from ase.build import bulk
from ase.optimize import LBFGS
from ase.geometry import find_mic
from ase.io import write
from mace.calculators import mace_mp

MODEL = os.path.expanduser("~/mace_models/2023-12-03-mace-128-L1_epoch-199.model")
calc = mace_mp(model=MODEL, default_dtype="float64", device="cpu")


def vacancy(a, n=3, fmax=0.01):
    perfect = bulk("Cu", "fcc", a=a, cubic=True).repeat((n, n, n))
    perfect.calc = calc
    e_perf = perfect.get_potential_energy()
    N = len(perfect)

    vac = perfect.copy()
    del vac[0]                                   # vacancy at the origin
    vac.calc = calc
    e_unrel = vac.get_potential_energy()
    r0 = vac.positions.copy()

    opt = LBFGS(vac, logfile=None)               # fixed cell, like ISIF = 2
    opt.run(fmax=fmax, steps=500)
    e_rel = vac.get_potential_energy()

    # radial displacement of the 12 nearest neighbours, negative = inward
    d, _ = find_mic(r0 - perfect.positions[0], vac.cell, pbc=True)
    r = np.linalg.norm(d, axis=1)
    nn = np.argsort(r)[:12]
    u, _ = find_mic(vac.positions - r0, vac.cell, pbc=True)
    u_nn = np.mean(np.sum(u[nn] * d[nn] / r[nn, None], axis=1))

    ef_unrel = e_unrel - (N - 1) / N * e_perf
    ef_rel = e_rel - (N - 1) / N * e_perf
    return N, ef_unrel, ef_rel, u_nn, opt.nsteps, vac


for label, a in [("dft_a0", 3.6329), ("mace_a0", 3.6256)]:
    N, ef_u, ef_r, u_nn, steps, vac = vacancy(a)
    write(f"POSCAR_relaxed_{label}", vac, format="vasp", direct=True, sort=True)
    print(f"{label}: a = {a:.4f} A, N = {N}, Ef unrelaxed = {ef_u:.4f} eV, "
          f"Ef relaxed = {ef_r:.4f} eV, NN shift = {u_nn:+.4f} A, steps = {steps}")
