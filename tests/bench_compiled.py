"""What a compiled program has to beat: the three benchmark programs, timed.

Run from the sample folder:  python3 tests/bench_compiled.py [--json]

Times are per operation (a loop iteration, or a call of the recursive def), the
best of several runs in one warm process, so they leave out start-up and compiling.
Plain Python and Rust run a much larger argument, so that the cost of entering the
body hardly counts.
The columns: the interpreter, a build of today's `compile`, the same work in plain
Python, and, with rustc, the whole work inside one hand-written Rust body: what a
native executable is measured against (MACHINE-CODE.md).
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import interpreter  # noqa: E402  sets up the interpreter and the offline libraries
import programs  # noqa: E402
from deflang import build  # noqa: E402
from deflang.execute import Execute  # noqa: E402


def python_sum(n):
    total = 0
    for i in range(1, n + 1):
        total = total + i * i
    return total


def python_calls(n):
    def multiply(a, b):
        return a * b
    result = 0
    for i in range(1, n + 1):
        result = multiply(i, 3)
    return result


def python_fibonacci(n):
    return n if n < 2 else python_fibonacci(n - 1) + python_fibonacci(n - 2)


def fibonacci_calls(n):
    return 1 if n < 2 else 1 + fibonacci_calls(n - 1) + fibonacci_calls(n - 2)


# name -> (program, the line timed, its argument, the argument of plain Python and
# Rust, operations an argument takes, plain Python, Rust body)
BENCHMARKS = {
    "loop of calls": (
        programs.SUM_OF_SQUARES, "total of squares to {}", 1000, 1_000_000, lambda n: n, python_sum,
        """let mut total: i64 = 0;
    for i in 1..=A0.as_int()? { let i = std::hint::black_box(i); total += i * i; }
    Ok(Value::Int(total))"""),
    "one-line calls": (
        programs.ONE_LINE_CALLS, "repeated calls {}", 1000, 1_000_000, lambda n: n, python_calls,
        """let mut result: i64 = 0;
    for i in 1..=A0.as_int()? { result = std::hint::black_box(i) * 3; }
    Ok(Value::Int(result))"""),
    "recursion": (
        programs.RECURSION, "fibonacci {}", 12, 25, fibonacci_calls, python_fibonacci,
        """fn f(n: i64) -> i64 { let n = std::hint::black_box(n); if n < 2 { n } else { f(n - 1) + f(n - 2) } }
    Ok(Value::Int(f(A0.as_int()?)))"""),
}


def best(work, seconds=0.5, least=3):
    """The shortest of at least `least` runs, repeating for about `seconds`."""
    times, started = [], time.perf_counter()
    while len(times) < least or time.perf_counter() - started < seconds:
        before = time.perf_counter()
        work()
        times.append(time.perf_counter() - before)
    return min(times)


def interpreted(file: Path) -> Execute:
    execute = Execute(output=lambda value: None)
    execute.program_dir = file.parent
    for line in file.read_text().splitlines():
        execute.run(line)
    return execute


def built(file: Path) -> Execute:
    execute = Execute(output=lambda value: None)
    build.run_lines(execute, build.load(build.compile_program(str(file)), execute))
    return execute


def measure(name: str, rust: bool) -> dict:
    """{column: nanoseconds per operation} of one benchmark; checks every answer."""
    program, line, argument, large, operations, plain, body = BENCHMARKS[name]
    folder = Path(tempfile.mkdtemp(prefix="deflang-bench-")).resolve()
    try:
        interpreter.link_libraries(folder, "core", *(["rust"] if rust else []))
        file = folder / "main.def"
        file.write_text(program)
        columns = {"interpreter": interpreted(file), "build": built(file)}
        if rust:
            native = folder / "native.def"
            native.write_text(f"use core\nuse rust\n\nrust handwritten A0\n    {body}\n\n")
            columns["rust body"] = interpreted(native)
        result = {}
        for column, execute in columns.items():
            size = large if column == "rust body" else argument
            text = (f"handwritten {size}" if column == "rust body" else line.format(size))
            answer = execute.run(text)
            if answer != plain(size):
                raise AssertionError(f"{name}, {column}: {answer!r}, not {plain(size)!r}")
            result[column] = best(lambda: execute.run(text)) / operations(size) * 1e9
        result["plain python"] = best(lambda: plain(large)) / operations(large) * 1e9
        return result
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    arguments = parser.parse_args()
    rust = shutil.which(os.environ.get("RUSTC", "rustc")) is not None
    results = {name: measure(name, rust) for name in BENCHMARKS}
    if arguments.json:
        print(json.dumps(results, indent=2))
        return 0
    columns = list(next(iter(results.values())))
    print(f"{'ns per operation':18}" + "".join(f"{column:>15}" for column in columns))
    for name, result in results.items():
        print(f"{name:18}" + "".join(f"{result[column]:15,.1f}" for column in columns))
    return 0


if __name__ == "__main__":
    sys.exit(main())
