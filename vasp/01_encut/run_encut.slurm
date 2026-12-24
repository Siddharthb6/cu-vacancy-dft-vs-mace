#!/bin/bash
#SBATCH -J cu_encut
#SBATCH -N 1
#SBATCH --ntasks=8
#SBATCH --mem=8G
#SBATCH -p serial
#SBATCH -t 00:30:00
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
echo "ENCUT(eV)  E0(eV/atom)" > summary.txt

for E in 300 350 400 450 500 520 550 600 700; do
    mkdir -p enc_$E
    cp POSCAR KPOINTS POTCAR enc_$E/
    cat > enc_$E/INCAR << INC
SYSTEM = Cu ENCUT test
PREC   = Accurate
ENCUT  = $E
ISMEAR = 1
SIGMA  = 0.2
EDIFF  = 1E-7
LWAVE  = .FALSE.
LCHARG = .FALSE.
INC
    cd enc_$E
    mpirun -np $SLURM_NTASKS $VASP > vasp.log 2>&1
    E0=$(tail -1 OSZICAR | awk '{print $5}')
    cd ..
    echo "$E  $E0" >> summary.txt
done
