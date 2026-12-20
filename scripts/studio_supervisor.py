"""Internal entry point for the per-repository gateway supervisor."""
import argparse
import os
from pathlib import Path
import time
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.hermes_local.home import verify_home, verify_gateway_home
from engine.hermes_local.process import isolated_env, verify_config_paths
from engine.studio.supervisor import supervise
from engine.studio.state import read_state, release, write_json


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--instance", required=True)
    parser.add_argument("--hermes", required=True)
    args = parser.parse_args()
    lock = ROOT / ".studio-runtime" / "gateway.lock"
    state = read_state(lock)
    if state["instance"] != args.instance:
        raise ValueError("Studio instance changed")
    state.update(supervisor_pid=os.getpid(), updated_at=time.time())
    write_json(lock / "state.json", state)
    try:
        home = verify_home(ROOT)
        verify_gateway_home(ROOT, home)
        env = isolated_env(home)
        verify_config_paths(args.hermes, ROOT, home, env)
    except BaseException:
        release(lock, args.instance, {"instance": args.instance, "reason": "validation_failed"})
        raise
    return supervise(lock, args.instance, [args.hermes, "gateway", "run", "--no-supervise"], ROOT, env)


if __name__ == "__main__":
    sys.exit(main())
