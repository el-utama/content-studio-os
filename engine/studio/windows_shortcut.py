"""Create a current-user desktop shortcut after an explicit panel action."""
import os
from pathlib import Path
import subprocess

SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$desktop = if ($env:STUDIO_LINK_DESKTOP) { $env:STUDIO_LINK_DESKTOP } else { [Environment]::GetFolderPath('DesktopDirectory') }
if ([string]::IsNullOrWhiteSpace($desktop)) { throw 'Desktop unavailable' }
$destination = Join-Path $desktop 'Content Studio.lnk'
if ([IO.File]::Exists($destination)) { exit 3 }
$temp = Join-Path $desktop (([guid]::NewGuid().ToString()) + '.lnk')
try {
    $shell = New-Object -ComObject WScript.Shell
    $link = $shell.CreateShortcut($temp)
    $link.TargetPath = $env:STUDIO_LINK_TARGET
    $link.WorkingDirectory = $env:STUDIO_LINK_ROOT
    $link.Description = 'Content Studio'
    $link.Save()
    [IO.File]::Move($temp, $destination)
} finally {
    if ([IO.File]::Exists($temp)) { [IO.File]::Delete($temp) }
}
"""


def available(root: Path) -> bool:
    target = root / "Content Studio.exe"
    return os.name == "nt" and target.is_file() and not target.is_symlink()


def create(root: Path, desktop: Path | None = None) -> None:
    if not available(root):
        raise ValueError("Peluncur Windows belum tersedia di folder ini.")
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    env = {**os.environ, "STUDIO_LINK_TARGET": str((root / "Content Studio.exe").resolve()),
           "STUDIO_LINK_ROOT": str(root.resolve()),
           "STUDIO_LINK_DESKTOP": str(desktop.resolve()) if desktop else ""}
    result = subprocess.run([str(powershell), "-NoProfile", "-NonInteractive", "-Command", SCRIPT],
                            env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
                            creationflags=subprocess.CREATE_NO_WINDOW, check=False)
    if result.returncode == 3:
        raise ValueError("Shortcut Content Studio sudah ada. Hapus atau pindahkan secara manual jika ingin menggantinya.")
    if result.returncode:
        raise ValueError("Shortcut gagal dibuat. Periksa izin folder Desktop.")
