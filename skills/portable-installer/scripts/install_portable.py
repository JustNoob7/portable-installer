"""Portable installer - install software without admin rights on Windows."""

import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


def is_installed(name: str) -> bool:
    """Check if a tool is available in PATH."""
    return shutil.which(name) is not None


def add_to_path(dir_path: str) -> None:
    """Add a directory to the current process PATH (idempotent)."""
    dir_path = str(Path(dir_path))
    current = os.environ.get("PATH", "")
    # Check if already in PATH (case-insensitive on Windows)
    paths = current.split(os.pathsep)
    if any(Path(p).resolve() == Path(dir_path).resolve() for p in paths if p):
        return
    new_path = dir_path + os.pathsep + current if current else dir_path
    os.environ["PATH"] = new_path


def download_file(url: str, dest: str) -> str:
    """Download a file from URL to destination path. Returns dest path."""
    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            # file:// URLs have no status code; HTTP URLs should be 200
            if hasattr(response, "status") and response.status is not None and response.status != 200:
                raise RuntimeError(f"HTTP {response.status} for {url}")
            dest_path.write_bytes(response.read())
    except (urllib.error.URLError, OSError) as e:
        raise RuntimeError(f"Failed to download {url}: {e}") from e
    if not dest_path.exists() or dest_path.stat().st_size == 0:
        raise RuntimeError(f"Download failed or file is empty: {dest}")
    return str(dest_path)


def extract_zip(archive: str, dest: str) -> None:
    """Extract a zip archive to destination directory."""
    dest_path = Path(dest)
    dest_path.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "r") as zf:
        zf.extractall(str(dest_path))


def try_install_winget(name: str) -> bool:
    """Try to install a package via winget. Returns True on success."""
    if not is_installed("winget"):
        return False
    try:
        result = subprocess.run(
            ["winget", "install", "--id", name, "-e", "--silent", "--accept-package-agreements", "--accept-source-agreements"],
            capture_output=True,
            timeout=300,
        )
        return result.returncode == 0
    except Exception:
        return False


def try_install_scoop(name: str) -> bool:
    """Try to install a package via scoop. Returns True on success."""
    if not is_installed("scoop"):
        return False
    try:
        result = subprocess.run(
            ["scoop", "install", name],
            capture_output=True,
            timeout=300,
        )
        return result.returncode == 0
    except Exception:
        return False


def install_auto(name: str, url: str | None = None, method: str = "auto") -> dict:
    """Install a tool using the best available method.

    Args:
        name: Tool/package name
        url: Direct download URL for portable version (used as fallback)
        method: 'auto' (try all), 'winget', 'scoop', or 'portable'

    Returns:
        dict with keys: success, method, path, version
    """
    # Already installed?
    if is_installed(name):
        exe = shutil.which(name)
        return {"success": True, "method": "already_installed", "path": exe, "version": None}

    methods = []
    if method == "auto":
        methods = ["winget", "scoop", "portable"]
    else:
        methods = [method]

    for m in methods:
        if m == "winget":
            if try_install_winget(name):
                exe = shutil.which(name)
                return {"success": True, "method": "winget", "path": exe, "version": None}

        elif m == "scoop":
            if try_install_scoop(name):
                exe = shutil.which(name)
                return {"success": True, "method": "scoop", "path": exe, "version": None}

        elif m == "portable":
            if url is None:
                continue
            install_dir = Path.home() / f"{name}-portable"
            try:
                archive_path = str(install_dir / "_download.tmp")
                download_file(url, archive_path)
                if archive_path.endswith(".zip") or url.endswith(".zip"):
                    extract_zip(archive_path, str(install_dir))
                elif ".7z" in url or url.endswith(".7z.exe"):
                    subprocess.run([archive_path, "-y", f"-o{install_dir}"], capture_output=True, timeout=300)
                # Clean up temp file
                Path(archive_path).unlink(missing_ok=True)
                # Try to find the executable
                exe_candidates = list(install_dir.rglob(f"{name}.exe"))
                if exe_candidates:
                    exe_dir = str(exe_candidates[0].parent)
                    add_to_path(exe_dir)
                    return {"success": True, "method": "portable", "path": str(exe_candidates[0]), "version": None}
                # Also check common subdirs
                for subdir in ["cmd", "bin", "usr/bin"]:
                    candidate = install_dir / subdir / f"{name}.exe"
                    if candidate.exists():
                        add_to_path(str(candidate.parent))
                        return {"success": True, "method": "portable", "path": str(candidate), "version": None}
            except Exception:
                continue

    return {"success": False, "method": None, "path": None, "version": None}


def main():
    """CLI entry point."""
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Install software without admin rights on Windows")
    parser.add_argument("--name", required=True, help="Tool/package name")
    parser.add_argument("--url", default=None, help="Direct download URL for portable version")
    parser.add_argument("--method", default="auto", choices=["auto", "winget", "scoop", "portable"],
                        help="Installation method (default: auto)")
    args = parser.parse_args()

    result = install_auto(args.name, url=args.url, method=args.method)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
