# deflang-sample

Sample programs in def-lang, for the compiler in
[deflang-c](https://github.com/Pedram-A-Keyvani/deflang-c) and the words in
[deflang-lib](https://github.com/Pedram-A-Keyvani/deflang-lib).

| Sample | Shows |
|---|---|
| `hello-world/` | the smallest program: `say "Hello world!"` |
| `black-jack/` | asking for numbers, a question, `if ... otherwise` |
| `bmi/` | a program in two files, and questions inside a word |
| `times-table/` | a loop, and text joined with math |
| `benchmarks/` | the programs that measure speed: numbers, recursion, lists and text |

## Running a sample

Put the three repositories side by side, then build the compiler (it needs `make` and `gcc`):

```console
git clone https://github.com/Pedram-A-Keyvani/deflang-c.git
git clone https://github.com/Pedram-A-Keyvani/deflang-lib.git
git clone https://github.com/Pedram-A-Keyvani/deflang-sample.git
make -C deflang-c
```

Run a sample folder (it starts at `main.def`), or build an executable from it:

```console
cd deflang-sample
../deflang-c/deflang run hello-world
../deflang-c/deflang build bmi bmi-app && ./bmi-app
```

A benchmark reads its size, or its text, from the input:

```console
../deflang-c/deflang build benchmarks/fib.def fib && echo 35 | ./fib
```

## Samples for the older interpreter

`website/`, `native-interop/` and `tests/` belong to the first def-lang, written in Python, and
do not run with the compiler, which has no web words yet. All the samples as they were for it
are at the git tag `python-samples`.
