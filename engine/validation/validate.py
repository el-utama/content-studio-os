"""Public artifact validation entry point."""
from pathlib import Path
from .schema import validators
from .semantics import semantic_errors


def validate(kind: str, data: object, root: Path) -> list[str]:
    available = validators()
    if kind not in available:
        raise ValueError(f"Unknown artifact kind: {kind}")
    errors = sorted(available[kind].iter_errors(data),
                    key=lambda error: str(list(error.absolute_path)))
    if errors:
        return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
                for e in errors]
    return semantic_errors(kind, data, root)
