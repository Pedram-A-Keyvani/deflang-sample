# Writing an app with deflang-lib

An app is a folder with a `package.txt`. It says which file the program starts in and which packages it uses,
and the words come from those packages, mostly [deflang-lib](https://github.com/Pedram-A-Keyvani/deflang-lib).
This is how an app is written. The [compiler's README](../deflang-c/README.md) says how the compiler reads it,
and [README.md](README.md) here says how to run the samples, all of which are written this way.

```console
deflang new my-app       # my-app/package.txt, my-app.def and a package.sum
deflang run my-app
```

```
// my-app/package.txt
start my-app.def
needs github.com/Pedram-A-Keyvani/deflang-lib v0.3.0 as lib
```

## A program

A program is a file of lines. `use` brings in a library: a file of words, in a package the app lists.

```
use lib/languages      // to write `def`
use lib/forms          // is, if ... otherwise
use lib/console        // give, say
use lib/comparison     // <
use lib/math           // + -

def fibonacci NUMBER
    lower is NUMBER - 1
    lowest is NUMBER - 2
    NUMBER if NUMBER < 2 otherwise fibonacci lower + fibonacci lowest

give size
say fibonacci size
```

- **A word** is a phrase with a body. Words in capitals, like `NUMBER`, stand for what it is given.
- **A body's value** is that of its last line that has one.
- **A name** exists in the body that sets it. A word cannot set what it was given.
- **Lists and tables** are copied when a name or another list or table keeps them.
- **A question** is a line ending in `?`; the lines indented under it run if it is true.
- **A loop** takes what follows `:`, or the lines indented under it.

## Keywords

The words that a library gives a program to write words with. They come from `deflang-lib`; the compiler reads
only [a few of its own](../deflang-c/README.md#keywords).

| Keyword | Where |
|---|---|
| `def`, `machine` | [Writing a word](#writing-a-word) |
| `given`, `gives` | [Writing a word](#writing-a-word) |
| `cshared` | [Writing a word](#writing-a-word) |
| `naming` | [Which word reads a line](#which-word-reads-a-line) |
| `[a line]`, `[a step]`, `[a question]`, `[a sum]`, `[a product]`, `[level N]` | [Which word reads a line](#which-word-reads-a-line) |
| `shared`, `use NAME from FILE` | [Shared names](#shared-names) |
| `[for NAME in ...]`, `[literal NAME]` | [Arguments and flags](#arguments-and-flags) |
| `answers` | [the compiler's README](../deflang-c/README.md#questions-answered-while-compiling) |
| `is`, `if ... otherwise`, `for each`, `repeat` | [A program](#a-program), and `forms` in [the library](#the-library) |

## Writing a word

In def-lang:

```
def NUMBER squared
    NUMBER * NUMBER
```

Or in C, one version for each kind of value it takes. The first that fits runs.

```
machine A > B
    given int, int, gives bool
        return A > B;
    given value, value, gives bool
        return dl_compare(A, B, where) > 0;
```

| After `given` and `gives` | In C |
|---|---|
| `int`, `bool`, `float` | `int64_t`, `bool`, `double` |
| `text`, `list`, `table` | `dl_text`, `dl_list`, `dl_table` |
| `value` | `dl_value`, of any kind |
| `range` (after `gives`) | `dl_range(first, last)` |
| `int or float or text` (after `gives`) | `dl_value`, of one of those kinds |
| `nothing` | `given nothing`: the word takes nothing |

A C body borrows what it is given, and what it returns is the caller's: use
`dl_keep` to return something it was given. `where` says which line used the word,
for `dl_error(where, ...)`. A `cshared` block holds C that words share.

## Shared names

A name belongs to the body that sets it. For data that words share while the app runs, declare it
once with `shared` (from `lib/statements`):

```
use lib/statements

shared total is 0

def count ONE
    total is total + ONE
```

`total` is the same variable in all of this file's words and lines. Another file gets it only by
asking, and `use` of the file alone does not:

```
use total from counter               // `total` here is counter's
use total as visits from counter     // or under a name of your own
```

That takes the one name, not the file's words, and is not passed on. Without it, a `total` set in a
word is that word's own. What was given to a word hides a shared name. Data fixed when the program is written is better kept in the
kernel, which is looked up while compiling.

## Which word reads a line

A line is split by its loosest word first. A word says what it is read as, in brackets, from the
loosest to the tightest:

```
kernel set[a line] NAME is VALUE
machine[a step] say VALUE
machine[a question] A = B
machine[a sum] A + B
machine[a product] A * B          // 2 + 3 * 4  is  2 + (3 * 4)
machine length of TEXT            // says none: a phrase, so length of name + 1  is  (length of name) + 1
```

1. The loosest splits first: a line, a step, a question, a sum, a product, and last a phrase.
2. Words read as the same go from the left (`a - b - c` is `(a - b) - c`), but a phrase that
   starts with a word takes all that follows it (`half of n squared` is `half of (n squared)`).
3. Parentheses override all of it.
4. `[level N]` puts a word between these, which are the levels 0 to 4: number-words reads
   billion to hundred as 5 to 8, between a product and a phrase.

If words from two files read a line equally well, that is an error naming both. `deflang read FILE`
shows how each line was grouped, `deflang words FILE` what each word is read as, and an error about
a word given the wrong kind of value shows the grouping of its line. The [card](CARD.md) has all of
it on one page, with the traps.

`naming` before `machine` makes the first argument the name of a variable: the word gets the name as a
text, and the name gets what the word gives. `give` is written that way.

Phrases written one under another, with no body between, share the next body.

## Arguments and flags

Arguments are words in capitals (`PERCENT percent of WHOLE`). Flags go in brackets after the
language: `machine[for SIGN in [>=, >, <=, <]] A SIGN B` makes the four orders from one body.

An abbreviation is in capitals too, so say that it is part of the phrase:
`def[literal HTML] VALUE as HTML`. An argument that the body never uses is reported as an error.

## The library

[deflang-lib](https://github.com/Pedram-A-Keyvani/deflang-lib) is the package of the language's own
words, one file for each subject: its README lists them. The rule: **a word is written in def-lang unless it cannot be**.
C is for what def-lang is built on (arithmetic, text and list access, the clock, chance)
and for the few words whose speed matters (`sum of`, `largest of`, comparisons). Words
that only combine other words, like `average of`, `first of`, `last of`, `random item of`,
`is between` and `is empty`, are def-lang. One word has one body.

An error inside a library word is reported at the line of the program that used it.


The samples in this repository show these words at work: `hello-world` and `bmi` are the smallest,
`black-jack` and `times-table` use lists and loops, `benchmarks` are small programs read from the input,
and `website` defines its own words (`html`, `css` and `javascript` blocks, a web server) inside the app.
