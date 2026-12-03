"""Texts, lists and tables in native executables do what they do in the interpreter,
and nothing a finished program made is left (differential.native counts).

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import re
import shutil
import sys
import tempfile
import unittest
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402
import memory_programs  # noqa: E402


def both(program: str) -> tuple:
    found = differential.outcomes({"main.def": "use core\n" + program}, runners={"native": differential.native})
    return found["reference"], found["native"]


def in_words(errors: str) -> str:
    """An error without the words that called the failing one."""
    return re.sub(r"^in '.*': (?=\w+Error)", "", errors)


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeMemory(unittest.TestCase):
    def all_same(self, programs: dict, exit: int):
        with ThreadPoolExecutor(8) as pool:
            for (name, program), (reference, native) in zip(programs.items(), pool.map(both, programs.values())):
                with self.subTest(name):
                    self.assertEqual(native, reference, program)
                    self.assertEqual(reference.exit, exit, (program, reference))

    def test_every_word(self):
        self.all_same(memory_programs.WORDS, 0)

    def test_errors(self):
        self.all_same(memory_programs.ERRORS, 1)

    def test_names_and_defs(self):
        programs = dict(memory_programs.NAMES_AND_DEFS)
        # the interpreter gives up far sooner, and names `language def`
        found = both(programs.pop("forever"))[1]
        self.assertEqual((found.exit, found.errors), (1, "'go \"a\"' never finishes (it keeps matching itself)\n"))
        self.assertEqual(both(programs.pop("inline-error"))[0].exit, 1)
        self.all_same(programs, 0)

    def test_random_programs(self):
        programs = [memory_programs.random_program(seed)[len("use core\n"):] for seed in range(80)]
        compiled = 0
        with ThreadPoolExecutor(8) as pool:
            for program, (reference, native) in zip(programs, pool.map(both, programs)):
                if "not compiled yet" in native.errors:
                    continue
                compiled += 1
                # known: an error shows a list given to a def as it is by then
                if native != reference and (native.output, native.exit) == (reference.output, reference.exit):
                    self.assertEqual(in_words(native.errors), in_words(reference.errors), program)
                else:
                    self.assertEqual(native, reference, program)
        self.assertGreater(compiled, 60)

    def test_every_character_as_python_has_it(self):
        every = [code for code in range(0x110000) if not 0xD800 <= code <= 0xDFFF]
        cased = [c for c in every if chr(c).upper() != chr(c) or chr(c).lower() != chr(c)]
        edges = sorted({c + d for c in every[128:] if chr(c).isprintable() != chr(c - 1).isprintable() for d in (-1, 0)}
                       - set(range(0xD800, 0xE000)))
        digits = [c for c in every if unicodedata.category(chr(c)) == "Nd"]
        spaces = [c for c in every if chr(c).isspace()] + [0x180E, 0x200B, 0xFEFF]

        def written(codes):
            return '"' + "".join("\\U%08x" % code for code in codes) + '"'

        def chunks(codes):
            return [codes[n:n + 200] for n in range(0, len(codes), 200)]

        self.all_same({
            "upper": "".join(f"say {written(part)} in upper case\n" for part in chunks(cased)),
            "lower": "".join(f"say {written(part)} in lower case\n" for part in chunks(cased))
                     + 'say "ΟΔΟΣ ΣΑΣ Σ aΣ. Σa" in lower case\n',
            "shown": "".join(f"say [{written(part)}]\n" for part in chunks(edges + list(range(1, 0x300)))),
            "digits": "".join(f"say {written([code])} + 0\n" for code in digits),
            "spaces": "".join(f"say words of {written([97, code, 98])}\n" for code in spaces),
        }, 0)

    def test_what_is_not_compiled_fails_the_build(self):
        for program, reason in (
                ("def f A0 A1\n    A0 is count of A1\n\nxs is [1]\nk is 0\nfor each k in xs : f k xs\n",
                 "a def that sets a loop's name is also given what the loop goes through"),
                ("for each k in [1] : add k to made\n", "first added to inside a loop"),
                ("remove 1 from never\n", "no line before sets it"),
                ("say count of (1, 2)\n", "a tuple value"),
                ("say one\n", "not compiled yet: the word")):
            folder = Path(tempfile.mkdtemp(prefix="deflang-native-memory-")).resolve()
            self.addCleanup(shutil.rmtree, folder, True)
            differential.interpreter.link_libraries(folder, "core")
            (folder / "main.def").write_text("use core\n" + program)
            found = differential.native(folder)
            self.assertEqual(found.exit, 1, program)
            self.assertIn(reason, found.errors, program)


if __name__ == "__main__":
    unittest.main()
