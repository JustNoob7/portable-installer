# portable-installer

A skill for installing software on Windows without admin permissions.

## What It Does

When you're on a locked-down Windows machine (corporate laptop, managed VM, no UAC access), this skill helps you install dev tools by following a fallback chain:

1. **winget** — simplest, but needs admin
2. **Scoop** — no admin, installs to `~/scoop/`
3. **Portable download** — download zip/7z, extract to user directory, add to PATH

## Structure

```
portable-installer/
├── README.md
├── LICENSE                          # MIT
├── skills/
│   └── portable-installer/
│       ├── SKILL.md                 # Skill instructions for LLMs
│       ├── scripts/
│       │   └── install_portable.py  # Python script for automated install
│       └── references/
│           └── package-registry.md  # Known portable sources for popular tools
└── tests/
    └── test_install_portable.py     # Pytest tests (TDD, 14 tests)
```

## Quick Start

### As a Skill (for Claude Code / opencode)

Install the skill directory into your agent's skills folder. The skill will automatically trigger when you ask to install software without admin rights.

### As a Script

```bash
# Auto-detect best install method
python install_portable.py --name git --url "https://github.com/.../PortableGit-2.53.0.2-64-bit.7z.exe"

# Force portable method
python install_portable.py --name gh --url "https://github.com/cli/cli/releases/download/v2.67.0/gh_2.67.0_windows_amd64.zip" --method portable
```

### As a Library

```python
from install_portable import is_installed, install_auto

if not is_installed("git"):
    result = install_auto("git", url="https://github.com/.../PortableGit-2.53.0.2-64-bit.7z.exe")
    print(result)
```

## Supported Tools

See [package-registry.md](skills/portable-installer/references/package-registry.md) for a full list of known portable sources including: Git, Node.js, Python, GitHub CLI, kubectl, ffmpeg, ripgrep, fd, jq, and more.

## Requirements

- Windows 10/11
- Python 3.10+
- No admin rights needed (except for winget path)

## Tests

```bash
pip install pytest
pytest tests/ -v
```

## License

MIT
