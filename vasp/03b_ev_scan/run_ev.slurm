#!/bin/bash
#SBATCH -J cu_ev
#SBATCH -N 1
#SBATCH --ntasks=8
#SBATCH --mem=8G
#SBATCH -p serial
#SBATCH -t 00:40:00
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
echo "a(A)  V(A^3/atom)  E0(eV/atom)" > ev.txt

for A in 3.57 3.58 3.59 3.60 3.61 3.62 3.63 3.64 3.65; do
    mkdir -p a_$A && cp POTCAR KPOINTS a_$A/
    cat > a_$A/POSCAR << PC
Cu fcc primitive
$A
 0.0 0.5 0.5
 0.5 0.0 0.5
 0.5 0.5 0.0
Cu
1
Direct
 0.0 0.0 0.0
PC
    cat > a_$A/INCAR << INC
SYSTEM = Cu EV scan
PREC   = Accurate
ENCUT  = 520
ISMEAR = 1
SIGMA  = 0.2
EDIFF  = 1E-7
LWAVE  = .FALSE.
LCHARG = .FALSE.
INC
    cd a_$A
    mpirun -np $SLURM_NTASKS $VASP > vasp.log 2>&1
    V=$(grep "volume of cell" OUTCAR | tail -1 | awk '{print $5}')
    E=$(tail -1 OSZICAR | awk '{print $5}')
    cd ..
    echo "$A  $V  $E" >> ev.txt
done
