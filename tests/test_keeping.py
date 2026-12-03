"""Keeping a list keeps a copy of your own; naming it means that very one, and an
argument written as a variable is that variable."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import differential  # noqa: E402


class TestKeeping(unittest.TestCase):
    def says(self, program: str) -> list:
        folder = Path(tempfile.mkdtemp(prefix="deflang-keeping-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        differential.interpreter.link_libraries(folder, "core")
        (folder / "main.def").write_text("use core\n\n" + program)
        found = differential.reference(folder)
        self.assertEqual((found.errors, found.exit), ("", 0), program)
        return found.output.splitlines()

    def test_is_keeps_a_copy(self):
        self.assertEqual(self.says('def add a gift to A0\n    add "gift" to A0\n\n'
                                   'basket is ["apple"]\nother is basket\nadd a gift to basket\nsay basket\nsay other\n'),
                         ["['apple', 'gift']", "['apple']"])

    def test_what_is_added_or_put_in_is_a_copy(self):
        self.assertEqual(self.says('box is [1]\nshelf is []\nadd box to shelf\nt is a new table\n'
                                   'put box in t at "box"\nadd 2 to box\nsay shelf\nsay t\nsay box\n'),
                         ["[[1]]", "{'box': [1]}", "[1, 2]"])

    def test_a_list_cannot_hold_itself(self):
        self.assertEqual(self.says('a is [1]\nadd a to a\nsay a\nt is a new table\nput t in t at "me"\nsay t\n'),
                         ["[1, [1]]", "{'me': {}}"])

    def test_a_table_over_another_shares_nothing(self):
        self.assertEqual(self.says('inner is [1]\ndefaults is a new table\nput inner in defaults at "list"\n'
                                   'mine is a new table\nboth is mine over defaults\nfound is defaults at "list"\n'
                                   'add 2 to found\nsay both\n'),
                         ["{'list': [1]}"])

    def test_for_each_names_the_item(self):
        self.assertEqual(self.says('box is [1]\nshelf is []\nadd box to shelf\n'
                                   'for each one in shelf : add 7 to one\nsay shelf\nsay box\n'),
                         ["[[1, 7]]", "[1]"])

    def test_keeping_an_argument_makes_your_own(self):
        self.assertEqual(self.says('def tidy A0\n    mine is A0\n    add 9 to mine\n\nxs is [1]\ntidy xs\nsay xs\n'), ["[1]"])

    def test_setting_an_argument_sets_the_variable_given(self):
        self.assertEqual(self.says('def increase A0 by A1\n    A0 is A0 + A1\n\n'
                                   'def twice raise A0\n    increase A0 by 1\n    increase A0 by 1\n\n'
                                   'x is 12\nincrease x by 3\nsay x\ntwice raise x\nsay x\n'),
                         ["15", "17"])

    def test_an_argument_that_is_no_variable_changes_nothing(self):
        self.assertEqual(self.says('def next after A0 now\n    A0 is A0 + 1\n    A0\n\n'
                                   'x is 1\nsay next after 12 now\nsay next after x + 1 now\nsay x\n'),
                         ["13", "3", "1"])

    def test_any_word_that_sets_a_variable_does(self):
        self.assertEqual(self.says('python[written] bump A0\n    self["variables"][A0] = self["variables"][A0] * 10\n\n'
                                   'def grow A0\n    bump A0\n\nx is 4\ngrow x\nsay x\n'), ["40"])

    def test_what_a_def_keeps_stays_its_own(self):
        self.assertEqual(self.says('def count down A0\n    left is A0\n    left is left - 1\n    left\n\n'
                                   'n is 5\nsay count down n\nsay n\n'), ["4", "5"])

    def test_a_loop_name_is_the_item_itself(self):
        self.assertEqual(self.says('shelf is [1, 2]\nbox is 0\nfor each box in shelf : box is box * 10\n'
                                   'say shelf\nsay box\n'),
                         ["[10, 20]", "20"])
        self.assertEqual(self.says('def raise it A0\n    A0 is A0 + 1\n\nshelf is [1, 2]\nbox is 0\n'
                                   'for each box in shelf : raise it box\nsay shelf\n'),
                         ["[2, 3]"])
        self.assertEqual(self.says('shelf is ["a"]\nbox is 0\nfor each box in shelf : shelf is ["b"]\n'
                                   'say shelf\nsay box\n'),
                         ["['b']", "a"])

    def test_a_list_written_in_a_line_is_new_each_time(self):
        self.assertEqual(self.says('def grow A0\n    add 9 to A0\n    A0\n\nsay grow [1]\nsay grow [1]\n'),
                         ["[1, 9]", "[1, 9]"])


if __name__ == "__main__":
    unittest.main()
