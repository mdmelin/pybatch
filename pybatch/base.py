# cluster/base.py

import subprocess as sub
from pathlib import Path
from datetime import datetime, timedelta

from .utils import *
from .parse import *
from .io import create_job_folder
from .parameters import create_params_array_grid


class BaseEngine:

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def create_and_submit_parameter_grid_array(
        self,
        pyfile,
        params_dict,
        savepath=None,
        **kwargs
    ):
        if savepath is not None:
            savepath = Path(savepath)
        else:
            savepath = create_job_folder()

        params, _ = create_params_array_grid(
            params_dict,
            savepath=savepath
        )

        script_path = self.create_job_array_script(
            savepath,
            pyfile,
            len(params),
            **kwargs
        )

        job_id = self.submit_job(script_path)

        return params, savepath, job_id

    # ---------------------------------------------------------

    def create_job_array_script(
        self,
        savepath,
        pyfile,
        n_subjobs,
        job_name="array_job",
        jobtime_hrs=10,
        n_cpu_per_job=3,
        memory_gb=None,
        modules=('anaconda3',),
        conda_env='ssm',
        pyfile_args=None,
        pyfile_kwargs=None,
        partition=None,
        n_gpus=0,
        dependency=None,
    ):

        if not Path(pyfile).exists():
            raise FileNotFoundError(
                'The python file provided does not exist'
            )

        savepath = Path(savepath)
        savepath.mkdir(exist_ok=True)

        log_dir = savepath / "logs"
        log_dir.mkdir(exist_ok=True)

        output_dir = savepath / "output"
        output_dir.mkdir(exist_ok=True)

        script_path = savepath / "submission_script.sh"

        if script_path.exists():
            raise FileExistsError(
                "Submission script already exists"
            )

        # Always inject params + output
        default_kwargs = dict(
            params_file=savepath / "params.npy",
            output_savepath=output_dir,
        )

        if pyfile_kwargs is None:
            pyfile_kwargs = default_kwargs
        else:
            pyfile_kwargs = {**pyfile_kwargs, **default_kwargs}

        jobtime = format_timedelta(
            timedelta(hours=jobtime_hrs)
        )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_prefix = f"{job_name}_{timestamp}"

        template = self.get_template()

        script_text = template.format(
            job_name=job_name,
            log_dir=log_dir,
            log_prefix=log_prefix,
            savepath=savepath,
            jobtime=jobtime,
            memory_gb=memory_gb,
            n_cpu_per_job=n_cpu_per_job,
            n_subjobs=n_subjobs,
            pyfile=str(pyfile),
            conda_env=conda_env,
            modules=list_to_cmd_args_string(modules),
            pyfile_args=list_to_cmd_args_string(pyfile_args),
            pyfile_kwargs=dict_to_cmd_args_string(pyfile_kwargs),
            partition_line=self.partition_line(partition),
            gpu_line=self.gpu_line(n_gpus),
            dependency_line=self.dependency_line(dependency),
        )

        with open(script_path, "w") as f:
            f.write(script_text)

        return script_path

    # ---------------------------------------------------------
    # Methods subclasses must implement
    # ---------------------------------------------------------

    def submit_job(self, script_path):
        raise NotImplementedError

    def has_queue(self):
        raise NotImplementedError

    def get_template(self):
        raise NotImplementedError

    def partition_line(self, partition):
        return ""

    def gpu_line(self, n_gpus):
        return ""

    def dependency_line(self, dependency):
        return ""
