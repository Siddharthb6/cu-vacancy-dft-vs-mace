#!/bin/bash
#SBATCH -J cu_perfect
#SBATCH -N 1
#SBATCH --ntasks=48
#SBATCH --mem=64G
#SBATCH -p small
#SBATCH -t 03:00:00
#SBATCH -o out.%j
#SBATCH -e err.%j

module purge
module load hpc/compilers/intel/2025/tbb/2022.2
module load hpc/compilers/intel/2025/compiler-rt/2025.2.1
module load hpc/compilers/intel/2025/umf/0.11.0
module load hpc/compilers/intel/2025/compiler/2025.2.1
module load hpc/compilers/intel/2025/mpi/2021.16
module load hpc/compilers/intel/2025/mkl/2025.2

mpirun -np $SLURM_NTASKS ~/software/vasp.6.4.3/bin/vasp_std > vasp.log 2>&1
