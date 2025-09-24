from batchtk.runtk import LocalDispatcher, SHSubmitSFS
from batchtk.utils.storage import SQLiteStorage
from batchtk.runtk.trial import trial as runtk_trial
import optuna
import os, importlib.util

# more flexible import of header.py
_spec = importlib.util.spec_from_file_location('header', 'header.py')
header = importlib.util.module_from_spec(_spec)
header.__package__ = '__'
_spec.loader.exec_module(header)

path = os.getcwd()
ALGO = 'nsgaii'

samplers = {
    'nsgaii': optuna.samplers.NSGAIISampler, # populationo of 50
    'random': optuna.samplers.RandomSampler,
    'tspe':  optuna.samplers.TPESampler, # concurrent
}

params = header.PARAMS

metrics, directions = zip(*header.METRICS.items())

log = SQLiteStorage(label='trials', directory='./outer_out',
                    filename='outer_search.sqlite.db'.format(ALGO), timeout=30)

def eval_inner(trial):
    cfg = {key: trial.suggest_float(key, *bounds) for key, bounds in params.items() }

    cfg['batchnum'] = trial.number  # pass outer trial number to inner script for labeling...
    tid = "outer_{}".format(trial.number)
    data = runtk_trial(
        config=cfg,
        label='outer',
        tid=tid,
        dispatcher_constructor=LocalDispatcher,
        project_path=path,
        output_path='./outer_out',
        submit_constructor=SHSubmitSFS, #ZSHSubmitSFS ?, # running on the hpc where the zsh requires some mpi finagling.
        dispatcher_kwargs=None,
        submit_kwargs={'command': 'python inner_grid.py'}, # nested, external optimizer considers both parameters, internal performs 2 operations.
        interval=1,
        report=('path', 'data')
    )
    loss = [float(data[key]) for key in metrics]
    return loss

sampler = samplers[ALGO](seed=0)

study   = optuna.create_study(directions=directions,
                              storage="sqlite:///{}/outer_out_search.db".format(path, ALGO),
                              load_if_exists=True,
                              sampler=sampler,
                              study_name='search'.format(ALGO))

study.optimize(eval_inner, n_trials=6, timeout=300)
