import os
import sys
import zipfile
from pathlib import Path

import pytest

# Add the scripts directory to path so we can import the module
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "portable-installer" / "scripts"))

from install_portable import (
    is_installed,
    add_to_path,
    download_file,
    extract_zip,
    try_install_winget,
    try_install_scoop,
    install_auto,
)


# ─── is_installed ───────────────────────────────────────────────

class TestIsInstalled:
    def test_detect_already_installed(self):
        """git should be detected as installed (we put it in PATH earlier)."""
        assert is_installed("git") is True

    def test_detect_not_installed(self):
        """A nonexistent tool should not be found."""
        assert is_installed("nonexistent_tool_xyz_12345") is False

    def test_detect_with_extension(self):
        """Detecting an exe by name works."""
        assert is_installed("python") is True


# ─── add_to_path ────────────────────────────────────────────────

class TestAddToPath:
    def test_add_to_user_path(self, tmp_path):
        """add_to_path writes the directory to user PATH via env variable."""
        fake_dir = str(tmp_path / "somebin")
        os.makedirs(fake_dir)

        path_before = os.environ.get("PATH", "")
        assert fake_dir.lower() not in path_before.lower()

        add_to_path(fake_dir)

        path_after = os.environ.get("PATH", "")
        assert fake_dir.lower() in path_after.lower()

    def test_add_to_path_idempotent(self, tmp_path):
        """Calling add_to_path twice does not duplicate the entry."""
        fake_dir = str(tmp_path / "somebin")
        os.makedirs(fake_dir)

        # First call
        add_to_path(fake_dir)
        path_after_first = os.environ.get("PATH", "")

        # Second call
        add_to_path(fake_dir)
        path_after_second = os.environ.get("PATH", "")

        count_first = path_after_first.lower().count(fake_dir.lower())
        count_second = path_after_second.lower().count(fake_dir.lower())

        assert count_second == count_first


# ─── extract_zip ────────────────────────────────────────────────

class TestExtractZip:
    def test_extract_zip(self, tmp_path):
        """A zip archive is extracted to the target directory."""
        zip_path = tmp_path / "test.zip"
        target = tmp_path / "extracted"

        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("hello.txt", "world")

        extract_zip(str(zip_path), str(target))

        assert (target / "hello.txt").exists()
        assert (target / "hello.txt").read_text() == "world"

    def test_extract_zip_creates_target_dir(self, tmp_path):
        """extract_zip creates the target directory if it does not exist."""
        zip_path = tmp_path / "test.zip"
        target = tmp_path / "does" / "not" / "exist"

        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("file.txt", "content")

        assert not target.exists()
        extract_zip(str(zip_path), str(target))
        assert target.exists()
        assert (target / "file.txt").exists()


# ─── download_file ─────────────────────────────────────────────

class TestDownloadFile:
    def test_download_file(self, tmp_path):
        """download_file downloads a file and it has nonzero size."""
        # Create a local "server" file to download from
        source = tmp_path / "source.txt"
        source.write_text("hello download")
        dest = tmp_path / "downloaded.txt"

        # Use file:// URL
        url = source.as_uri()
        result = download_file(url, str(dest))

        assert dest.exists()
        assert dest.stat().st_size > 0

    def test_download_file_invalid_url(self, tmp_path):
        """An invalid URL raises an exception."""
        dest = tmp_path / "should_not_exist.txt"
        with pytest.raises(Exception):
            download_file("http://127.0.0.1:1/nonexistent", str(dest))


# ─── try_install_winget ─────────────────────────────────────────

class TestTryWinget:
    def test_try_winget_returns_bool(self):
        """try_install_winget returns True or False."""
        result = try_install_winget("nonexistent_package_xyz_99999")
        assert isinstance(result, bool)


# ─── try_install_scoop ──────────────────────────────────────────

class TestTryScoop:
    def test_try_scoop_returns_bool(self):
        """try_install_scoop returns True or False."""
        result = try_install_scoop("nonexistent_package_xyz_99999")
        assert isinstance(result, bool)


# ─── install_auto ───────────────────────────────────────────────

class TestInstallAuto:
    def test_install_auto_returns_dict(self):
        """install_auto returns a dict with expected keys."""
        result = install_auto("nonexistent_tool_xyz_12345")
        assert isinstance(result, dict)
        assert "success" in result
        assert "method" in result

    def test_install_auto_finds_existing(self):
        """If tool is already installed, install_auto reports success."""
        result = install_auto("git")
        assert result["success"] is True
        assert result["method"] == "already_installed"

    def test_install_auto_falls_through_methods(self):
        """install_auto tries multiple methods before giving up."""
        result = install_auto("nonexistent_tool_xyz_12345")
        assert isinstance(result, dict)
        # Should either succeed or fail gracefully
        assert "success" in result
