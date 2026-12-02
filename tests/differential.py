"""Run one program two ways and see that nothing differs.

The reference is the interpreter. Every other runner must print the same, report
the same errors and exit the same. Today the only other runner is `compile` and
`run --compiled`; a native executable is added to RUNNERS when there is one.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interpreter  # noqa: E402  sets up the interpreter and the offline libraries

_COLOR = re.compile(r"\x1b\[[0-9;]*m")


@dataclass(frozen=True)
class Outcome:
    """What a person running the program sees."""
    output: str
    errors: str
    exit: int


def _deflang(folder: Path, *arguments) -> Outcome:
    environment = dict(os.environ, PYTHONPATH=str(interpreter.INTERPRETER.parent),
                       PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-m", "deflang", *arguments], cwd=folder, env=environment,
                          capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)

    def plain(text):
        return _COLOR.sub("", text).replace(str(folder), "<program>")

    return Outcome(plain(done.stdout), plain(done.stderr), done.returncode)


def reference(folder: Path) -> Outcome:
    return _deflang(folder, "run", "--interpreter", ".")


def build(folder: Path) -> Outcome:
    compiled = _deflang(folder, "compile", ".")
    if compiled.exit or not (folder / "build" / "main.defbuild").is_file():
        return compiled  # a program that cannot be built differs, unless it fails the same way
    return _deflang(folder, "run", "--compiled", ".")


RUNNERS = {"build": build}


def outcomes(files: dict, libraries=("core",)) -> dict:
    """{runner: Outcome} of the program `files` ({name: text}), the reference included.
    Each runner gets a fresh folder, so none sees what another wrote."""
    found = {}
    for name, runner in {"reference": reference, **RUNNERS}.items():
        folder = Path(tempfile.mkdtemp(prefix="deflang-differential-")).resolve()
        try:
            interpreter.link_libraries(folder, *libraries)
            for file, text in files.items():
                (folder / file).write_text(text)
            found[name] = runner(folder)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    return found
