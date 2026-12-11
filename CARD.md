# def-lang on one page

A program reads like a journal of how a job is done: each line says one thing, in words.
The [guide](GUIDE.md) says more, and the [compiler's README](../deflang-c/README.md) how it is read.

## A file

```
use lib/languages        // def
use lib/forms            // is, when, for each, repeat, if ... otherwise
use lib/console          // say, give
use lib/lists            // sum of
use lib/comparison       // > =

// The total of the cards in HAND.
// Example: the total of [10, 9]
//          → 19
def the total of HAND
    sum of HAND

// "bust", "twenty-one", or the total of HAND.
def what HAND is worth
    "bust" when the total of HAND > 21
    "twenty-one" when the total of HAND = 21
    the total of HAND

hand is [10, 9, 5]
say what hand is worth           // bust
```

The comment over a word says what it gives, and an `// Example:` shows it at work (deflang-c's
`make check` runs those of deflang-lib). A rule (`... when ...`) answers and ends the word when its question
holds; otherwise the word's value is that of its last line.

| Line | Says |
|---|---|
| `NAME is VALUE` | sets a name: lower case, and it belongs to the body that sets it |
| `ACTION when QUESTION` | a rule: when QUESTION holds, ACTION runs, gives the word's value, and the word ends |
| `VALUE if QUESTION otherwise OTHER` | one of two values; only the one chosen is worked out |
| `QUESTION ?` (or `is QUESTION ?`) | the lines indented under it run when it holds |
| `for each ITEM in ITEMS : ...` | the rest of the line, or the lines under it, for each item |
| `repeat COUNT times : ...`, `repeat while QUESTION : ...` | again and again |
| `say VALUE`, `give NAME` | write a line; read one into NAME |
| `fail with MESSAGE` | stop, with the message |

A word's places are in CAPITALS (`the total of HAND`); in its body, `HAND` is what it was given
and `hand` is a name of the body's own. A word cannot set what it was given.

## How a line is grouped

A line is split by its loosest word first. Each word says which it is; one that says nothing is a
phrase, the tightest:

| Read as | Words | So |
|---|---|---|
| a line | `is`, `when`, `for each` | `x is a + b` is `x is (a + b)` |
| a step | `say`, `give`, `if ... otherwise`, `both`, `either`, `not`, text next to text | `say "x: " x` is `say ("x: " x)` |
| a question | `=`, `<`, `>=`, `contains`, `is between`, `has`, `at`, `rounded` | `n + 1 > 2` is `(n + 1) > 2` |
| a sum | `+`, `-` | `a - b - c` is `(a - b) - c` |
| a product | `*`, `/` | `a + b * c` is `a + (b * c)` |
| a phrase | `count of`, `the total of`: every word you write | `count of names + 1` is `(count of names) + 1` |

A word says it in brackets (deflang-lib v0.5.0 on): `def[a question] VALUE is between LOW and HIGH`.
Parentheses group a line any other way. `deflang read FILE` shows how each line was grouped, and
an error about a word given the wrong kind of value shows it too:

```
shop.def, line 6: `count of ITEMS` does not take a whole number
    say count of 2 + 1
    read as: say ((count of 2) + 1)
```

## Traps

- **A phrase holds tight.** `twice 3 + 1` is `(twice 3) + 1`, which is 7. Write `twice (3 + 1)`
  for 8.
- **Two names side by side** need text between them: `first "" second` joins them; `first second`
  is not a line.
- **Places in a row** (`def paid AMOUNT BET`) are hard to read: `paid 1 + 1 2` is `paid (1 + 1) 2`.
  Put a word between them: `def paid AMOUNT on BET`.
- **A name and an `is` phrase.** With a name `bust` set, `hand is bust` sets `hand`, and
  `say hand is bust` is an error. Name things apart from the words of phrases.
- **`is between` includes its ends:** `10 is between 1 and 10` holds, as `random number between 1
  and 6` can give 1 or 6.
- **A rule is a line of its own**, and only in a word: it ends the word.
- **`HAND` and `hand` are two names.** In a body, the capitals are what the word was given.

## Tools

| Command | Does |
|---|---|
| `deflang run APP` | build and run |
| `deflang read FILE` | each line, grouped |
| `deflang words FILE` | every word the file can use, where it is, and what it is read as |
| `deflang install APP` | fetch the packages its `package.txt` needs |
