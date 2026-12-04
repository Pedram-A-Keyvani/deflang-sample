"""Native executables ask questions and run the lines under lines as the
interpreter does.

Needs the compiler: `cargo build --release` in the interpreter's native/compiler.
"""
import random
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402

PROGRAMS = {
    "win": "x is 18\nx > 21 ?\n    say \"lost\"\nis not ?\n    say \"win\"\n",
    "lost": "x is 22\nx > 21 ?\n    say \"lost\"\nis not ?\n    say \"win\"\n",
    "user error case": "def noisy A0\n    A0 > 5 ?\n    \"n\"\n\n1 > 0 ?\n    say \"yes\"\nsay noisy 0\nis not ?\n    say \"else\"\n",
    "is not first": "is not ?\n    say \"x\"\n",
    "is not first in group": "1 > 0 ?\n    is not ?\n        say \"x\"\n",
    "under say": "say \"a\"\n    say \"b\"\n",
    "under value": "x is 1\nsay x\n    say x\n",
    "stale": "1 > 0 ?\nsay \"mid\"\n    say \"under\"\n",
    "is not twice": "1 > 0 ?\nis not ?\nis not ?\n    say \"back\"\n",
    "nested": "1 > 0 ?\n    2 > 3 ?\n        say \"a\"\n    is not ?\n        say \"b\"\nis not ?\n    say \"c\"\nsay \"end\"\n",
    "second group": "1 > 0 ?\n    2 > 3 ?\n    say \"p\"\n1 > 0 ?\n    is not ?\n        say \"x\"\n",
    "def question": "def A0 is big ?\n    A0 > 5 ?\n\n9 is big ?\n    say \"big\"\nis not ?\n    say \"small\"\n3 is big ?\nis not ?\n    say \"small2\"\n",
    "def inherits nothing": "def otherwise ?\n    is not ?\n\n1 > 0 ?\notherwise ?\n",
    "def keeps nothing": "def quiet\n    say \"q\"\n\n1 > 0 ?\nquiet\nis not ?\n",
    "def ending in block": "def check A0\n    A0 > 5 ?\n        say \"big\"\n\ncheck 2\nis not ?\n    say \"after call\"\ncheck 7\nis not ?\n    say \"no\"\n",
    "def is not error": "def f A0\n    say A0\n    is not ?\n\nf 3\n",
    "def value from block": "def grade A0\n    \"none\"\n    A0 > 5 ?\n        \"high\"\n    is not ?\n        \"low\"\n\nsay grade 7\nsay grade 1\ngrade 9\n",
    "def value only block": "def grade A0\n    A0 > 5 ?\n        \"high\"\n\nsay grade 7\nsay grade 1\ngrade 1\ngrade 9\n",
    "call inside say": "def A0 is big ?\n    A0 > 5 ?\n    A0\n\ndef A0 big ?\n    A0 > 5 ?\n\nsay 9 big ?\nis not ?\n    say \"x\"\n3 big ?\nsay 1\n    say 2\n",
    "question as value": "x is 4\nsay x > 1 ?\n    say \"under\"\n",
    "question of values": "[] ?\n    say 1\nis not ?\n    say 2\n\"\" ?\n    say 3\n\"a\" ?\n    say 4\n0.0 ?\n    say 5\n7 ?\n    say 6\n",
    "loop question": "def any A0 over A1\n    for each x in A0 : x > A1 ?\n\nany [1, 9, 2] over 3\n    say \"last was\"\nis not ?\n    say \"last not\"\nany [] over 3\nis not ?\n    say \"never\"\n",
    "if question": "def A0 maybe A1\n    A1 > 0 ? if A0 otherwise 5\n\n1 maybe 1\n    say \"q\"\n0 maybe 1\nis not ?\n",
    "sets in block": "x is 1\n1 > 0 ?\n    x is 2\n    y is 3\n    say y\nsay x\n",
    "add in block": "l is [1]\n1 > 0 ?\n    add 2 to l\n    new is [\"a\"]\n    add \"b\" to new\n    say new\nsay l\n",
    "write through": "def A0 grows\n    A0 > 0 ?\n        A0 is A0 + 1\n\nx is 1\nx grows\nsay x\n",
    "text in skipped": "def f A0\n    A0 > 100 ?\n        t is A0 \" big\"\n        say t\n    A0\n\nsay f 1\nsay f 200\n",
    "error in block": "1 > 0 ?\n    say 1\n    say 1 / 0\n",
    "deep levels": "1 ?\n    2 ?\n        3 ?\n            say 3\n    say 2\nsay 1\n",
    "jump": "1 > 0 ?\n        say 1\n",
    "first indented": "    say 1\n",
    "comment between": "1 > 2 ?\n    say \"a\"\n\n// note\n  \nis not ?\n    say \"b\"\n",
    "setting between": "1 > 2 ?\n    say \"a\"\nindent 4\nis not ?\n    say \"b\"\n",
    "def between": "1 > 2 ?\n    say \"a\"\ndef f\n    1\nis not ?\n    say \"b\"\n",
    "tabs": "1 > 0 ?\n\tsay 1\n\t2 > 1 ?\n\t\tsay 2\n",
    "indent 2": "indent 2\n1 > 0 ?\n  say 1\n  2 > 1 ?\n    say 2\n",
    "lines under a def's value": "def twice A0\n    say A0\n        say A0 + 1\n\ntwice 7\n",
    "recursion": "def A0 down\n    A0 > 0 ?\n        say A0\n        less is A0 - 1\n        less down\n\n3 down\nis not ?\n    say \"done\"\n",
    "recursive questions": "def A0 even ?\n    A0 = 0 ?\n    is not ?\n        less is A0 - 1\n        less odd ?\n\ndef A0 odd ?\n    A0 < 0 ?\n    A0 > 0 ?\n        less is A0 - 1\n        less even ?\n\n4 even ?\n    say \"even\"\n",
}

