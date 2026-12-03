"""Shared paths and small helpers for the tests. Standard library only."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ADD_APP = ROOT / "plugins" / "app-skill-creator" / "skills" / "add-app"
KIT = ADD_APP / "assets" / "kit"
SCRIPTS = ADD_APP / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"


def run(script, *args):
    """Run one of the creator's scripts; returns the finished process."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script)] + [str(a) for a in args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
    )


def snapshot(folder):
    """{relative path: bytes, or None for a folder} for everything under folder."""
    folder = pathlib.Path(folder)
    return {
        p.relative_to(folder).as_posix(): (p.read_bytes() if p.is_file() else None)
        for p in sorted(folder.rglob("*"))
    }


class TempCase:
    """Mixin: self.tmp is a folder removed after each test; self.copy() copies a fixture into it."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def copy(self, fixture):
        target = self.tmp / fixture
        shutil.copytree(str(FIXTURES / fixture), str(target))
        return target
