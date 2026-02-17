# cluster/slurm.py

import subprocess as sub
from .base import BaseEngine


#SBATCH --mem={memory_gb}G # TODO add this back

SLURM_TEMPLATE = """#!/bin/bash
#SBATCH --job-name={job_name}
#SBATCH --output={log_dir}/{log_prefix}_%A_%a.out
#SBATCH --error={log_dir}/{log_prefix}_%A_%a.err
#SBATCH --time={jobtime}
#SBATCH --cpus-per-task={n_cpu_per_job}
#SBATCH --array=1-{n_subjobs}
#SBATCH --chdir={savepath}
{partition_line}{gpu_line}{dependency_line}

source $HOME/.bash_profile
module load {modules}
conda activate {conda_env}

echo "Job ID:        $SLURM_JOB_ID"
echo "Array Task ID: $SLURM_ARRAY_TASK_ID"
echo "Node:          $(hostname -s)"
echo "Started:       $(date)"

python {pyfile} $SLURM_ARRAY_TASK_ID {pyfile_args} {pyfile_kwargs}

echo "Finished: $(date)"
"""


class SlurmEngine(BaseEngine):

    def get_template(self):
        return SLURM_TEMPLATE

    def submit_job(self, script_path):
        out = sub.check_output(
            ['sbatch', str(script_path)]
        ).decode()

        try:
            return int(out.strip().split()[-1])
        except Exception:
            return None

    def has_queue(self):
        proc = sub.Popen(
            'squeue',
            shell=True,
            stdout=sub.PIPE,
            stderr=sub.PIPE
        )
        _, err = proc.communicate()
        return len(err) == 0

    def partition_line(self, partition):
        if partition:
            return f"#SBATCH --partition={partition}\n"
        return ""

    def gpu_line(self, n_gpus):
        if n_gpus > 0:
            return f"#SBATCH --gres=gpu:{n_gpus}\n"
        return ""

    def dependency_line(self, dependency):
        if dependency:
            return f"#SBATCH --dependency=afterok:{dependency}\n"
        return ""