# variables only a loop or a line under a line sets
UNSET = {
    "block set": "1 > 0 ?\n    y is 3\nsay y\n",
    "block unset": "1 > 2 ?\n    y is 3\nsay \"before\"\nsay y\n",
    "order": "def loud A0\n    say A0\n    A0\n\n1 > 2 ?\n    y is 3\nsay loud 1 + y\n",
    "set in words": "1 > 2 ?\n    y is 3\nz is y\n",
    "loop none": "for each n in [] : say n\nsay n\n",
    "loop some": "for each n in [4, 5] : say n\nsay n\n",
    "range loop": "for each n in numbers from 1 to 3 : t is n\nsay t\nsay n\n",
    "one branch": "t is 1 if 0 otherwise 2\ny is 5 if 1 > 0 otherwise 6\nsay y\n",
    "set in branch": "x is 0\ny is 1 if x otherwise 2\nsay y\n",
    "add unset": "1 > 2 ?\n    l is [9]\nadd 1 to l\nsay l\n",
    "add set": "1 > 0 ?\n    l is [9]\nadd 1 to l\nsay l\n",
    "add in loop": "for each n in [1, 2, 3] : add n to got\nsay got\n",
    "add in empty loop": "for each n in [] : add n to got\nsay got\n",
    "add under": "1 > 0 ?\n    add 1 to l\nadd 2 to l\nsay l\n",
    "add to text": "1 > 0 ?\n    l is \"t\"\nadd 2 to l\nsay l\n",
    "remove never": "say \"a\"\nremove 1 from l\n",
    "remove unset": "1 > 2 ?\n    l is [1]\nremove 1 from l\n",
    "remove set": "1 > 0 ?\n    l is [1, 2]\nremove 1 from l\nsay l\n",
    "unset through def": "def A0 grows\n    A0 is 7\n\n1 > 2 ?\n    y is 3\ny grows\nsay y\n",
    "set through def": "def A0 grows\n    A0 is A0 + 1\n\n1 > 0 ?\n    y is 3\ny grows\nsay y\n",
    "in a def": "def f A0\n    A0 > 0 ?\n        t is \"big\" \" one\"\n    t\n\nsay f 1\nsay f 0\n",
    "recursive": "def A0 count\n    A0 > 0 ?\n        last is A0\n        less is A0 - 1\n        less count\n    last\n\nsay 3 count\n",
    "text unset": "1 > 2 ?\n    t is \"a\" \"b\"\nsay 1\nsay t \"c\"\n",
    "give under": "1 > 0 ?\n    give name\nsay name\n",
    "def sets first": "l is [1]\ndef f\n    l is [5]\n    add 2 to l\n    l\n\nsay f\nsay l\n",
}


