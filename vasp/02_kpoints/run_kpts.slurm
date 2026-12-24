#!/bin/bash
#SBATCH -J cu_kpts
#SBATCH -N 1
#SBATCH --ntasks=8
#SBATCH --mem=8G
#SBATCH -p serial
#SBATCH -t 00:45:00
#SBATCH -o out.%j
#SBATCH -e err.%j

module purge
module load hpc/compilers/intel/2025/tbb/2022.2
module load hpc/compilers/intel/2025/compiler-rt/2025.2.1
module load hpc/compilers/intel/2025/umf/0.11.0
module load hpc/compilers/intel/2025/compiler/2025.2.1
module load hpc/compilers/intel/2025/mpi/2021.16
module load hpc/compilers/intel/2025/mkl/2025.2

VASP=~/software/vasp.6.4.3/bin/vasp_std
echo "KMESH  E0(eV/atom)" > summary.txt

for K in 6 8 10 12 14 16 18 20 24; do
    mkdir -p k_$K
    cp POSCAR POTCAR k_$K/
    cat > k_$K/KPOINTS << KP
Gamma ${K}x${K}x${K}
0
Gamma
$K $K $K
0 0 0
KP
    cat > k_$K/INCAR << INC
SYSTEM = Cu kpoint test
PREC   = Accurate
ENCUT  = 520
ISMEAR = 1
SIGMA  = 0.2
EDIFF  = 1E-7
LWAVE  = .FALSE.
LCHARG = .FALSE.
INC
    cd k_$K
    mpirun -np $SLURM_NTASKS $VASP > vasp.log 2>&1
    E0=$(tail -1 OSZICAR | awk '{print $5}')
    cd ..
    echo "$K  $E0" >> summary.txt
done
