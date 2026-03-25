# Package Registry — Known Portable Sources

Table of portable/standalone download sources for popular dev tools on Windows.

## Dev Tools

| Tool | Portable Source | Format | Exec Path | Notes |
|------|----------------|--------|-----------|-------|
| Git | [github.com/git-for-windows/git/releases](https://github.com/git-for-windows/git/releases) | 7z.exe | `cmd/git.exe` | Use `PortableGit-*-64-bit.7z.exe` |
| Node.js | [nodejs.org/dist](https://nodejs.org/dist/) | zip | `node.exe` | Use `node-v*-win-x64.zip` |
| Python | [python.org/ftp](https://www.python.org/ftp/python/) | zip | `python.exe` | Embeddable: `python-*-embed-amd64.zip`. Needs `import site` in `python3XX._pth` for pip. See SKILL.md for full recipe. |
| GitHub CLI | [github.com/cli/cli/releases](https://github.com/cli/cli/releases) | zip | `bin/gh.exe` | Use `gh_*_windows_amd64.zip` |
| kubectl | [kubernetes.io/releases](https://kubernetes.io/releases/) | exe | `kubectl.exe` | Single binary, just download and put in PATH |
| ffmpeg | [github.com/BtbN/FFmpeg-Builds/releases](https://github.com/BtbN/FFmpeg-Builds/releases) | zip | `bin/ffmpeg.exe` | Use `ffmpeg-*-win64-gpl.zip` |
| ripgrep | [github.com/BurntSushi/ripgrep/releases](https://github.com/BurntSushi/ripgrep/releases) | zip | `rg.exe` | Use `ripgrep-*-x86_64-pc-windows-msvc.zip` |
| fd | [github.com/sharkdp/fd/releases](https://github.com/sharkdp/fd/releases) | zip | `fd.exe` | Use `fd-*-x86_64-pc-windows-msvc.zip` |
| jq | [github.com/jqlang/jq/releases](https://github.com/jqlang/jq/releases) | exe | `jq.exe` | Single binary: `jq-win64.exe` |
| 7-Zip | [7-zip.org/download.html](https://www.7-zip.org/download.html) | exe | `7z.exe` | Use `.7z` portable or install to user dir |

## Package Managers (No Admin)

| Manager | Install Command | Notes |
|---------|----------------|-------|
| Scoop | `irm get.scoop.sh \| iex` | Installs to `~/scoop/`, no admin needed |
| Chocolatey | May need admin | Less useful for no-admin scenarios |
| winget | Built-in on Win11 | Requires admin for most installs |

## Python Mirrors (When pypi.org is Blocked)

| Mirror | URL | Region |
|--------|-----|--------|
| Tsinghua | `https://pypi.tuna.tsinghua.edu.cn/simple` | China |
| Aliyun | `https://mirrors.aliyun.com/pypi/simple` | China |
| USTC | `https://pypi.mirrors.ustc.edu.cn/simple` | China |
| Douban | `https://pypi.douban.com/simple` | China |

Usage:
```bash
pip install <package> --index-url https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn
```

## Generic Portable Install Pattern

For tools not listed above, follow this pattern:

1. Go to the tool's GitHub releases page
2. Download the `*-windows-amd64.zip` or `*-win64.zip` variant
3. Extract to `%USERPROFILE%\<tool>-portable`
4. Find the `.exe` file (usually in `bin/` or root)
5. Add the directory containing the `.exe` to PATH:
   ```powershell
   [Environment]::SetEnvironmentVariable('PATH', $env:PATH + ';C:\Users\$env:USERNAME\<tool>-portable\bin', 'User')
   ```
