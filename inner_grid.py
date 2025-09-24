from batchtk.runtk import LocalDispatcher, SHSubmitSFS, SHSubmit
from batchtk.runtk.trial import trial, LABEL_POINTER
from batchtk.utils.storage import SQLiteStorage
#from concurrent.futures import ThreadPoolExecutor, as_completed # no concurrent.futures due to issues with threading locks --
#TODO debug concurrent.futures threading lock issues...
from batchtk.runtk import RunConfig, get_comm
from batchtk import runtk

parameter_list = ['x0', 'x1'] # for network case, would be what you have in your cfg.
outer_cfg = RunConfig(
    {'x0': 50, 'x1': 50, 'path': False, 'batchnum': 0},
)#TODO, define any cfg parameters as necessary here, corresponding modification to scriptMUT.py, scriptWT.py
# KEEP batchnum for labeling purposes, each grid will create 2 sets of outputs with different batchnum
# otherwise files will be clobbered
outer_cfg.update()

def eval_script(script, cfg):
    inner_cfg = {key: val for key, val in cfg.items() if key in parameter_list}
    inner_cfg.update({'saveFolder': '.', 'simLabel': LABEL_POINTER})
    return trial(
        config=inner_cfg,
        label='inner',
        tid="{}_{}".format(cfg['batchnum'], script),
        dispatcher_constructor=LocalDispatcher,
        project_path='.',
        output_path='./inner_out',
        submit_constructor=SHSubmitSFS,
        dispatcher_kwargs=None,
        submit_kwargs={'command': 'python {}.py'.format(script)},
        interval=1,
        check_storage=False, # don't check data storage for now 2/2 ongoing code refactor:
        cleanup=False, # for debugging purposes, keep all the files, manually cleanup before running script
    )

scripts = ['scriptWT', 'scriptMUT']
results = {}

#eval_script('script0', outer_cfg)  # Run first script sequentially
# run trials
for script in scripts:
    result = eval_script(script, outer_cfg)
    results[script] = result['fx']

print("Results:", results) # do whatever logic here

with get_comm() as comm: # communicate results back to outer optuna script --
    print(id(comm))
    comm.send({'WT': results['scriptWT'], 'MUT': results['scriptMUT']})
