"""Native executables do what the interpreter does, and refuse what they cannot.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import random
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402
import programs  # noqa: E402


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativePrograms(unittest.TestCase):
    def same(self, program: str):
        found = differential.outcomes({"main.def": program}, runners={"native": differential.native})
        self.assertEqual(found["native"], found["reference"], program)
        return found["reference"]

    def native(self, program: str):
        folder = Path(tempfile.mkdtemp(prefix="deflang-native-test-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        differential.interpreter.link_libraries(folder, "core")
        (folder / "main.def").write_text(program)
        return differential.native(folder)

    def test_the_benchmark_programs(self):
        self.assertEqual(self.same(programs.SUM_OF_SQUARES + "say total of squares to 1000\n").output, "333833500\n")
        self.same(programs.ONE_LINE_CALLS + "repeated calls 1000\n")
        self.same(programs.RECURSION + "say fibonacci 15\n")

    def test_numbers_and_how_they_show(self):
        self.same('use core\nx is 5\nsay x\nx + 1.5\n7 / 2\n8 / 2\n2.5 + 2.5\nsay 2.5 + 2.5\nsay 1 / 3\n'
                  '0.1 + 0.2\n10000000000000000.0 + 0.5\n0.00001 * 1\n"7" + "3"\n"2.50" * 2\n'
                  'x plus 2 multiplied by 3\n9007199254740993 < 9007199254740992.0\n3 < 3.5\nTrue + True\n')

    def test_many_floats_show_as_python_shows_them(self):
        pick = random.Random(7)
        numbers = []
        while len(numbers) < 300:
            number = struct.unpack("<d", pick.randbytes(8))[0]
            if number == number and abs(number) != float("inf"):
                numbers.append(abs(number) if abs(number) < 1e18 else 1 / abs(number))
        # sums stay floats, so each line shows one as Python's repr does
        self.same("use core\n" + "".join(f"{number!r} * 0.5\n" for number in numbers))

    def test_comparisons_ranges_and_truth(self):
        self.same('use core\n5 = 5\n"5" = 5\n"a" = "b"\n"a" = "a"\nnumbers from 5 to 1\nsay numbers from 2 to 2\n'
                  '1 < 2\n2 <= 1\nfor each n in numbers from 3 to 1 : say n\n'
                  'say "yes" if 0 otherwise "no"\nsay "yes" if "" otherwise "no"\n'
                  'say "yes" if 0.5 otherwise "no"\nx is numbers from 1 to 2\nx = x\n')

    def test_a_def_called_with_different_kinds(self):
        self.same('use core\ndef twice A0\n    A0 + A0\n\ndef same A0\n    A0\n\n'
                  'twice 2\ntwice 2.25\ntwice "4"\nsay same "text"\nsame 1.0\nsame 1 < 2\nsame numbers from 1 to 3\n')

    def test_variables_that_change_kind(self):
        self.same('use core\ndef mixed A0\n    x is 1\n    x is x / A0\n    x is x + x\n    x\n\n'
                  'mixed 2\nmixed 4\nmixed 1\n')

    def test_values_of_lines(self):
        self.same('use core\ndef quiet A0\n    x is A0\n\ndef last A0\n    A0 + 1\n    y is 2\n\n'
                  'def spoken A0\n    say A0\n\nquiet 1\nlast 5\nspoken 3\nsay quiet 2\n')

    def test_setting_an_argument_sets_the_variable_given(self):
        found = self.same('use core\ndef increase A0 by A1\n    A0 is A0 + A1\n\n'
                          'def twice raise A0\n    increase A0 by 1\n    increase A0 by 1\n\n'
                          'def halve A0\n    A0 is A0 / 2\n\n'
                          'def name A0\n    A0 is "done"\n\n'
                          'def count A0 into A1\n    for each A1 in numbers from 1 to A0 : A1 + 0\n\n'
                          'def countdown A0\n    A0 is A0 - 1\n    0 if A0 < 1 otherwise countdown A0\n\n'
                          'x is 12\nincrease x by 3\nsay x\ntwice raise x\nsay x\nhalve x\nsay x\nhalve x\nsay x\n'
                          'increase 12 by 3\nincrease x + 0 by 1\nsay x\nname x\nsay x\n'
                          'last is 0\ncount 4 into last\nsay last\nn is 20\ncountdown n\nsay n\n')
        self.assertEqual(found.output.split(), ["15", "17", "8.5", "4.25", "4.25", "done", "4", "0", "0"])

    def test_one_variable_given_twice_to_a_def_that_sets_it_is_refused(self):
        found = self.native("use core\ndef move A0 to A1\n    A1 is A0 + 1\n\nx is 1\nmove x to x\n")
        self.assertEqual(found.exit, 1)
        self.assertIn("one variable given twice", found.errors)

    def test_errors_show_the_words_written(self):
        for program in ("def broken A0\n    A0 / 0\n\nbroken 1\n",
                        'def twice A0\n    A0 + A0\n\nsay "before"\ntwice "it\'s"\n',
                        "def inner A0 over A1\n    A0 / A1\n\ndef outer A0\n    inner A0 over 0\n\nouter 2.0\n",
                        'def quoted A0\n    A0 + "A0"\n\nquoted 1\n',
                        "def each of A0\n    for each n in A0 : say n\n\neach of 5\n",
                        "numbers from 1.5 to 3\n"):
            self.assertEqual(self.same("use core\n" + program).exit, 1, program)

    def test_errors_in_a_def_written_where_it_is_called(self):
        self.same('use core\ndef alpha A0\n    7 + A0\n\ndef beta A0\n    first is alpha A0\n    first\n\n'
                  'beta 1\n9223372036854775807 / 1.5\nbeta "x"\n')

    def test_whole_numbers_beyond_64_bits_stop_the_program(self):
        for program in ("def square A0\n    A0 * A0\n\nsquare 4000000000\n",
                        "9223372036854775807 + 1\n",
                        "x is 0 - 9223372036854775807\nx - 2\n"):
            found = self.native("use core\n" + program)
            self.assertEqual(found.exit, 1, found)
            self.assertIn("OverflowError: the result does not fit in 64 bits", found.errors)
        self.same("use core\n9223372036854775806 + 1\nfor each n in numbers from 9223372036854775806 to 9223372036854775807 : say n\n")

    def test_calls_that_never_finish(self):
        # the interpreter gives up far sooner, and names `language def`
        found = self.native("use core\ndef forever A0\n    forever A0\n\nforever 3\n")
        self.assertEqual((found.exit, found.errors), (1, "'forever 3' never finishes (it keeps matching itself)\n"))
        down = "use core\ndef down A0\n    less is A0 - 1\n    0 if A0 < 1 otherwise down less\n\nsay down 9000\n"
        self.assertEqual(self.native(down).output, "0\n")

    def test_what_is_not_compiled_fails_the_build(self):
        for program, reason in (("x is [1, 2]\n", "a list value"),
                                ("say 2 squared + sum of numbers from 1 to 3\n", "the word `sum of A0`"),
                                ("x is 1\nsay x\n    say x\n", "an indented line"),
                                ("def shout A0\n    say A0\n        say A0\n\nshout 1\n", "is nested under another"),
                                ("def after A0\n    for each n in numbers from 1 to A0 : say n\n    n\n\nafter 2\n",
                                 "'n' may be read before it is set"),
                                ("say later 1\ndef later A0\n    A0\n\n", "not compiled yet")):
            found = self.native("use core\n" + program)
            self.assertEqual(found.exit, 1, program)
            self.assertIn(reason, found.errors, program)


if __name__ == "__main__":
    unittest.main()
