#!/bin/bash
#SBATCH -J cu_latt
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

# Run 1: relax from the 3.63 A guess
mkdir -p relax1 && cp POSCAR INCAR KPOINTS POTCAR relax1/
cd relax1 && mpirun -np $SLURM_NTASKS $VASP > vasp.log 2>&1 && cd ..

# Run 2: restart from run 1's structure to remove Pulay stress
mkdir -p relax2 && cp INCAR KPOINTS POTCAR relax2/
cp relax1/CONTCAR relax2/POSCAR
cd relax2 && mpirun -np $SLURM_NTASKS $VASP > vasp.log 2>&1 && cd ..

# Report: conventional lattice constant a = (4 x primitive volume)^(1/3)
for R in relax1 relax2; do
    V=$(grep "volume of cell" $R/OUTCAR | tail -1 | awk '{print $5}')
    P=$(grep "pressure" $R/OUTCAR | tail -1 | awk '{print $4}')
    E=$(tail -1 $R/OSZICAR | awk '{print $5}')
    A=$(python3 -c "print(round((4*$V)**(1/3), 4))")
    echo "$R: V = $V A^3/atom, a = $A A, pressure = $P kB, E0 = $E eV/atom"
done > summary.txt
