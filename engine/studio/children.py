"""Own the gateway process tree for the lifetime of the supervisor."""
import os
import signal
import subprocess
from engine.environment.background import window_flags


class OwnedChild:
    def __init__(self, command, cwd, env):
        self.job = None
        if os.name == "nt":
            from .windows_job import Job
            self.job = Job()
        try:
            self.process = subprocess.Popen(
                command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                start_new_session=(os.name != "nt"), creationflags=window_flags())
            if self.job:
                self.job.assign(self.process.pid)
        except BaseException:
            if hasattr(self, "process") and self.process.poll() is None:
                self.process.kill()
                self.process.wait()
            if self.job:
                self.job.close()
            raise

    @property
    def pid(self):
        return self.process.pid

    def poll(self):
        return self.process.poll()

    def wait(self):
        return self.process.wait()

    def stop(self, timeout=8):
        if self.job:
            # Windows jobs include descendants assigned after the root process.
            self.job.terminate()
        elif self.process.poll() is None:
            try:
                os.killpg(self.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        try:
            self.process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if self.job:
                self.job.terminate()
            else:
                try:
                    os.killpg(self.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            self.process.wait(timeout=timeout)

    def close(self):
        if self.job:
            self.job.close()
