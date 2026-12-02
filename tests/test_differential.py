"""Interpreted and compiled runs of the same program must not differ."""
import os
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import programs  # noqa: E402
from differential import RUNNERS, outcomes  # noqa: E402

HAS_RUSTC = shutil.which(os.environ.get("RUSTC", "rustc")) is not None


class TestDifferential(unittest.TestCase):
    def same(self, text: str, *expected: str, error: str = None, libraries=("core",), files=None):
        """The reference prints `expected` (or fails with `error`), and every runner agrees."""
        found = outcomes({"main.def": text, **(files or {})}, libraries)
        reference = found["reference"]
        if error is None:
            self.assertEqual(reference.output.split("\n")[:-1], list(expected), reference)
        else:
            self.assertIn(error, reference.output + reference.errors)
        for name in RUNNERS:
            with self.subTest(runner=name):
                self.assertEqual(found[name], reference)

    def test_arithmetic(self):
        self.same("use core\n\nsay 2 + 3 * 4\nsay 7 / 2\nsay 6 / 2\nsay 10 - 4\n", "14", "3.5", "3", "6")

    def test_a_loop_of_calls(self):
        self.same(programs.SUM_OF_SQUARES + "say total of squares to 100\n", "338350")

    def test_one_line_calls(self):
        self.same(programs.ONE_LINE_CALLS + "say repeated calls 50\n", "150")

    def test_recursion(self):
        self.same(programs.RECURSION + "say fibonacci 12\n", "144")

    def test_integers_beyond_64_bits(self):
        # a native build must give this, or refuse it: see MACHINE-CODE.md, integers
        self.same("use core\n\nsay 9223372036854775807 + 1\n", "9223372036854775808")

    def test_text_and_lists(self):
        self.same('use core\n\nname is "Sam"\nsay "Hello " name\nsay sum of [1, 2, 3]\n',
                  "Hello Sam", "6")

    def test_variables_of_a_call_end_with_it(self):
        self.same("use core\n\ntotal is 7\ndef reset\n    total is 0\n    total\n\nsay reset\nsay total\n",
                  "0", "7")

    def test_output_before_an_error_is_kept(self):
        self.same('use core\n\nsay 1\nsay 1 / 0\nsay 2\n', error="ZeroDivisionError")

    def test_a_wrong_value(self):
        self.same('use core\n\nsay "abc" * 2 + 1\n', error="expected a number")

    def test_an_unknown_name(self):
        self.same("use core\n\nsay missing\n", error="missing")

    def test_a_failure_inside_a_call(self):
        self.same("use core\n\ndef half of one over A0\n    1 / A0 / 2\n\nsay half of one over 0\n",
                  error="ZeroDivisionError")

    def test_a_used_file(self):
        self.same('use core\nuse helpers\n\nsay twice 21\n', "from helper", "42",
                  files={"helpers.def": 'use core\n\ndef twice A0\n    A0 * 2\n\nsay "from helper"\n'})

    @unittest.skipUnless(HAS_RUSTC, "rustc is not available")
    def test_a_rust_body(self):
        self.same("use core\nuse rust\n\nrust A0 combined with A1\n    Ok(Value::Int(A0.as_int()? + A1.as_int()?))\n\n"
                  "say 2 combined with 3\n", "5", libraries=("core", "rust"))


if __name__ == "__main__":
    unittest.main()
