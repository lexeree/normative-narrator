#!/bin/bash
#SBATCH --job-name=compute-weights
#SBATCH --partition=GPU-a6000
#SBATCH --mem 32G
#SBATCH --time=8:00:00
#SBATCH --array=0-0%16


# When started with sbatch run_experiments.sh, this will create a *job* consisting of 80 *tasks*.
# Each task (numbered from 0 to 79, as specified by the --array parameter) runs exactly this script.
# The task id (the number from 0 to 79) is accessible in the script via $SLURM_ARRAY_TASK_ID.

# Note that a maximum of 16 tasks can run concurrently (the %16 in the --array parameter).
# I usually use this feature so that I do not completely block the server for other users.
# Each task gets a maximum runtime of 1h, 8GB RAM, and 1 dedicated CPU core (no GPU).
# You can also specify each task to use multiple cores with --cpus-per-task.
# However, running many experiments concurrently is usually simpler and faster
# than trying to optimize your code for multithreading.
# So I usually stick to 1 core per task.

# Also note that the GPU-a6000 server has 64 cores and > 2TB of total RAM.
# So reserving about 32GB RAM per reserved CPU core should be fine.


# In the following example, I want to run 4 sets of experiments, each with 20 different seeds.
# First, I define the names and parameters for each experiment:

EXPERIMENT_NAMES=(
"nn-training"
)
EXPERIMENT_PARAMS=(
""
)



experiment_no=$(($SLURM_ARRAY_TASK_ID%${#EXPERIMENT_PARAMS[@]}))
experiment_name=${EXPERIMENT_NAMES[${experiment_no}]}
experiment_params=${EXPERIMENT_PARAMS[${experiment_no}]}
seed=$(($SLURM_ARRAY_TASK_ID/${#EXPERIMENT_PARAMS[@]}))


# Finally, I run the experiment with the appropriate parameters and write to an output file containing the experiment name and seed.
# Note that slurm itself will also write the standard output and standard error to an .out file (but using job and task ids).

python3 train_agent.py > ${experiment_name}.txt


