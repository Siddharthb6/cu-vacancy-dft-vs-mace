# Cu vacancy formation energy: PBE vs MACE-MP-0

How well does a pretrained universal potential get the simplest defect in copper right?
I calculated the monovacancy formation energy of fcc Cu with DFT (VASP, PBE) and with
MACE-MP-0 (medium), using the same supercell and vacancy site, and compared the
energies and the local relaxation around the vacancy.

All calculations were run on PARAM Sanganak (IIT Kanpur).

## Results

108-atom supercell, PBE lattice constant (3.633 A), ions relaxed at fixed cell.

| | PBE (VASP) | MACE-MP-0 | MACE - PBE |
|---|---|---|---|
| a0 (A) | 3.633 | 3.626 | -0.2 % |
| B0 (GPa) | 136.5 | 143.9 | +5 % |
| Ef, unrelaxed (eV) | 1.144 | 1.090 | -54 meV |
| **Ef, relaxed (eV)** | **1.103** | **1.064** | **-39 meV** |
| Relaxation energy (meV) | 41 | 25 | |
| Radial shift of 12 NN (A) | -0.0312 | -0.0276 | -12 % |

- MACE reproduces the PBE vacancy formation energy to within 39 meV (3.5 %).
- It underestimates the local relaxation: the nearest neighbours move about 12 % less
  and the relaxation energy is about 40 % smaller. This could matter for migration
  barriers, which depend on how the lattice responds around the vacancy.
- At its own lattice constant (3.626 A) MACE gives 1.044 eV.
- Both values are below experiment (around 1.28 eV), as expected for PBE. MACE-MP-0 is
  trained on PBE data, so this is inherited from the functional.

Supercell size (MACE, at the PBE lattice constant):

| Atoms | Ef (eV) | vs 864 atoms (meV) |
|---|---|---|
| 32 | 1.0809 | +18.5 |
| 108 | 1.0643 | +1.9 |
| 256 | 1.0626 | +0.2 |
| 500 | 1.0624 | 0.0 |
| 864 | 1.0624 | 0.0 |

In MACE, 108 atoms is within 2 meV of the large-cell limit, which suggests the
108-atom DFT value needs no meaningful size correction (DFT size convergence was not
tested directly).

## Methods

Formation energy: Ef = E(N-1) - (N-1)/N * E(N), with both cells at the same volume.

**DFT.** VASP 6.4.3, PAW PBE (Cu_pv), ENCUT = 520 eV, Methfessel-Paxton smearing
(ISMEAR = 1, SIGMA = 0.2 eV), EDIFF = 1e-6 (1e-7 for bulk tests), LREAL = .FALSE.
Gamma-centred k-meshes: 16x16x16 for the primitive cell, 4x4x4 for the 108-atom
supercell (similar or denser k-point spacing). For ENCUT >= 520 eV the total energy
varies by about 2 meV/atom (`vasp/01_encut`), and k-points were converged to about
1 meV/atom (`vasp/02_kpoints`). The lattice constant comes
from a Birch-Murnaghan fit to a fixed-volume E-V scan (`vasp/03b_ev_scan`,
`analysis/fit_dft_eos.py`). A direct ISIF = 3 relaxation at 520 eV gave 3.613 A,
although the E-V scan at the same settings places the minimum at 3.633 A (the energy
slope at 3.613 A corresponds to about 22 kbar). The stress tensor is therefore not
reliable at this cutoff, most likely due to basis-set (Pulay) error, so the E-V fit
was used (`vasp/03_lattice`).
The vacancy cell was relaxed with IBRION = 2, ISIF = 2, EDIFFG = -0.01 eV/A.
Energies are E0 (sigma -> 0); using F instead changes Ef by less than 1 meV.

**MACE.** mace-torch 0.3.4, PyTorch 2.5.1 (CPU), ASE 3.30, MACE-MP-0 medium
(`2023-12-03-mace-128-L1_epoch-199.model`), float64. Same structures as the DFT runs,
relaxed with LBFGS to fmax = 0.01 eV/A at fixed cell.

## Limitations

- Constant-volume formation energy; the supercell volume was not relaxed.
- The k-mesh was converged for bulk Cu, not separately for the vacancy energy.
- Supercell convergence was tested with MACE only (DFT at 108 atoms).
- Vacancy migration was not studied here.

## Layout

```
vasp/01_encut      cutoff convergence (1-atom cell)
vasp/02_kpoints    k-point convergence
vasp/03_lattice    ISIF=3 relaxation (not used, see Methods)
vasp/03b_ev_scan   E-V scan used for a0
vasp/04_perfect    108-atom perfect supercell
vasp/05_vacancy    107-atom relaxed vacancy
mace/01_eos        MACE equation of state
mace/02_vacancy    MACE vacancy at both lattice constants
mace/03_size       MACE supercell-size convergence
analysis/          EOS fit and displacement analysis of the DFT runs
```

POTCAR files are not included (VASP license). The SLURM scripts are for PARAM
Sanganak and will need the module names changed on other machines.

## Reproducing the MACE part

```
pip install mace-torch==0.3.4 "torch==2.5.1" ase
mkdir -p ~/mace_models
curl -L -o ~/mace_models/2023-12-03-mace-128-L1_epoch-199.model \
  https://github.com/ACEsuit/mace-mp/releases/download/mace_mp_0/2023-12-03-mace-128-L1_epoch-199.model
cd mace/01_eos && python mace_eos.py
```

Newer PyTorch versions have removed `torch.jit.script`, which e3nn 0.4.4 still uses,
so mace-torch 0.3.4 needs PyTorch 2.5.
