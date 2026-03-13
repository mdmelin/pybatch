# cluster/uge.py

import subprocess as sub
from .base import BaseEngine


UGE_TEMPLATE = """#!/bin/bash
#$ -cwd
#$ -o {log_dir}/{log_prefix}.$JOB_ID.$TASK_ID
#$ -j y
#$ -l h_rt={jobtime},h_vmem={memory_gb}G
#$ -pe shared {n_cpu_per_job}
#$ -t 1-{n_subjobs}
{partition_line}{gpu_line}

source $HOME/.bash_profile
module load {modules}
conda activate {conda_env}

echo "Job ID: $JOB_ID"
echo "Task ID: $SGE_TASK_ID"

python {pyfile} $SGE_TASK_ID {pyfile_args} {pyfile_kwargs}
"""


class UGEEngine(BaseEngine):

    def get_template(self):
        return UGE_TEMPLATE

    def submit_job(self, script_path):
        return sub.check_output(
            ['qsub', str(script_path)]
        )

    def has_queue(self):
        proc = sub.Popen(
            'qstat',
            shell=True,
            stdout=sub.PIPE,
            stderr=sub.PIPE
        )
        _, err = proc.communicate()
        return len(err) == 0