"""Native executables read input as the interpreter does, and need nothing for the
statements that only set how a file is read.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402

SHOW = "give value\nbox is []\nadd value to box\nsay box\n"  # shows whether a value is text
TYPED = ["7\n", "7", "8\r\n", "   5   \n", "　 9 　\n", "\n", "hello world\n", 'it\'s "x"\n',
         "2.5\n", "5.0\n", "5.\n", ".5\n", "1e3\n", "1e999\n", "-4\n", "+4\n", "1_000\n", "0x10\n",
         "inf\n", "nan\n", "abc 5\n", "٣\n", "é​\n"]

# name: (program, what is typed)
ONE_VALUE = {
    "arithmetic": ("give value\nsay value\nsay value + 1\n", "41\n"),
    "compared": ('give n\nsay "three" if n = 3 otherwise n\nsay n * 2 if n > 2 otherwise 0\n', "3\n"),
    "a name called them": ("give them\nsay them\n", "q\n"),
    "into an argument": ("def fill A0\n    give A0\n    say A0\n\nx is 0\nfill x\nsay x\n", "5\n"),
    "through two defs": ("def inner A0\n    give A0\n    A0\n\ndef outer A0\n    inner A0\n\n"
                         "x is [1]\nother is x\nsay outer x\nsay x\nsay other\n", "abc\n"),
    "into a value": ('def fill A0\n    give A0\n    A0\n\nsay fill 3\nsay fill "t"\nsay fill [1, 2]\n', "a\n2\n3.5\n"),
    "a name of its own": ("def twice A0\n    give n\n    n + A0\n\nsay twice 1\nsay twice 2\n", "5\n6\n"),
    "over a list": ("shelf is [1]\nother is shelf\ngive shelf\nsay shelf\nsay other\n", "z\n"),
    "items of a list": ('def fill A0\n    give A0\n    A0\n\nshelf is [1, "b", [3]]\n'
                        "for each box in shelf : fill box\nsay shelf\n", "x\ny\nz\n"),
    "only when chosen": ("x is 1\ngive y if x > 5 otherwise 3\nsay x\n", "8\n"),
    "used as text": ('give name\nbox is a new table\nput 1 in box at name\nsay box\nsay name in upper case\n'
                     'say box at name\nsay name "!"\nsay words of name\n', "ann bo\n"),
    "many times": ("v is 0\nfor each i in numbers from 1 to 100 : give v\nsay v\n", "word\n7\n" * 50),
}
SEVERAL = {
    "added to": ("give 3 score\nsay score\nsay them\nadd 9 to them\nsay score\n", "1\nx\n2.5\n"),
    "added up": ("give 3 score\nsay sum of them\nsay largest of score\n", "4\n8\n2\n"),
    "none": ("give 0 score\nsay score\nsay them\n", ""),
    "fewer than none": ("give -2 score\nsay them\n", ""),
    "named them": ("give 2 them\nsay them\n", "1\n2\n"),
    "again": ("give 2 s\nold is them\ngive 1 s\nsay old\nsay them\nsay s\n", "1\nb\nc\n"),
    "into an argument": ('def fill A0\n    give 2 A0\n    count of A0\n\nx is "old text"\nsay fill x\n'
                         "say x\nsay fill [9]\n", "a\n2\n3\n4\n"),
    "local to a def": ("def total of A0\n    give 2 part\n    add A0 to them\n    sum of part\n\n"
                       "say total of 10\nsay total of 20\n", "1\n2\n3\n4\n"),
    "them outside a def": ("them is 5\ndef fill A0\n    give 2 part\n    A0\n\nsay fill 1\nsay them\n", "1\n2\n"),
}
SETTINGS = {
    "in a library": ({"main.def": "use other\nsay twice 4\nsay thrice 4\n",
                      "other.def": "argument is B\ncomment is #\nindent 2\n# a note\ndef twice B0\n"
                                   "  # another\n  B0 + B0\n\ndef thrice B0\n  B0 * 3\n"}, "8\n12\n"),
    "in the program": ({"main.def": "comment is ;\n; a note\nargument is N\ndef twice N0\n    N0 + N0\n\n"
                                    "say twice 4\n"}, "8\n"),
    "changed between defs": ({"main.def": "use other\nsay f 1\nsay g 1\n",
                              "other.def": "// first\ndef f A0\n    // inside\n    A0 + 1\n\nargument is B\n"
                                           "comment is #\n# second\ndef g B0\n    # inside\n    B0 + 2\n"}, "2\n3\n"),
}
# these fail in both, with the same error
ERRORS = {
    "no input": ('say "before"\ngive value\nsay value\n', ""),
    "no second line": ("give a\ngive b\n", "1\n"),
    "ends among several": ("give 3 number\nsay them\n", "1\n"),
    "ends in a def": ("def fill A0\n    give A0\n    A0\n\nx is 0\nsay fill x\n", ""),
    "ends in a loop": ("v is 0\nfor each n in numbers from 1 to 3 : give v\n", "1\n"),
    "not a number": ("give value\nsay value + 1\n", "forty\n"),
}


def both(files: dict, typed: str) -> tuple:
    files = dict(files, **{"main.def": "use core\n" + files["main.def"]})
    found = differential.outcomes(files, runners={"native": differential.native}, typed=typed)
    return found["reference"], found["native"]


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeInput(unittest.TestCase):
    def all_same(self, cases: dict, exit: int = 0):
        with ThreadPoolExecutor(8) as pool:
            results = pool.map(lambda case: both(*case), cases.values())
            for (name, case), (reference, native) in zip(cases.items(), results):
                with self.subTest(name):
                    self.assertEqual(native, reference, case)
                    self.assertEqual(reference.exit, exit, (case, reference))

    def programs(self, cases: dict) -> dict:
        return {name: ({"main.def": program}, typed) for name, (program, typed) in cases.items()}

    def test_what_is_typed(self):
        self.all_same({repr(typed): ({"main.def": SHOW}, typed) for typed in TYPED})

    def test_one_value(self):
        self.all_same(self.programs(ONE_VALUE))

    def test_several_values(self):
        self.all_same(self.programs(SEVERAL))

    def test_errors(self):
        self.all_same(self.programs(ERRORS), 1)

    def test_reading_settings(self):
        self.all_same({name: (files, "") for name, (files, output) in SETTINGS.items()})
        for name, (files, output) in SETTINGS.items():
            with self.subTest(name):
                self.assertEqual(both(files, "")[1].output, output)

    def test_what_is_not_compiled(self):
        for name, program, reason in [
                ("a check", "give 2 score are numbers\n", "`give` with a check on each item"),
                ("half a value", "give 2.5 score\n", "`give` of 2.5 items"),
                ("a spoken name", "give your name\n", "'your name', which is not a plain name")]:
            with self.subTest(name):
                found = both({"main.def": program}, "")[1]
                self.assertEqual(found.exit, 1)
                self.assertIn(reason, found.errors)

    def test_numbers_past_64_bits_and_input_that_is_not_utf_8(self):
        found = both({"main.def": "give n\nsay n\n"}, "123456789012345678901234567890\n")[1]
        self.assertEqual((found.exit, found.errors),
                         (1, "in 'give n': OverflowError: the result does not fit in 64 bits\n"))
        folder = Path(tempfile.mkdtemp(prefix="deflang-native-test-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        differential.interpreter.link_libraries(folder, "core")
        (folder / "main.def").write_text("use core\ngive n\nsay n\n")
        self.assertEqual(differential.native(folder, "1\n").output, "   n? 1\n")
        done = subprocess.run([str(folder / "build" / "main")], input=b"\xff\n", capture_output=True, timeout=60)
        self.assertEqual((done.returncode, done.stderr),
                         (1, b"in 'give n': UnicodeDecodeError: the input is not UTF-8\n"))


if __name__ == "__main__":
    unittest.main()
