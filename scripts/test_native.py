"""Run the release suite without a POSIX shell."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from .probes_native import run as probes

os.chdir(Path(__file__).resolve().parents[1])
_tmp_db_dir = tempfile.mkdtemp(prefix='mizan-test-db-')
os.environ['ZAKAT_DB'] = str(Path(_tmp_db_dir) / 'suite.sqlite3')
try:
    def module(name):
        subprocess.run([sys.executable, '-m', name], check=True)
    module('evaluation.test_transport')
    module('evaluation.m0')
    probes()
    os.environ['ZAKAT_SKIP_M0'] = '1'
    for name in ('test_system', 'test_overlap', 'test_guided', 'test_api', 'test_policy', 'test_extended', 'test_ablation', 'test_master_and_acceptance', 'test_consultation', 'test_trace_consultation', 'test_explanations', 'test_education', 'test_v21_features', 'test_final_round', 'test_qa_round'):
        module('evaluation.' + name)
    for args in (['ci'], ['test'], ['run', 'build']):
        subprocess.run(['npm.cmd' if os.name == 'nt' else 'npm', *args], cwd='web', check=True)
    for name in ('scripts.export', 'evaluation.test_web', 'scripts.coverage', 'evaluation.browser_e2e', 'evaluation.browser_reasoning'):
        module(name)
    os.environ['UAT_PHASE'] = 'final'
    subprocess.run([sys.executable, 'tests/reasoning/test_uat_reasoning.py'], check=True)
    subprocess.run([sys.executable, 'tests/e2e/test_uat_browser.py'], check=True)
finally:
    shutil.rmtree(_tmp_db_dir, ignore_errors=True)
