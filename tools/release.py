"""Local build, validation and publication for Pali (invoked by run.sh)."""

import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tarfile
import tempfile

PACKAGE = "pali"
STATE = Path(".pali-release")
DIST = STATE / "dist"
MANIFEST = "manifest.json"
REPOSITORIES = {
    "testpypi": "https://test.pypi.org/legacy/",
    "pypi": "https://upload.pypi.org/legacy/",
}
RELEASE_FILENAME = re.compile(r"pali-[^/]+\.(?:whl|tar\.gz)")


class ReleaseError(Exception):
    pass


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def source_identity():
    commit = git("rev-parse", "--verify", "HEAD")
    if git("status", "--porcelain", "--untracked-files=no", "--ignore-submodules=none"):
        raise ReleaseError("Release operations require a clean tracked working tree, including the index.")
    version = runpy.run_path("pali/_version.py")["__version__"]
    return {"package": PACKAGE, "version": version, "commit": commit, "clean": True}


def require_tool(name):
    if importlib.util.find_spec(name) is None:
        raise ReleaseError(f"Missing {name}; install it in the active environment: python -m pip install {name}")


def python_module(name, *args, env=None):
    subprocess.run([sys.executable, "-I", "-m", name, *args], check=True, env=env)


def distributions(directory, version, expected_manifest=False):
    from packaging.utils import parse_sdist_filename, parse_wheel_filename
    from packaging.version import Version

    files = {path.name: path for path in directory.iterdir()}
    if expected_manifest:
        files.pop(MANIFEST)
    wheels = [path for path in files.values() if path.suffix == ".whl"]
    sdists = [path for path in files.values() if path.name.endswith(".tar.gz")]
    if len(files) != 2 or len(wheels) != 1 or len(sdists) != 1:
        raise ReleaseError("Expected exactly one wheel and one source distribution, with no extra files.")
    artifacts = [wheels[0], sdists[0]]
    for path, parse in zip(artifacts, (parse_wheel_filename, parse_sdist_filename)):
        if path.is_symlink() or not path.is_file():
            raise ReleaseError(f"Not a regular distribution file: {path}")
        name, parsed_version, *_ = parse(path.name)
        if name != PACKAGE or parsed_version != Version(version):
            raise ReleaseError(f"{path.name} does not match {PACKAGE} {version}.")
    return artifacts


def checksums(artifacts):
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in artifacts}


def describe(identity, artifacts):
    print(f"Package version: {identity['version']}\nArtifacts:", flush=True)
    for path in artifacts:
        print(f"  {path.resolve()}", flush=True)


def build():
    # Invalidate the old build before starting; even a failed replacement must
    # not leave the previous distributions eligible for accidental publication.
    (DIST / MANIFEST).unlink(missing_ok=True)
    identity = source_identity()
    require_tool("build")
    if DIST.exists():
        for path in DIST.iterdir():
            if path.is_symlink() or not path.is_file() or not RELEASE_FILENAME.fullmatch(path.name):
                raise ReleaseError(f"Move the unexpected entry out of the release directory: {path}")
    with tempfile.TemporaryDirectory(dir=STATE, prefix="build-") as work:
        work = Path(work)
        source = work / "source"
        source.mkdir()
        archive = work / "source.tar"
        with archive.open("wb") as stream:
            subprocess.run(
                ["git", "archive", "--format=tar", identity["commit"]],
                stdout=stream,
                check=True,
            )
        subprocess.run(["tar", "-xf", archive, "-C", source], check=True)
        output = work / "dist"
        python_module("build", "--outdir", output.resolve(), source.resolve())
        artifacts = distributions(output, identity["version"])
        if source_identity() != identity:
            raise ReleaseError("Source changed during the build; run sh run.sh build again.")
        manifest = {**identity, "sha256": checksums(artifacts)}
        (output / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if DIST.exists():
            DIST.rename(work / "previous")
        output.rename(DIST)
    describe(identity, [DIST / path.name for path in artifacts])


def existing_artifacts():
    identity = source_identity()
    manifest_path = DIST / MANIFEST
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ReleaseError("No build manifest; run sh run.sh build.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("clean") is not True:
        raise ReleaseError("Invalid clean-build provenance; run sh run.sh build.")
    if any(manifest.get(key) != value for key, value in identity.items()):
        raise ReleaseError("Build provenance does not match the current commit or version; run sh run.sh build.")
    artifacts = distributions(DIST, identity["version"], expected_manifest=True)
    if manifest.get("sha256") != checksums(artifacts):
        raise ReleaseError("Distribution checksums do not match the build manifest; run sh run.sh build.")
    return identity, artifacts, manifest


def check():
    require_tool("twine")
    identity, artifacts, manifest = existing_artifacts()
    python_module("twine", "check", "--strict", *artifacts)
    describe(identity, artifacts)
    return identity, artifacts, manifest


def upload(repository):
    from twine import exceptions, utils

    target = REPOSITORIES[repository]
    try:
        config = utils.get_repository_from_config(utils.DEFAULT_CONFIG_FILE, repository)
    except exceptions.TwineException as exc:
        raise ReleaseError(f"Cannot load Twine configuration for {repository}; check your .pypirc.") from exc
    if config["repository"] != target:
        raise ReleaseError(f"Twine configuration for {repository} must point to {target}.")

    checked = check()
    print(f"Target repository: {target}", flush=True)
    if repository == "pypi":
        if not sys.stdin.isatty():
            raise ReleaseError("Production upload requires an interactive terminal.")
        if input("Type yes to upload to production PyPI: ") != "yes":
            raise ReleaseError("Production upload cancelled.")

    if existing_artifacts() != checked:
        raise ReleaseError("Build changed after validation; retry publication.")
    # The command selects the named .pypirc section, not a URL supplied by the
    # environment. Leave Twine's authentication environment intact.
    env = os.environ.copy()
    env.pop("TWINE_REPOSITORY_URL", None)
    python_module("twine", "upload", "--repository", repository, *checked[1], env=env)


def main():
    parser = argparse.ArgumentParser(prog="sh run.sh")
    parser.add_argument("command", nargs="?", choices=("build", "check", *REPOSITORIES))
    command = parser.parse_args().command

    try:
        if STATE.is_symlink() or DIST.is_symlink():
            raise ReleaseError("Release directories must not be symbolic links.")
        STATE.mkdir(exist_ok=True)
        with (STATE / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if command in (None, "build"):
                build()
            if command in (None, "check"):
                check()
            if command in REPOSITORIES:
                require_tool("twine")
                upload(command)
    except subprocess.CalledProcessError as exc:
        return exc.returncode if exc.returncode > 0 else 128 - exc.returncode
    except EOFError:
        print("Release error: production confirmation unavailable.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nRelease operation interrupted.", file=sys.stderr)
        return 130
    except (ReleaseError, OSError, ValueError) as exc:
        print(f"Release error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
