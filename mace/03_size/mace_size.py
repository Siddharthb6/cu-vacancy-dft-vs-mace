import os
import numpy as np
from ase.build import bulk
from ase.optimize import LBFGS
from ase.geometry import find_mic
from mace.calculators import mace_mp

MODEL = os.path.expanduser("~/mace_models/2023-12-03-mace-128-L1_epoch-199.model")
calc = mace_mp(model=MODEL, default_dtype="float64", device="cpu")
A0 = 3.6329    # PBE lattice constant, same as the VASP runs

rows = []
for n in [2, 3, 4, 5, 6]:
    perfect = bulk("Cu", "fcc", a=A0, cubic=True).repeat((n, n, n))
    perfect.calc = calc
    e_perf = perfect.get_potential_energy()
    N = len(perfect)

    vac = perfect.copy()
    del vac[0]
    vac.calc = calc
    e_unrel = vac.get_potential_energy()
    r0 = vac.positions.copy()

    opt = LBFGS(vac, logfile=None)
    opt.run(fmax=0.01, steps=500)
    e_rel = vac.get_potential_energy()

    d, _ = find_mic(r0 - perfect.positions[0], vac.cell, pbc=True)
    r = np.linalg.norm(d, axis=1)
    nn = np.argsort(r)[:12]
    u, _ = find_mic(vac.positions - r0, vac.cell, pbc=True)
    u_nn = np.mean(np.sum(u[nn] * d[nn] / r[nn, None], axis=1))

    ef_unrel = e_unrel - (N - 1) / N * e_perf
    ef_rel = e_rel - (N - 1) / N * e_perf
    rows.append((n, N, ef_unrel, ef_rel, u_nn, opt.nsteps))
    print(f"n = {n}, N = {N}, Ef = {ef_rel:.4f} eV", flush=True)

ef_ref = rows[-1][3]
with open("size_results.txt", "w") as f:
    f.write("# n  N  Ef_unrelaxed(eV)  Ef_relaxed(eV)  Ef-Ef(N=864)(meV)  NN_shift(A)  steps\n")
    for n, N, eu, er, u_nn, s in rows:
        f.write(f"{n}  {N:4d}  {eu:.4f}  {er:.4f}  {1000*(er-ef_ref):+.1f}  {u_nn:+.4f}  {s}\n")
