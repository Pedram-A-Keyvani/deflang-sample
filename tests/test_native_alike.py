"""The interpreter and a native executable stop alike: calls that go too deep, lists
that do not fit, values in errors, settings written below, input that is not UTF-8.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402

PROGRAMS = {
    'list in error': 'def pick A0\n    add 2 to A0\n    A0 # 9\n\nxs is [1]\npick xs\n',
    'list literal in error': 'def pick A0\n    add 2 to A0\n    A0 # 9\n\npick [1]\n',
    'reassigned arg': 'def pick A0\n    A0 is [7, 8]\n    A0 # 9\n\nxs is [1]\npick xs\n',
    'reassigned then added': 'def pick A0\n    A0 is [7]\n    add 3 to A0\n    A0 # 9\n\nxs is [1]\npick xs\n',
    'caller sets var through': 'def grow A0\n    A0 is A0 + 1\n    A0 / 0\n\nx is 1\ngrow x\n',
    'table in error': 'def f A0\n    put 1 in A0 at "a"\n    A0 + 1\n\nt is a new table\nf t\n',
    'nested defs error': 'def inner A0\n    add 2 to A0\n    A0 + 1\n\ndef outer A0\n    inner A0\n\nxs is [1]\nouter xs\n',
    'down 100': 'def down A0\n    less is A0 - 1\n    0 if A0 < 1 otherwise down less\n\nsay down 100\n',
    'down 9999': 'def down A0\n    less is A0 - 1\n    0 if A0 < 1 otherwise down less\n\nsay down 9999\n',
    'down 10000': 'def down A0\n    less is A0 - 1\n    0 if A0 < 1 otherwise down less\n\nsay down 10000\n',
    'forever': 'def A0 forever\n    A0 forever\n\nsay 1\n3 forever\n',
    'mutual': 'def A0 ping\n    A0 pong\n\ndef A0 pong\n    A0 ping\n\n1 ping\n',
    'deep with questions': 'def A0 down\n    A0 > 0 ?\n        less is A0 - 1\n        for each x in [1] : less down\n\n9999 down\nsay "done"\n',
    'bad indent': 'say "first"\nindent x\nsay "second"\n',
    'bad indent late': 'say "first"\ndef f\n    say 1\n\nf\nindent 0\n',
    'good settings later': 'say "first"\nindent 2\n1 > 0 ?\n  say 1\ncomment is #\n# note\nsay 2\n',
    'setting in comment': 'say "first"\n// indent x\nsay 2\n',
    'bad setting before use': 'indent x\nsay 1\n',
    'huge range': 'say 1\nxs is numbers from 1 to 1000000000000000\n',
    'too long range': 'x is 0 - 9000000000000000000\nxs is numbers from x to 9000000000000000000\n',
    'range ok': 'xs is numbers from 5 to 1\nsay xs\nsay count of numbers from 1 to 2000000\n',
}
# {name: (program, what is typed)}
TYPED = {
    "not UTF-8": ('say "first"\ngive name\nsay name\n', b"\xff\xfe\n"),
    "not UTF-8 on the second line": ("give a\nsay a\ngive b\nsay b\n", b"ok\n\xff\n"),
    "UTF-8": ("give a\nsay a\n", "h\u00e9llo \u2713\n".encode()),
}


def both(program: str) -> tuple:
    found = differential.outcomes({"main.def": "use core\n" + program}, runners={"native": differential.native})
    return found["reference"], found["native"]


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeAlike(unittest.TestCase):
    def test_programs(self):
        with ThreadPoolExecutor(4) as pool:
            for name, (reference, native) in zip(PROGRAMS, pool.map(both, PROGRAMS.values())):
                with self.subTest(name, program=PROGRAMS[name]):
                    self.assertEqual(native, reference)

    def test_input_as_bytes(self):
        for name, (program, typed) in TYPED.items():
            folder = Path(tempfile.mkdtemp(prefix="deflang-alike-")).resolve()
            self.addCleanup(shutil.rmtree, folder, True)
            differential.interpreter.link_libraries(folder, "core")
            (folder / "main.def").write_text("use core\n" + program)
            environment = dict(os.environ, PYTHONPATH=str(differential.interpreter.INTERPRETER.parent),
                               PYTHONDONTWRITEBYTECODE="1")

            def run(*command):
                done = subprocess.run(command, cwd=folder, env=environment, input=typed, capture_output=True, timeout=120)
                plain = lambda text: differential._COLOR.sub("", text.decode()).strip()
                return plain(done.stdout), plain(done.stderr), done.returncode

            reference = run(sys.executable, "-m", "deflang", "run", "--interpreter", ".")
            self.assertEqual(run(sys.executable, "-m", "deflang", "compile", "--native", ".")[2], 0, name)
            with self.subTest(name):
                self.assertEqual(run(str(folder / "build" / "main")), reference)


if __name__ == "__main__":
    unittest.main()
