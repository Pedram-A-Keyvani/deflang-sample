"""Native executables round and combine truths as the interpreter does, and show
floats with its digits.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import random
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402

VALUES = ['0', '1', '-1', '0.0', '0.5', '""', '"0"', '"a"', '[]', '[0]', 'x', 't', '1 > 2', '2.5 - 2.5']
LOGIC = ("x is []\nt is a new table\n"
         + "".join(f"say not {value}\n" for value in VALUES)
         + "".join(f"say both {a} and {b}\nsay either {a} or {b}\n" for a in VALUES for b in ('0', '"b"'))
         + 'say not not 5\nboth 1 and 2\neither "" or "z"\nsay "yes" if not both 1 and 0 otherwise "no"\n')

PROGRAMS = {
    "logic": LOGIC,
    # both sides are worked out, whatever the first one is
    "both sides run": "def loud A0\n    say A0\n    A0\n\nsay both loud 0 and loud 1\nsay either loud 1 or loud 2\n",
    "rounded": 'say 22.857 rounded to 1 place\n22.857 rounded to 2 places\nsay 2.6 rounded\nsay 2.5 rounded\n'
               'say 3.5 rounded\nsay -2.5 rounded\nsay -0.4 rounded\nsay 0.125 rounded to 2 places\n'
               'say 2.675 rounded to 2 places\nsay "7.45" rounded to 1 place\nsay "8" rounded\n'
               'say -0.4 rounded to 0 places\nsay 99.995 rounded to 2 places\nsay 1250 rounded to -2 places\n'
               'say 1350 rounded to -2 places\nsay -1250.5 rounded to -2 places\nsay 7.5 rounded to "1" place\n'
               'say 5 rounded to -1000 places\n',
    # exactly halfway between the two shortest ways to write them
    "halfway floats": "say 824073518073735.25 * 1\nsay -23878771290638.3125 * 1\n"
                      "say 937790560565243.25 rounded to 1 place\nsay [650202446569762.25, 1]\n",
}
ERRORS = {
    "a text": 'say "a" rounded\n',
    "a list": "say [1] rounded to 1 place\n",
    "places in words": 'say 1.5 rounded to "a" places\n',
    "places with a fraction": "say 1.5 rounded to 1.5 places\n",
    "a whole number too": "say 5 rounded to 0.5 places\n",
    "either works out both": "x is 0\nsay either x = 0 or 10 / x > 1\n",
}


def both(program: str, typed: str = "") -> tuple:
    found = differential.outcomes({"main.def": "use core\n" + program}, runners={"native": differential.native},
                                  typed=typed)
    return found["reference"], found["native"]


def numbers(pick: random.Random) -> str:
    """A float or whole number, often one that is halfway between two shorter ones."""
    kind = pick.randrange(4)
    if kind == 0:
        top = pick.randrange(40, 54)
        found = (pick.randrange(2 ** (top - 1), 2 ** top) | 1) / 2 ** pick.randrange(1, 12)
    elif kind == 1:
        found = pick.randrange(-2 ** 20, 2 ** 20) / 2 ** pick.randrange(1, 12)
    elif kind == 2:
        found = pick.uniform(-1, 1) * 10 ** pick.randrange(-8, 16)
    else:
        found = pick.randrange(-10 ** 17, 10 ** 17) // 10 ** pick.randrange(0, 16)
    return repr(found if pick.random() < 0.5 else -found)


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeLogicAndRounding(unittest.TestCase):
    def all_same(self, programs: dict, exit: int):
        with ThreadPoolExecutor(8) as pool:
            for (name, program), (reference, native) in zip(programs.items(), pool.map(both, programs.values())):
                with self.subTest(name):
                    self.assertEqual(native, reference, program)
                    self.assertEqual(reference.exit, exit, (program, reference))

    def test_words(self):
        self.all_same(PROGRAMS, 0)

    def test_errors(self):
        self.all_same(ERRORS, 1)

    def test_many_numbers(self):
        program = ("def report A0\n    give x\n    give n\n    say x\n    say x rounded\n"
                   "    say x rounded to n places\n    x rounded to n places * 1\n\n"
                   "for each i in numbers from 1 to 1000 : report i\n")
        pick = random.Random(11)
        places = [0, 1, 2, 3, 4, 8, 12, 17, 25, -1, -2, -6, -15, -18, -30, 323, 324]
        typed = "".join(f"{numbers(pick)}\n{pick.choice(places)}\n" for _ in range(1000))
        reference, native = both(program, typed)
        self.assertEqual(native, reference)
        self.assertEqual(reference.exit, 0, reference.errors)

    def test_what_is_not_a_finite_number(self):
        program = "give x\ny is x - x\nsay x rounded to 2 places\nsay y rounded to 2 places\nsay not y\nsay y rounded\n"
        reference, native = both(program, "1e999\n")
        self.assertEqual(native, reference)
        self.assertEqual(reference.exit, 1, reference)
        reference, native = both("give x\nsay x rounded\n", "-1e999\n")
        self.assertEqual(native, reference)
        self.assertEqual(reference.exit, 1, reference)

    def test_rounding_past_64_bits(self):
        found = both("say 9223372036854775807 rounded to -1 places\n")[1]
        self.assertEqual((found.exit, found.errors), (1, "in '9223372036854775807 rounded to -1 places': "
                                                         "OverflowError: the result does not fit in 64 bits\n"))


if __name__ == "__main__":
    unittest.main()
