"""Build a standalone Windows .exe for RCT Table Verifier via PyInstaller."""
from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "engine" / "desktop_app.py"
DIST_EXE = ROOT / "dist" / "RCT_Table_Verifier.exe"
CHECKSUM_PATH = ROOT / "dist" / "SHA256SUMS.txt"


def main() -> None:
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "RCT_Table_Verifier",
        "--specpath",
        str(ROOT / "build"),
        "--collect-data",
        "docx",
        "--exclude-module",
        "pandas",
        "--exclude-module",
        "pypdfium2",
        "--exclude-module",
        "matplotlib",
        "--exclude-module",
        "pytest",
        str(ENTRY),
    ]
    print("Running:", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)
    if not DIST_EXE.exists():
        raise FileNotFoundError(f"Expected executable not found: {DIST_EXE}")

    sha256 = hashlib.sha256(DIST_EXE.read_bytes()).hexdigest()
    size = DIST_EXE.stat().st_size
    CHECKSUM_PATH.write_text(f"{sha256}  {DIST_EXE.name}\n", encoding="utf-8")
    print(f"Built {DIST_EXE} ({size} bytes) | SHA-256: {sha256}", flush=True)


if __name__ == "__main__":
    main()
