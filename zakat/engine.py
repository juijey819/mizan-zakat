"""One isolated Java 8 Pellet process, fresh OWLOntology for each request."""

import atexit
import json
import os
from pathlib import Path
import queue
import subprocess
import threading

ROOT = Path(__file__).resolve().parents[1]
INTEGRATED = ROOT / "ontology/zakat-integrated.owl"


class EngineError(RuntimeError):
    pass


class Worker:
    def __init__(self, mode, document=INTEGRATED, timeout=120):
        self.mode = mode
        self.document = document
        self.timeout = timeout
        self.lock = threading.Lock()
        self.process = None
        self.reader = None
        atexit.register(self.close)

    def warm(self):
        """Pre-load the Java Worker and warm up Pellet/OWLAPI unless mocked."""
        if "call" in self.__dict__:
            return
        self.call(facts=[], queries=[])

    def close(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            if self.reader is not None:
                self.reader.join(timeout=5)
            self.process.stdin.close()
            self.process.stdout.close()
            self.process = None

    def call(self, **payload):
        with self.lock:
            if self.process is None or self.process.poll() is not None:
                self.close()
                target = ROOT / "engine/build"
                classpath = os.pathsep.join(map(str, [target, target / "*"]))
                java = os.environ.get("ZAKAT_JAVA", "java")
                xmx = os.environ.get("ZAKAT_JAVA_XMX", "768m")
                self.process = subprocess.Popen(
                    [
                        java,
                        f"-Xmx{xmx}",
                        "-Dfile.encoding=UTF-8",
                        f"-Dlogback.configurationFile={ROOT / 'engine/logback.xml'}",
                        "-cp",
                        classpath,
                        "Worker",
                        str(self.document),
                    ],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                )
                self.replies = queue.Queue()
                self.reader = threading.Thread(
                    target=self._read, args=(self.process.stdout, self.replies), daemon=True
                )
                self.reader.start()
            try:
                self.process.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
                self.process.stdin.flush()
                try:
                    reply = self.replies.get(timeout=self.timeout)
                except queue.Empty:
                    raise EngineError(f"{self.mode}: worker melewati batas waktu")
                if isinstance(reply, Exception):
                    raise EngineError(str(reply))
                if not reply:
                    raise EngineError(f"{self.mode}: worker berhenti")
                result = json.loads(reply)
                if "error" in result:
                    raise EngineError(f"{self.mode}: {result['error']}")
                return result
            except (OSError, ValueError, EngineError) as error:
                self.close()
                raise EngineError(str(error)) from error

    @staticmethod
    def _read(stream, replies):
        try:
            for line in stream:
                replies.put(line)
        except (OSError, ValueError) as error:
            replies.put(error)
        finally:
            replies.put("")


class WorkerPool:
    """Thread-safe pool of isolated JVM Pellet workers so scopes/users don't serialize on one lock."""

    def __init__(self, primary, size=None):
        requested = size if size is not None else int(os.environ.get("ZAKAT_PELLET_WORKERS", "2"))
        self.size = max(1, min(4, requested))
        self.workers = [primary] + [
            Worker(f"{primary.mode}-{i}", document=primary.document, timeout=primary.timeout)
            for i in range(1, self.size)
        ]
        self._available = queue.Queue()
        for idx in range(self.size):
            self._available.put(idx)
        self._warmed = False
        atexit.register(self.close)

    def _primary_patched(self):
        return "call" in self.workers[0].__dict__

    def call(self, **payload):
        if self._primary_patched() or self.size == 1:
            return self.workers[0].call(**payload)
        idx = self._available.get()
        try:
            return self.workers[idx].call(**payload)
        finally:
            self._available.put(idx)

    def warm_async(self, count=2):
        """Warm initial workers in background daemon threads without blocking HTTP startup."""
        if self._warmed or self._primary_patched():
            return
        self._warmed = True
        targets = min(max(1, count), self.size)

        def _warm_slot():
            idx = self._available.get()
            try:
                self.workers[idx].warm()
            except Exception:
                pass
            finally:
                self._available.put(idx)

        for _ in range(targets):
            threading.Thread(target=_warm_slot, daemon=True).start()

    def close(self):
        for worker in self.workers:
            worker.close()


PELLET = Worker("Pellet")
PELLET_POOL = WorkerPool(PELLET)
