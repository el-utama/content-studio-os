"""Double-click launcher for the local Content Studio panel."""
from pathlib import Path
import runpy
import sys

if sys.version_info[:2] != (3, 14):
    message = "Content Studio memerlukan Python 3.14. Buka file ini dengan Python 3.14."
    try:
        from tkinter import Tk, messagebox
        window = Tk()
        window.withdraw()
        messagebox.showerror("Content Studio", message)
        window.destroy()
    except ImportError:
        print(message, file=sys.stderr)
    raise SystemExit(1)

runpy.run_path(str(Path(__file__).resolve().parent / "scripts/studio_panel.py"), run_name="__main__")