def random_program(seed: int) -> str:
    """Questions, `is not ?`, loops and defs on random levels; many stop with an error."""
    pick = random.Random(seed)
    defs, out = [], []
    def items(arg):
        return "[1, 3, 5]" if arg else "l"
    def expression(arg):
        return pick.choice(["0", "1", "5", arg or "x", f"{arg or 'x'} + 1", '"t"', '""', items(arg), "[]" if arg else "w"])
    def line(arg, level):
        kind = pick.randrange(15)
        if kind < 3: return f"{arg or 'x'} > {pick.randrange(6)} ?"
        if kind == 3: return f"{expression(arg)} ?"
        if kind in (4, 5, 6): return "is not ?"
        if kind == 7: return f"say {expression(arg)}"
        if kind == 8: return expression(arg)
        if kind == 9 and defs: return f"{expression(arg)} {pick.choice(defs)}"
        if kind == 10 and defs: return f"say {expression(arg)} {pick.choice(defs)}"
        if kind == 11: return f"for each i in {items(arg)} : i > {pick.randrange(4)} ?"
        if kind == 12 and defs: return f"for each i in {items(arg)} : i {pick.choice(defs)}"
        if kind == 0: return "x"
        name = arg or "x"
        return pick.choice([f"say {level}{pick.randrange(100)}", f"{name} is {name} + 1", f'{name} is "s"', f'{name} " and {level}"'])
    def body(arg, indent, count):
        found, level = [], 0
        asked = {}
        for n in range(count):
            text = line(arg, level)
            if asked.get(level) and pick.random() < 0.5:
                text = "is not ?"
            elif text == "is not ?" and not asked.get(level) and pick.random() < 0.9:
                text = "x > 1 ?" if not arg else "A0 ?"
            if text.startswith(("say ", "x is", "A0 is")) or "?" in text or " d" in text:
                asked = {k: v for k, v in asked.items() if k < level}
            asked[level] = text.endswith("?") or text.startswith("for each")
            found.append(" " * 4 * (level + indent) + text)
            asks = text.endswith("?")
            r = pick.random()
            if r < (0.6 if asks else 0.06): level += 1 if level < 3 else 0
            elif r < 0.85: pass
            else: level = pick.randrange(level + 1)
        return found
    for n in range(pick.randrange(4)):
        name = f"d{'abc'[n % 3]}{n}"
        lines = body("A0", 1, pick.randrange(1, 6))
        if pick.random() < 0.6:
            lines.append("    " + pick.choice(["A0 > 2 ?", "is not ?", "A0", "A0 ?", "1", "say A0"]))
        out += [f"def A0 {name}"] + lines + [""]
        defs.append(name)
    out += [f"x is {pick.randrange(7)}", "l is [1, 3, 5]", "w is []"]
    out += body(None, 0, pick.randrange(2, 12))
    return "\n".join(out) + "\n"

def both(program: str) -> tuple:
    found = differential.outcomes({"main.def": "use core\n" + program}, runners={"native": differential.native},
                                  typed="ann\n")
    return found["reference"], found["native"]


@unittest.skipUnless(differential.NATIVE_COMPILER.is_file(), "the native compiler is not built")
class TestNativeQuestions(unittest.TestCase):
    def check(self, programs: dict):
        with ThreadPoolExecutor(8) as pool:
            for name, (reference, native) in zip(programs, pool.map(both, programs.values())):
                with self.subTest(name, program=programs[name]):
                    self.assertEqual(native, reference)

    def test_written_programs(self):
        self.check(PROGRAMS)

    def test_variables_that_may_be_unset(self):
        self.check(UNSET)

    def test_a_def_that_could_mean_the_programs_variable_is_refused(self):
        for program in ("l is [1]\ndef grow\n    add 2 to l\n\ngrow\n", "l is [1]\ndef shrink\n    remove 1 from l\n\nshrink\n",
                        "y is 8\ndef f A0\n    A0 > 0 ?\n        y is 3\n    y\n\nf 0\n"):
            native = both(program)[1]
            self.assertEqual(native.exit, 1, program)
            self.assertIn("may mean the program's variable", native.errors, program)

    def test_random_programs(self):
        self.check({seed: random_program(seed) for seed in range(3000, 3200)})


if __name__ == "__main__":
    unittest.main()
