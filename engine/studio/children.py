"""Own the gateway process tree for the lifetime of the supervisor."""
import os
from pathlib import Path
import sys
import signal
import shutil
import subprocess


class OwnedChild:
    def __init__(self, command, cwd, env):
        if not command or not shutil.which(str(command[0])):
            raise FileNotFoundError("Gateway executable not found")
        self.job = None
        if os.name == "nt":
            from .windows_job import Job
            self.job = Job()
        try:
            if self.job:
                # The shim waits for a signal before spawning any descendants.
                # This removes the race between CreateProcess and job assignment.
                shim = Path(__file__).with_name("windows_child.py")
                self.process = subprocess.Popen(
                    [sys.executable, str(shim), *command], cwd=cwd, env=env,
                    stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
                self.job.assign(self.process.pid)
                self.process.stdin.write(b"start\n")
                self.process.stdin.close()
            else:
                self.process = subprocess.Popen(
                    command, cwd=cwd, env=env, stdin=subprocess.DEVNULL, start_new_session=True)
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

    def owns(self, pid):
        return self.job.contains(pid) if self.job else pid == self.pid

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
