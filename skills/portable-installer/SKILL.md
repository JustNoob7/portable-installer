---
name: portable-installer
description: >
  Use this skill whenever the user needs to install software on a Windows machine
  where admin permissions are restricted or unavailable. Covers: installing via
  winget, Scoop, or downloading portable/zip versions directly. Handles PATH
  configuration, extraction, and verification. Triggers on: "install without admin",
  "portable version", "no permissions", "winget fails", "locked-down machine",
  "put in PATH", or any software install request on a restricted Windows environment.
  Also use when the user wants to set up dev tools (git, node, python, gh, kubectl,
  ffmpeg) on corporate/managed machines. Do NOT use on Linux/Mac or when user has
  admin rights and just wants a normal install.
---

# Portable Installer — Install Software Without Admin Rights on Windows

## Overview

This skill helps you install software on Windows when you don't have admin permissions, UAC is blocked, or the machine is locked down. It follows a fallback chain: winget → Scoop → direct portable download.

## Workflow

### Step 1: Check if already installed

```python
from install_portable import is_installed
if is_installed("git"):
    print("Already installed")
```

Or manually: `where git`, `git --version`

### Step 2: Try winget (may require UAC)

```python
from install_portable import try_install_winget
success = try_install_winget("Git.Git")
```

Or manually: `winget install --id Git.Git -e --source winget`

winget is the simplest option but requires admin rights. If UAC prompt is denied or winget is not available, proceed to Scoop.

### Step 3: Try Scoop (no admin required)

```python
from install_portable import try_install_scoop
success = try_install_scoop("git")
```

Scoop installs to `~/scoop/` without admin rights. If Scoop is not installed, bootstrap it first:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteScope -Scope CurrentUser -Force
irm get.scoop.sh | iex
```

### Step 4: Download portable version directly

If both winget and Scoop fail, download the portable/zip version directly.

```python
from install_portable import download_file, extract_zip, add_to_path
from pathlib import Path

install_dir = Path.home() / "git-portable"
url = "https://github.com/git-for-windows/git/releases/download/v2.53.0.windows.2/PortableGit-2.53.0.2-64-bit.7z.exe"
archive = str(install_dir / "_download.tmp")

download_file(url, archive)

# For .zip files:
extract_zip(archive, str(install_dir))

# For .7z.exe self-extracting archives:
import subprocess
subprocess.run([archive, "-y", f"-o{install_dir}"], capture_output=True, timeout=300)

# Add to PATH
add_to_path(str(install_dir / "cmd"))
```

### Step 5: Verify

```python
from install_portable import is_installed
assert is_installed("git")
```

Or manually: `git --version`

## Using the CLI Script

```bash
# Auto-detect best method
python install_portable.py --name git --url "https://github.com/.../PortableGit-2.53.0.2-64-bit.7z.exe"

# Force a specific method
python install_portable.py --name kubectl --url "https://..." --method portable
```

Output:
```json
{
  "success": true,
  "method": "portable",
  "path": "C:\\Users\\you\\git-portable\\cmd\\git.exe",
  "version": null
}
```

## PATH Management

The script adds directories to the **user-level** PATH (not system-wide) via:

```python
[Environment]::SetEnvironmentVariable('PATH', $newPath, 'User')
```

This writes to `HKCU\Environment` in the registry — persists across reboots, only affects the current user.

**Idempotent:** calling `add_to_path` twice doesn't duplicate entries.

## Python Embeddable + pip Recipe

The standard Python embeddable package (`python-X.Y.Z-embed-amd64.zip`) doesn't include pip by default. Here's how to set it up:

### 1. Download and extract

```powershell
curl -L -o python-embed.zip "https://www.python.org/ftp/python/3.13.3/python-3.13.3-embed-amd64.zip"
Expand-Archive python-embed.zip -DestinationPath C:\Users\$env:USERNAME\python-portable
```

### 2. Enable site packages

Edit `python313._pth` (or your version's `.pth` file):

```
python313.zip
.
import site
```

Uncomment the `import site` line. This allows pip to work.

### 3. Install pip

pypi.org may be blocked on corporate networks. Use a mirror:

```powershell
curl -L -o get-pip.py "https://bootstrap.pypa.io/get-pip.py"
python.exe get-pip.py --index-url https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

Known working mirrors:
- `https://pypi.tuna.tsinghua.edu.cn/simple` (China, fast)
- `https://mirrors.aliyun.com/pypi/simple` (China)
- `https://pypi.org/simple` (default, may be blocked)

### 4. Add to PATH

```powershell
[Environment]::SetEnvironmentVariable('PATH', $env:PATH + ';C:\Users\$env:USERNAME\python-portable;C:\Users\$env:USERNAME\python-portable\Scripts', 'User')
```

### 5. Verify

```powershell
python --version   # Python 3.13.3
pip --version      # pip 26.x.x
```

## Common Issues

| Problem | Solution |
|---------|----------|
| `winget` returns exit code 4 | Needs admin rights. Fall back to Scoop or portable. |
| `scoop` not recognized after install | Open new terminal, or run `~/scoop/shims/scoop` directly |
| pypi.org blocked / connection reset | Use Chinese mirror (`--index-url https://pypi.tuna.tsinghua.edu.cn/simple`) |
| Python embeddable: `No module named pip` | Uncomment `import site` in `python3XX._pth` |
| PATH changes not visible | PATH changes require a new terminal window |
| Downloaded .7z.exe won't extract | Use `7z.exe -y -o<dir>` or download the .zip variant |

## References

See `references/package-registry.md` for a table of known portable sources for popular tools.
