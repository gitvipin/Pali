"""Offline release workflow integration tests (python -m unittest discover -s tools)."""

import hashlib
import json
import os
from pathlib import Path
import pty
import shutil
import subprocess
import sys
import tempfile
import unittest
import venv

import packaging


ROOT = Path(__file__).resolve().parents[1]
WHEEL = "pali-1.2.0-py3-none-any.whl"
SDIST = "pali-1.2.0.tar.gz"
BUILD = """
import os, runpy, sys
from pathlib import Path
mode = os.environ.get("BUILD_MODE")
out = Path(sys.argv[sys.argv.index("--outdir") + 1])
source = Path(sys.argv[-1])
assert not (source / "untracked.py").exists()
assert "--no-isolation" not in sys.argv
version = runpy.run_path(str(source / "pali/_version.py"))["__version__"]
out.mkdir()
(out / f"pali-{version}-py3-none-any.whl").write_bytes(b"wheel")
if mode == "fail":
    sys.exit(17)
if mode != "incomplete":
    (out / f"pali-{version}.tar.gz").write_bytes(b"sdist")
"""
TWINE = """
import hashlib, json, os, sys
from pathlib import Path
args = sys.argv[1:]
if args[0] == "check":
    assert args[1] == "--strict"
    sys.exit(int(os.environ.get("CHECK_STATUS", 0)))
assert args[:2] == ["upload", "--repository"]
assert args[2] in ("testpypi", "pypi")
assert "TWINE_REPOSITORY_URL" not in os.environ
assert os.environ["TWINE_PASSWORD"] == "synthetic-test-token"
assert len(args[3:]) == 2
print(json.dumps({
    "repository": args[2],
    "hashes": {Path(f).name: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in args[3:]},
}))
sys.exit(int(os.environ.get("UPLOAD_STATUS", 0)))
"""


