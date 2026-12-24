"""Open the local Content Studio control panel."""
import argparse
import os
from pathlib import Path
import sys
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.environment.runtime import require_python
from engine.studio.panel_server import PanelServer


def main():
    require_python()
    os.environ["STUDIO_BACKGROUND"] = "1"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser automatically")
    args = parser.parse_args()
    with PanelServer(ROOT) as server:
        if sys.stdout is not None:
            print(f"Content Studio: {server.origin}", flush=True)
        if not args.no_browser:
            try:
                opened = webbrowser.open(server.origin)
            except webbrowser.Error:
                opened = False
            if not opened:
                try:
                    from tkinter import Tk, messagebox
                    window = Tk()
                    window.withdraw()
                    messagebox.showinfo("Content Studio", "Buka alamat ini di browser: " + server.origin)
                    window.destroy()
                except ImportError:
                    pass
        try:
            server.serve_forever(poll_interval=0.3)
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
