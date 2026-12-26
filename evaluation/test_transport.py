"""Real subprocess transport regressions; no claim about OWL inference."""
import subprocess
import sys
import unittest
from unittest.mock import patch
from zakat.engine import Worker, WorkerPool, EngineError

CODE = '''import sys,json,time
for line in sys.stdin:
    x=json.loads(line)
    if x.get('action')=='exit': sys.exit(0)
    if x.get('action')=='bad': print('invalid',flush=True); continue
    if x.get('action')=='wait': time.sleep(5)
    # Deliver a response in two chunks to exercise blocking readline.
    reply=json.dumps(x,ensure_ascii=False)+'\\n'
    sys.stdout.write(reply[:2]); sys.stdout.flush(); time.sleep(.02)
    sys.stdout.write(reply[2:]); sys.stdout.flush()
'''

class Transport(unittest.TestCase):
    def test_reuse_timeout_eof_invalid_and_restart(self):
        native = subprocess.Popen
        def launch(args, **kw):
            return native([sys.executable, '-u', '-X', 'utf8', '-c', CODE], **kw)
        worker = Worker('transport-test', timeout=.5)
        try:
            with patch('zakat.engine.subprocess.Popen', side_effect=launch):
                self.assertEqual(worker.call(text='zakat → gabah'), {'text':'zakat → gabah'})
                first = worker.process.pid
                self.assertEqual(worker.call(value=2), {'value':2})
                self.assertEqual(worker.process.pid, first)
                for action in ('wait', 'exit', 'bad'):
                    with self.assertRaises(EngineError):
                        worker.call(action=action)
                    self.assertIsNone(worker.process)
                    self.assertFalse(worker.reader.is_alive())
                    self.assertEqual(worker.call(restarted=action), {'restarted':action})
        finally:
            worker.close()

    def test_worker_pool_concurrent_and_patch_fallback(self):
        from concurrent.futures import ThreadPoolExecutor
        import time

        native = subprocess.Popen
        slow_code = "import sys,json,time\nfor line in sys.stdin:\n x=json.loads(line)\n time.sleep(0.25)\n print(json.dumps(x),flush=True)\n"
        def launch(args, **kw):
            return native([sys.executable, '-u', '-X', 'utf8', '-c', slow_code], **kw)
        primary = Worker('pool-test', timeout=2)
        pool = WorkerPool(primary, size=2)
        try:
            with patch('zakat.engine.subprocess.Popen', side_effect=launch):
                t0 = time.perf_counter()
                with ThreadPoolExecutor(max_workers=2) as ex:
                    res = list(ex.map(lambda i: pool.call(id=i), [1, 2]))
                dt = time.perf_counter() - t0
                self.assertEqual(res, [{'id': 1}, {'id': 2}])
                # Two 0.25s calls must overlap across 2 workers rather than serialize strictly >0.5s.
                self.assertLess(dt, 0.48)
            with patch.object(primary, 'call', return_value={'mocked': True}) as mocked:
                self.assertEqual(pool.call(facts=[], queries=[]), {'mocked': True})
                mocked.assert_called_once()
        finally:
            pool.close()

if __name__ == '__main__': unittest.main()
