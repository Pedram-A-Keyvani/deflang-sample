"""The IR's trees of def-language bodies mean what the interpreter reads."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interpreter  # noqa: E402
import programs  # noqa: E402
from ir_evaluator import TreeEvaluator  # noqa: E402
from deflang.exception import DefException  # noqa: E402
from deflang.execute import Execute  # noqa: E402
from deflang.ir import lower_program, validate_ir  # noqa: E402


class TestBodyTrees(unittest.TestCase):
    def load(self, text: str):
        """A program's definitions read, and its IR as a backend gets it: from JSON."""
        folder = Path(tempfile.mkdtemp(prefix="deflang-trees-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        interpreter.link_libraries(folder, "core")
        engine = Execute(output=self.said.append)
        engine.program_dir = folder
        for line in text.splitlines():
            engine.run(line)
        ir = json.loads(json.dumps(lower_program(engine)))
        validate_ir(ir)
        return engine, ir

    def setUp(self):
        self.said = []

    def body(self, engine, ir, source: str) -> dict:
        for index, definition in zip(ir["program_definitions"], engine.definitions):
            if definition.source == source and definition.language == "def":
                return ir["definition_records"][index]["tree"]
        self.fail(f"no def {source}")

    def both(self, program: str, line: str):
        """`line` run by the interpreter, and from the trees without the parser reading
        any body line; both must give the same."""
        engine, ir = self.load(program)
        node = engine._parser.parse(line)
        expected = node.evaluate(engine)

        engine, ir = self.load(program)
        node = engine._parser.parse(line)

        def no_parser(text):
            raise AssertionError(f"the trees left {text!r} to the parser")

        with TreeEvaluator(engine, ir) as evaluator:
            engine._parser.parse = no_parser
            found = node.evaluate(engine)
        self.assertEqual(found, expected)
        self.assertGreater(evaluator.bodies_run, 0)
        return found, evaluator

    def test_a_loop_of_calls(self):
        found, evaluator = self.both(programs.SUM_OF_SQUARES, "total of squares to 100")
        self.assertEqual(found, 338350)
        self.assertGreaterEqual(evaluator.words_run, 100)

    def test_one_line_calls(self):
        self.assertEqual(self.both(programs.ONE_LINE_CALLS, "repeated calls 50")[0], 150)

    def test_recursion(self):
        found, evaluator = self.both(programs.RECURSION, "fibonacci 12")
        self.assertEqual(found, 144)
        self.assertGreater(evaluator.bodies_run, 400)

    def test_a_call_keeps_its_variables(self):
        program = "use core\n\ntotal is 7\ndef reset\n    total is 0\n    total\n\n"
        self.assertEqual(self.both(program, "reset")[0], 0)

    def test_another_argument_name(self):
        program = "use core\nargument is X\ndef twice X0\n    X0 + X0\n\n"
        self.assertEqual(self.both(program, "twice 21")[0], 42)

    def test_a_tree_names_the_definitions_it_calls(self):
        engine, ir = self.load(programs.SUM_OF_SQUARES)
        body = self.body(engine, ir, "total of squares to A0")
        self.assertEqual([line["text"] for line in body["lines"]],
                         ["total is 0", "for each n in numbers from 1 to A0 : total is total + n timesitself", "total"])
        loop = body["lines"][1]["tree"]
        self.assertEqual(ir["definition_records"][loop["call"]]["source"], "for each A0 in A1 : A2")
        name, numbers, step = loop["arguments"]
        self.assertEqual(name["words"], "n")
        self.assertIsNotNone(numbers["tree"])
        self.assertEqual(ir["definition_records"][step["tree"]["call"]]["source"], "A0 is A1")
        self.assertEqual(body["lines"][2]["tree"], {"name": "total"})

    def test_bodies_that_are_not_lowered_say_why(self):
        engine, ir = self.load(
            "use core\n\nlimit is 3\n"
            "def under the limit A0\n    A0 < limit\n\n"
            "def jumps A0\n    A0 > 1 ?\n            say A0\n\n"
            "def[written] quoted A0\n    A0\n\n"
            "def imports\n    use math\n\n")
        for source, reason in (("under the limit A0", "reads 'limit'"),
                               ("jumps A0", "line 2 is not indented under the line above it"),
                               ("quoted A0", "keeps its arguments' words"),
                               ("imports", "is a statement")):
            self.assertIn(reason, self.body(engine, ir, source).get("unsupported", ""), source)

    def test_lines_under_a_line_are_in_it(self):
        engine, ir = self.load("use core\n\ndef grade A0\n    A0 > 5 ?\n        A0 > 8 ?\n            \"top\"\n"
                               "        \"high\"\n    is not ?\n        \"low\"\n\n")
        lines = self.body(engine, ir, "grade A0")["lines"]
        self.assertEqual([line["text"] for line in lines], ["A0 > 5 ?", "is not ?"])
        self.assertEqual([line["text"] for line in lines[0]["lines"]], ["A0 > 8 ?", '"high"'])
        self.assertEqual([line["text"] for line in lines[0]["lines"][0]["lines"]], ['"top"'])
        with TreeEvaluator(engine, ir) as trees:
            found = [engine._parser.parse(f"grade {n}").evaluate(engine) for n in (9, 7, 1)]
        self.assertEqual((found, trees.bodies_run), (["high", "high", "low"], 3))
        lines[0]["lines"][0]["lines"] = [{"text": "x"}]
        with self.assertRaisesRegex(DefException, "invalid body tree"):
            validate_ir(ir)

    def test_an_error_is_the_interpreters(self):
        program = "use core\n\ndef broken A0\n    A0 / 0\n\n"
        messages = []
        for trees in (False, True):
            engine, ir = self.load(program)
            node = engine._parser.parse("broken 1")
            try:
                if trees:
                    with TreeEvaluator(engine, ir):
                        node.evaluate(engine)
                else:
                    node.evaluate(engine)
            except DefException as error:
                messages.append(str(error))
        self.assertEqual(len(messages), 2)
        self.assertIn("ZeroDivisionError", messages[0])
        self.assertEqual(messages[1], messages[0])

    def test_a_damaged_tree_is_refused(self):
        engine, ir = self.load(programs.RECURSION)
        self.body(engine, ir, "fibonacci A0")["lines"][0]["tree"] = {"call": 10 ** 6, "text": "x", "arguments": []}
        with self.assertRaisesRegex(DefException, "invalid body tree"):
            validate_ir(ir)


if __name__ == "__main__":
    unittest.main()
