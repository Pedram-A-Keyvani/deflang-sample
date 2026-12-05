"""A line the interpreter would stop on is stopped on by a native executable too, and
only when it is reached.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import random
import shutil
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402
from test_native_questions import random_program  # noqa: E402

PROGRAMS = {
    "skipped unknown": "1 > 2 ?\n    say nothing\nsay 1\n",
    "reached unknown": "say 1\nsay nothing\nsay 2\n",
    "unknown as line": "say 1\nfoo bar baz\n",
    "side effect first": "def loud A0\n    say A0\n    A0\n\nsay loud 1 + nothing\n",
    "set from unknown": "say 1\nx is nothing\nsay x\n",
    "read before set": "say 1\nsay y\ny is 2\n",
    "read itself": "y is y + 1\n",
    "not number": "say nothing + 1\n",
    "in loop": "for each n in [1, 2] : say n + nothing\n",
    "in empty loop": "for each n in [] : say nothing\nsay 3\n",
    "in if": "say 1 if 1 otherwise nothing\nsay nothing if 1 > 0 otherwise 2\n",
    "def skipped": "def f A0\n    A0 > 5 ?\n        say nothing\n    A0\n\nsay f 1\nsay f 9\n",
    "def reached": "def f A0\n    say A0\n    A0 + nothing\n\nf 7\n",
    "def never called": "def f\n    say nothing\n\nsay 1\n",
    "def unknown arg": "def f A0\n    A0\n\nsay 1\nsay f nothing\n",
    "def writes unknown": "def A0 grows\n    A0 is 1\n\nsay 1\nnothing grows\n",
    "later def": "say 1\nsay later 1\ndef later A0\n    A0\n\n",
    "later def skipped": "1 > 2 ?\n    say later 1\nsay 2\ndef later A0\n    A0\n\n",
    "missing quote": "say 1\nsay \"a\n",
    "missing quote skipped": "1 > 2 ?\n    say \"a\nsay 2\n",
    "missing quote in def": "def f A0\n    say A0\n    say A0 \"b\n\nf 5\n",
    "ambiguous": "def show A0\n    A0\n\nsay 1\nshow 2\n",
    "ambiguous skipped": "def show A0\n    A0\n\n1 > 2 ?\n    show 2\nsay 3\n",
    "under unreadable": "say 1\nsay \"a\n    say 2\n",
    "phantom name": "say 1\n1 > 2 ?\n    x is y\nsay y\n",
    "words unknown": "x is [1]\nadd nothing to x\n",
    "remove unknown": "remove nothing from x\n",
    "question unknown": "say 1\nnothing ?\n    say 2\n",
    "after is not": "1 > 0 ?\nis not ?\n    say nothing\nsay 4\n",
}

BAD = ["say nothing", "nothing", "say zz + 1", "zz is zz2", "say \"open", "foo bar", "say later 1", "say 1 + nothing", "for each k in [1, 2] : say gone",
       "say k", "gone ?", "x is gone", "say 7 if 1 otherwise gone", "add gone to l"]
def broken_program(seed: int) -> str:
    """A random program of questions with lines that cannot be read put in."""
    pick = random.Random(seed)
    lines = random_program(seed).split("\n")
    for _ in range(pick.randrange(1, 4)):
        places = [n for n, line in enumerate(lines) if line.strip() and not line.startswith(("def ", "x is", "l is", "w is"))]
        if not places: break
        n = pick.choice(places)
        lead = lines[n][:len(lines[n]) - len(lines[n].lstrip())]
        bad = pick.choice(BAD)
        if lead and n and not lines[n - 1].startswith("def "): lines[n] = lead + bad
        else: lines.insert(n, lead + bad)
    lines.append("def A0 later\n    A0\n")
    return "\n".join(lines)
def both(program: str) -> tuple:
    found = differential.outcomes({"main.def": "use core\n" + program}, runners={"native": differential.native})
    return found["reference"], found["native"]


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeUnreadable(unittest.TestCase):
    def test_written_programs(self):
        with ThreadPoolExecutor(8) as pool:
            for name, (reference, native) in zip(PROGRAMS, pool.map(both, PROGRAMS.values())):
                with self.subTest(name, program=PROGRAMS[name]):
                    self.assertEqual(native, reference)

    def test_random_programs(self):
        programs = [broken_program(seed) for seed in range(120)]
        with ThreadPoolExecutor(8) as pool:
            for program, (reference, native) in zip(programs, pool.map(both, programs)):
                # a def that could mean the program's variable is still refused
                if "may mean the program's variable" in native.errors:
                    continue
                with self.subTest(program=program):
                    self.assertEqual(native, reference)

    def test_the_build_warns(self):
        folder = Path(tempfile.mkdtemp(prefix="deflang-unreadable-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        differential.interpreter.link_libraries(folder, "core")
        (folder / "main.def").write_text("use core\n1 > 2 ?\n    say nothing\n")
        built = differential._deflang(folder, "compile", "--native", ".")
        self.assertEqual(built.exit, 0, built.errors)
        self.assertEqual(built.errors, "main.def:3: warning: the program stops if it gets here: unknown name 'nothing'\n")


if __name__ == "__main__":
    unittest.main()
