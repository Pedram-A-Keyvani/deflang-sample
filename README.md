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

Install the compiler (it needs Linux, `git`, `make` and `gcc`), and get the samples beside it:

```console
git clone https://github.com/Pedram-A-Keyvani/deflang-c.git
git clone https://github.com/Pedram-A-Keyvani/deflang-lib.git
git clone https://github.com/Pedram-A-Keyvani/deflang-sample.git
make -C deflang-c install
```

`~/.local/bin` must be on your PATH. Then, in `deflang-sample`, every command is
`deflang COMMAND PROGRAM`:

```console
deflang run hello-world
deflang run bmi
deflang build bmi bmi-app
```

A benchmark reads its size, or its text, from the input:

```console
deflang build benchmarks/fib.def fib-app
echo 35 | ./fib-app
```

## Samples for the older interpreter

`website/`, `native-interop/` and `tests/` belong to the first def-lang, written in Python, and
do not run with the compiler, which has no web words yet. All the samples as they were for it
are at the git tag `python-samples`.
