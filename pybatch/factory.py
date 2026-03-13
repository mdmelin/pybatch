from .slurm import SlurmEngine
from .uge import UGEEngine


def get_engine():
    slurm = SlurmEngine()
    if slurm.has_queue():
        return slurm

    uge = UGEEngine()
    if uge.has_queue():
        return uge

    raise RuntimeError(
        "No supported scheduler detected."
    )