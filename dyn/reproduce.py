"""Offline. Recompute the data tables, then run regression checks. No download or PDF renderer required."""
from pathlib import Path
import os,sys,subprocess
root=Path(__file__).resolve().parent
env=dict(os.environ,NOV_CHECK='0',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
for script in ('higher','local','bridge','controls','forward','cross','state_test','nov_check','verify'):
    print('Running',script,flush=True)
    subprocess.run([sys.executable,str(root/(script+'.py'))],check=True,env=env)
