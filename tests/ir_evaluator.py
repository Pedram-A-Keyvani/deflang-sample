"""Run def-language bodies from the trees of an IR, to show the trees are complete.

Only for tests: it is not a way to run programs. The interpreter does everything
around a body (the call, `language def`, its variables); where it would read a line
of a body that has trees, or words the IR read (`for each ... : WORDS`), the tree is
evaluated instead.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interpreter  # noqa: E402,F401  sets up the interpreter and the offline libraries
from deflang.values import Line  # noqa: E402


class Words(str):
    """A phrase's words, carrying the tree the IR read them as."""

    def __new__(cls, text, tree):
        words = super().__new__(cls, text)
        words.tree = tree
        return words


_MARK = "\x00tree "  # stands for a body line whose tree is to be evaluated


def _marks(index, lines, step, path=(), indent=""):
    """A mark for each line, indented as the line is."""
    for number, line in enumerate(lines):
        yield f"{indent}{_MARK}{index} " + " ".join(map(str, (*path, number)))
        yield from _marks(index, line.get("lines", ()), step, (*path, number), indent + step)


class TreeEvaluator:
    def __init__(self, engine, ir: dict):
        self.engine = engine
        self.records = ir["definition_records"]
        self.definitions = dict(zip(ir["program_definitions"], engine.definitions))
        self.ids = {id(definition): index for index, definition in self.definitions.items()}
        self.bodies_run = 0
        self.words_run = 0

    def __enter__(self):
        engine = self.engine
        self._run_lines, self._run = engine.run_lines, engine.run
        read_line = engine._line

        def run_lines(text, definition=None):
            index = self.ids.get(id(definition))
            body = None if index is None else self.records[index].get("tree")
            if body is None or "lines" not in body:
                return self._run_lines(text, definition)
            self.bodies_run += 1
            marks = _marks(index, body["lines"], " " * definition.indent)
            return self._run_lines("\n".join(marks), definition)

        def run(code, hooks=()):
            if isinstance(code, Words) and code.tree is not None:
                self.words_run += 1
                return self.evaluate(code.tree)
            return self._run(code, hooks)

        def line(text, level, hooks):
            # the interpreter does what it does around a line: its level and its answer
            if text.startswith(_MARK):
                index, *path = map(int, text[len(_MARK):].split())
                found = {"lines": self.records[index]["tree"]["lines"]}
                for number in path:
                    found = found["lines"][number]
                return self.evaluate(found["tree"]), False
            return read_line(text, level, hooks)

        engine.run_lines, engine.run, engine._line = run_lines, run, line
        return self

    def __exit__(self, *exception):
        del self.engine.run_lines, self.engine.run, self.engine._line

    def evaluate(self, node):
        if "literal" in node:
            return node["literal"]
        if "name" in node:
            return self.engine._lookup(node["name"])
        arguments = []
        for argument in node["arguments"]:
            if "words" in argument:
                arguments.append(Words(argument["words"], argument["tree"]))
            elif "kept" in argument:
                file = argument["file"]
                arguments.append(Line(argument["kept"], Path(file) if file else None))
            else:
                arguments.append(self.evaluate(argument))
        variables = self.engine._variables
        places = {number: (variables, argument["name"]) for number, argument in enumerate(node["arguments"])
                  if argument.get("name") in variables}
        return self.engine.call(self.definitions[node["call"]], arguments, node["text"], places)
