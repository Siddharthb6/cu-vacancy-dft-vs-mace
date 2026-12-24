# Builds a 3x3x3 supercell of conventional fcc Cu (108 atoms), no extra packages needed
a = 3.633           # equilibrium lattice constant from the E-V fit (A)
n = 3               # repetitions in each direction
basis = [(0, 0, 0), (0, 0.5, 0.5), (0.5, 0, 0.5), (0.5, 0.5, 0)]
pos = []
for i in range(n):
    for j in range(n):
        for k in range(n):
            for bx, by, bz in basis:
                pos.append(((i + bx) / n, (j + by) / n, (k + bz) / n))
L = a * n
with open("POSCAR", "w") as f:
    f.write("Cu 3x3x3 fcc supercell, a = %.3f A\n1.0\n" % a)
    f.write("%.6f 0 0\n0 %.6f 0\n0 0 %.6f\n" % (L, L, L))
    f.write("Cu\n%d\nDirect\n" % len(pos))
    for p in pos:
        f.write("%.8f %.8f %.8f\n" % p)
print("Wrote POSCAR with", len(pos), "atoms, box =", round(L, 4), "A")
