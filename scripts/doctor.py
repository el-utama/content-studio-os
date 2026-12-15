"""Report runtime availability without installing dependencies."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.environment.doctor import inspect

if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2))
