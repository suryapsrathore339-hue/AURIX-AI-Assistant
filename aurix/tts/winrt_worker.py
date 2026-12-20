"""Bounded serialized local helper process. No speech history or audio cache."""
import subprocess
from queue import Queue, Empty
from threading import RLock, Thread


class WorkerError(RuntimeError):
    pass


class PersistentSpeechWorker:
    def __init__(self, command, *, max_response, popen=None):
        self._command=tuple(command)
        self._max_response=max_response
        self._popen=popen if popen is not None else subprocess.Popen
        self._process=None
        self._thread=None
        self._lock=RLock()
        self._broken=False

    def _start(self):
        if self._process is not None and not self._broken and self._process.poll() is None:
            return self._process
        self._stop()
        self._broken=False
        self._process=self._popen(list(self._command),stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            encoding="utf-8",shell=False,bufsize=1,
            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        return self._process

    def _stop(self):
        process,thread=self._process,self._thread
        if process is None:
            return
        # Graceful EOF for an idle worker; kill first if I/O may be blocked.
        if process.poll() is None and thread is None:
            try:
                process.stdin.close()
                process.wait(timeout=0.5)
            except (OSError,subprocess.TimeoutExpired):
                pass
        try:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=2)
        except (OSError,subprocess.TimeoutExpired):
            if process.poll() is None:
                # Retain the handle so a later close can retry; never replace
                # an unconfirmed live worker with another process.
                raise WorkerError("Speech worker termination unconfirmed") from None
        if thread is not None:
            thread.join(timeout=1)
            if thread.is_alive():
                raise WorkerError("Speech worker I/O still active")
        for stream in (process.stdin,process.stdout):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        self._process=self._thread=None

    def request(self,payload,timeout):
        if type(payload) is not str or not payload or len(payload)>100000 or "\n" in payload or "\r" in payload:
            raise WorkerError("Invalid worker request")
        with self._lock:
            result=Queue(maxsize=1)
            try:
                process=self._start()

                def exchange():
                    try:
                        process.stdin.write(payload+"\n")
                        process.stdin.flush()
                        line=process.stdout.readline(self._max_response+2)
                        if not line.endswith("\n") or len(line.rstrip("\r\n"))>self._max_response:
                            raise WorkerError("Invalid worker response")
                        result.put_nowait((True,line.rstrip("\r\n")))
                    except Exception:
                        result.put_nowait((False,None))

                self._thread=Thread(target=exchange,daemon=True,name="aurix-winrt-io")
                self._thread.start()
                try:
                    ok,response=result.get(timeout=timeout)
                except Empty:
                    raise WorkerError("Speech worker timed out") from None
                if not ok:
                    raise WorkerError("Speech worker unavailable")
                self._thread.join(timeout=1)
                if self._thread.is_alive():
                    raise WorkerError("Speech worker I/O did not finish")
                self._thread=None
                return response
            except BaseException:
                self._broken=True
                self._stop()
                raise

    def close(self):
        with self._lock:
            self._stop()