def mock_environment(directory):
    """Create an environment whose Build and Twine modules cannot reach a server."""
    venv.EnvBuilder().create(directory)
    executable = directory / "bin/python"
    site = Path(subprocess.check_output(
        [executable, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
        text=True,
    ).strip())
    shutil.copytree(Path(packaging.__file__).parent, site / "packaging")
    (site / "build.py").write_text(BUILD)
    twine = site / "twine"
    twine.mkdir()
    (twine / "__init__.py").touch()
    (twine / "__main__.py").write_text(TWINE)
    (twine / "exceptions.py").write_text("class TwineException(Exception): pass\n")
    (twine / "utils.py").write_text("""
import os
DEFAULT_CONFIG_FILE = "unused"
def get_repository_from_config(config, repo):
    host = "test.pypi.org" if repo == "testpypi" else "upload.pypi.org"
    return {"repository": os.environ.get("MOCK_REPOSITORY", f"https://{host}/legacy/")}
""")
    return executable, site


class ReleaseWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.python, cls.site = mock_environment(Path(temporary.name) / "venv")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repo = self.root / "checkout"
        self.repo.mkdir()
        self.dist = self.repo / ".pali-release/dist"
        for name in ("run.sh", ".gitignore", "tools/release.py"):
            destination = self.repo / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, destination)
        (self.repo / "pali").mkdir()
        (self.repo / "pali/_version.py").write_text("__version__ = '1.2.0'\n")
        (self.repo / "tests.sh").write_text("touch regression-ran; exit 97\n")
        self.git("init", "-q")
        self.git("add", ".")
        self.commit()
        (self.repo / "untracked.py").write_text("keep me")
        (self.repo / "dist").mkdir()
        (self.repo / "dist/old.whl").write_text("keep me too")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True)

    def commit(self):
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Fixture", "--allow-empty")

    def run_release(self, *args, status=0, confirmation=None, **settings):
        env = dict(os.environ, PATH=f"{self.python.parent}:{os.environ['PATH']}",
                   TWINE_PASSWORD="synthetic-test-token",
                   TWINE_REPOSITORY_URL="https://invalid.example/", **settings)
        command = ["sh", self.repo / "run.sh", *args]
        if confirmation is None:
            result = subprocess.run(command, cwd=self.root, env=env, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, timeout=20)
        else:
            with subprocess.Popen(command, cwd=self.root, env=env, stdin=self.terminal(confirmation),
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
                output, errors = proc.communicate(timeout=20)
                result = subprocess.CompletedProcess(command, proc.returncode, output, errors)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertNotIn("synthetic-test-token", result.stdout + result.stderr)
        self.assertFalse((self.repo / "regression-ran").exists())
        return result

    def terminal(self, answer):
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        os.write(master, (answer + "\n").encode())
        return slave

    def test_default_builds_checks_and_never_uploads(self):
        result = self.run_release()
        self.assertEqual(set(os.listdir(self.dist)), {WHEEL, SDIST, "manifest.json"})
        self.assertIn("Package version: 1.2.0", result.stdout)
        self.assertNotIn("Target repository", result.stdout)
        self.assertEqual((self.repo / "untracked.py").read_text(), "keep me")
        self.assertEqual((self.repo / "dist/old.whl").read_text(), "keep me too")

    def test_new_build_replaces_old_artifacts(self):
        self.run_release("build")
        (self.repo / "pali/_version.py").write_text("__version__ = '2.0.0'\n")
        self.git("add", "pali/_version.py")
        self.commit()
        self.run_release("build", CHECK_STATUS="19")
        self.assertEqual(set(os.listdir(self.dist)),
                         {"pali-2.0.0-py3-none-any.whl", "pali-2.0.0.tar.gz", "manifest.json"})

    def test_failed_or_incomplete_build_invalidates_previous_release(self):
        for mode, status in (("fail", 17), ("incomplete", 1)):
            with self.subTest(mode=mode):
                self.run_release("build")
                self.run_release(status=status, BUILD_MODE=mode, CHECK_STATUS="19")
                self.run_release("testpypi", status=1)

    def test_missing_tools(self):
        stub = self.site / "build.py"
        missing = stub.with_suffix(".disabled")
        stub.rename(missing)
        try:
            result = self.run_release("build", status=1)
            self.assertIn("python -m pip install build", result.stderr)
        finally:
            missing.rename(stub)

    def test_validation_rejects_bad_artifacts_and_provenance(self):
        for filename, replacement in (
            (WHEEL, None), (SDIST, None), (WHEEL, b"changed"),
            ("manifest.json", None), ("manifest.json", b"{}"),
            ("manifest.json", b"{broken"), ("unexpected.whl", b"extra"),
        ):
            with self.subTest(filename=filename, replacement=replacement):
                self.run_release("build")
                path = self.dist / filename
                if replacement is None:
                    path.unlink()
                else:
                    path.write_bytes(replacement)
                self.run_release("check", status=1, BUILD_MODE="fail")
                self.run_release("testpypi", status=1)
                if filename == "unexpected.whl":
                    self.run_release("build", status=1)
                    self.assertEqual(path.read_bytes(), replacement)
                    path.unlink()
        self.run_release("build")
        (self.dist / WHEEL).rename(self.dist / WHEEL.replace("1.2.0", "2.0.0"))
        self.run_release("check", status=1)

    def test_default_and_upload_propagate_strict_validation_failure(self):
        self.run_release(status=19, CHECK_STATUS="19")
        self.run_release("testpypi", status=19, CHECK_STATUS="19", BUILD_MODE="fail")
        self.run_release("check", BUILD_MODE="fail")

    def test_upload_retry_and_identical_bytes(self):
        self.run_release("build")
        manifest = (self.dist / "manifest.json").read_bytes()
        hashes = {file: hashlib.sha256((self.dist / file).read_bytes()).hexdigest()
                  for file in (WHEEL, SDIST)}
        for repo, answer, status in (("testpypi", None, 23), ("testpypi", None, 0), ("pypi", "yes", 0)):
            result = self.run_release(repo, confirmation=answer, status=status,
                                      BUILD_MODE="fail", UPLOAD_STATUS=str(status))
            report = json.loads(result.stdout[result.stdout.index('{"repository":'):])
            self.assertEqual(report, {"repository": repo, "hashes": hashes})
            self.assertEqual((self.dist / "manifest.json").read_bytes(), manifest)
            for name, digest in hashes.items():
                self.assertEqual(hashlib.sha256((self.dist / name).read_bytes()).hexdigest(), digest)
        self.assertNotIn(b"synthetic-test-token", manifest)

    def test_production_requires_confirmation(self):
        self.run_release("build")
        for answer in (None, "no"):
            result = self.run_release("pypi", status=1, confirmation=answer, UPLOAD_STATUS="23")
            self.assertIn("https://upload.pypi.org/legacy/", result.stdout)
            self.assertNotIn('"hashes"', result.stdout)

    def test_rejects_dirty_stale_and_redirected_upload(self):
        self.run_release("build")
        self.run_release("testpypi", status=1, MOCK_REPOSITORY="https://upload.pypi.org/legacy/")
        path = self.repo / "pali/_version.py"
        with path.open("a") as stream:
            stream.write("# dirty\n")
        self.run_release("testpypi", status=1)
        self.git("restore", "pali/_version.py")
        self.commit()
        self.run_release("testpypi", status=1)

    def test_invalid_command(self):
        self.assertIn("usage:", self.run_release("unknown", status=2).stderr)
        self.assertFalse(self.dist.exists())
