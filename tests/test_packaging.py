import re
import subprocess
import sys
import tarfile
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python 3.10 and earlier
    import tomli as tomllib  # type: ignore[no-redef]


def test_distribution_name_is_normalized_and_unique():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["name"] == "flatten-polymorph"


def test_pyproject_has_no_utf8_bom():
    assert not Path("pyproject.toml").read_bytes().startswith(b"\xef\xbb\xbf")


def test_wheel_filename_pattern_after_build(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--outdir", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    wheels = list(tmp_path.glob("*.whl"))
    assert len(wheels) == 1
    meta = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    version = re.escape(meta["project"]["version"])
    assert re.fullmatch(rf"flatten_polymorph-{version}-py3-none-any\.whl", wheels[0].name)


def test_sdist_is_a_publishable_allowlist(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "build", "--sdist", "--outdir", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    (sdist,) = tmp_path.glob("*.tar.gz")
    with tarfile.open(sdist) as archive:
        paths = {
            member.name.partition("/")[2]
            for member in archive.getmembers()
            if member.isfile()
        }
    allowed = {
        ".gitignore",
        "CONTRIBUTING.md",
        "LICENSE",
        "PKG-INFO",
        "README.md",
        "docs/CLI.md",
        "examples/simple_closed_single.py",
        "pyproject.toml",
    }
    assert allowed <= paths
    assert paths - allowed
    assert all(
        name.startswith(("src/flatten/", "src/flatten_polymorph/")) for name in paths - allowed
    )
