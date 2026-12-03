"""Run one program two ways and see that nothing differs.

The reference is the interpreter. Every other runner must print the same, report
the same errors and exit the same. The other runners are `compile` with
`run --compiled`, and, for the programs it can compile, `compile --native`.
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


def _deflang(folder: Path, *arguments, typed: str = "") -> Outcome:
    environment = dict(os.environ, PYTHONPATH=str(interpreter.INTERPRETER.parent),
                       PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run([sys.executable, "-m", "deflang", *arguments], cwd=folder, env=environment,
                          capture_output=True, text=True, timeout=120, input=typed)

    def plain(text):
        return _COLOR.sub("", text).replace(str(folder), "<program>")

    return Outcome(plain(done.stdout), plain(done.stderr), done.returncode)


def reference(folder: Path, typed: str = "") -> Outcome:
    return _deflang(folder, "run", "--interpreter", ".", typed=typed)


def build(folder: Path, typed: str = "") -> Outcome:
    compiled = _deflang(folder, "compile", ".")
    if compiled.exit or not (folder / "build" / "main.defbuild").is_file():
        return compiled  # a program that cannot be built differs, unless it fails the same way
    return _deflang(folder, "run", "--compiled", ".", typed=typed)


NATIVE_COMPILER = interpreter.INTERPRETER / "native" / "compiler" / "target" / "release" / "deflang-native"


def native(folder: Path, typed: str = "") -> Outcome:
    compiled = _deflang(folder, "compile", "--native", ".")
    executable = folder / "build" / "main"
    if compiled.exit or not executable.is_file():
        return compiled
    done = subprocess.run([str(executable)], cwd=folder, capture_output=True, text=True, timeout=120,
                          input=typed, env={"DEFLANG_COUNT_OBJECTS": "1"})
    errors = done.stderr
    if not done.returncode:  # a finished program leaves no object it made; a count that stays differs
        errors = errors.replace("objects left: 0\n", "", 1)
    return Outcome(done.stdout, errors, done.returncode)


RUNNERS = {"build": build}


def outcomes(files: dict, libraries=("core",), runners=RUNNERS, typed: str = "") -> dict:
    """{runner: Outcome} of the program `files` ({name: text}), the reference included.
    Each runner gets a fresh folder, so none sees what another wrote, and is given
    `typed` as its input."""
    found = {}
    for name, runner in {"reference": reference, **runners}.items():
        folder = Path(tempfile.mkdtemp(prefix="deflang-differential-")).resolve()
        try:
            interpreter.link_libraries(folder, *libraries)
            for file, text in files.items():
                (folder / file).parent.mkdir(parents=True, exist_ok=True)
                (folder / file).write_text(text)
            found[name] = runner(folder, typed)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    return found
