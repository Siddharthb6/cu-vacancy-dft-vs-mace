import numpy as np
from ase.io import read
from ase.geometry import find_mic

start = read("../vasp/05_vacancy/POSCAR")
end = read("../vasp/05_vacancy/CONTCAR")
site = np.zeros(3)     # removed atom was at the origin

d, _ = find_mic(start.positions - site, start.cell, pbc=True)
r = np.linalg.norm(d, axis=1)
nn = np.argsort(r)[:12]
u, _ = find_mic(end.positions - start.positions, start.cell, pbc=True)
u_nn = np.sum(u[nn] * d[nn] / r[nn, None], axis=1)

print(f"NN distance: {r[nn].mean():.4f} A")
print(f"NN radial shift: {u_nn.mean():+.4f} A (min {u_nn.min():+.4f}, max {u_nn.max():+.4f})")
print(f"max displacement: {np.linalg.norm(u, axis=1).max():.4f} A")
