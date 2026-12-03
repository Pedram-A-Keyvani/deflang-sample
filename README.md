# deflang-sample

Sample programs in [def-lang](https://github.com/Pedram-A-Keyvani/deflang), using the
libraries of [deflang-lib](https://github.com/Pedram-A-Keyvani/deflang-lib), and the
tests of both.

| Sample | Shows |
|---|---|
| `hello-world/` | the smallest program: `say "Hello world!"` |
| `black-jack/` | asking for numbers, questions, `one of … is`, `their sum` |
| `bmi/` | asking for values, a program in two files (`use def/bmi`), questions inside a def |
| `times-table/` | a loop (`for each … in …`), and joined text with math inside |
| `website/` | a single page application of components: each one file with its view (HTML), style (CSS), script (JavaScript) and data; every address in `def/routes.def`; shared variables; `settings.toml` |

## Running a sample

Install the [def-lang interpreter](https://github.com/Pedram-A-Keyvani/deflang#install)
first. Python 3.11 or newer and Git are required. Installing a sample's libraries
needs an internet connection.

Start with `hello-world`:

```console
cd hello-world
def-lang install
def-lang run .
```

It prints `Hello world!`. Each sample is a program folder with `main.def` and
`libraries.toml`; `def-lang install` installs the libraries listed there. To run the
website instead, from the repository root:

```console
cd website
def-lang install
def-lang run .
```

The website runs at http://localhost:8000 until you press Ctrl+C.
`website/settings.toml` controls its settings and can be reloaded while it runs.

## The tests

The tests need the interpreter, library and sample repositories as siblings. From
the parent folder of this checkout, clone the other two repositories:

```console
git clone https://github.com/Pedram-A-Keyvani/deflang.git
git clone https://github.com/Pedram-A-Keyvani/deflang-lib.git
cd deflang-sample
python3 -m unittest discover -s tests
```

The tests use the sibling `deflang-lib` checkout directly and need no network.

- `tests/test_differential.py`: the same programs, interpreted and compiled, must print
  the same, fail the same and exit the same. `python3 tests/bench_compiled.py` times
  the programs a native executable has to be measured on.
- `tests/test_ir_bodies.py`: the IR's trees of `def` bodies, evaluated by
  `tests/ir_evaluator.py`, must give what the interpreter gives.
- `tests/test_keeping.py`: keeping a list copies it, naming it doesn't, and an
  argument written as a variable is that variable.
- `tests/test_native_programs.py`: native executables against the interpreter. It is
  skipped until the interpreter's `native/compiler` is built.
- `tests/test_execute.py`: the language, the libraries and the samples.
- `tests/test_examples.py`: every `// Example:` in the libraries and samples is run,
  and checked against its result.
