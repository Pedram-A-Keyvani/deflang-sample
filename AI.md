# Writing def-lang as an AI

def-lang is not in any training data, and its words are phrases of ordinary English, so a phrase that
sounds right is often not a word. Do not write from memory: look the words up, and let the compiler
tell you what is wrong. The [card](CARD.md) is the language on one page; this page is how to work.

## Before writing

1. Read the phrases once: `deflang index > PHRASES.md`. It lists every phrase of every library, a
   line each, under the `use` line that brings it, with what it does and an example.
2. For one thing: `deflang find "add to a list"`. It ranks the phrases that say it, and shows the `use` line
   each needs (none, when the file can write it already), what it does, an example and the kinds it takes.
3. Copy the shape of a sample ([black-jack](black-jack/black-jack.def) is the fullest) and change it.

## While writing

- **A file starts with its `use` lines.** The compiler has no words of its own: `def` is in
  `lib/languages`, `say` in `lib/console`, `is` and `for each` in `lib/forms`, `sum of` in `lib/lists`.
  A file reads only what it `use`s itself, not what the files it uses use.
- **Write the phrase as it is listed.** `sum of NUMBERS` is `sum of nums`, not `the sum of nums` or
  `summ of nums`. A word that is nearly right is not a word.
- **Put a comment over every word you define**, with an `// Example:` and the result on the next line
  (`//          → 19`). It says what the word gives, and `make check` runs the examples of the library.
- **Parenthesize what you are not sure of.** A phrase that starts with a word takes all that follows
  (`say "x: " x` is `say ("x: " x)`), so a line often reads other than it looks.
- **A list or a table is copied when a name is set to it**, as in `other is basket`: changing one does not change the other.
- **Rules end the word.** `"bust" when the total of HAND > 21` is a line of its own in a word, and when it holds the word ends and gives it.

## When a line does not read

Run it (or `deflang read FILE`). The error names the line and one of these:

| The error says | Do |
|---|---|
| `cannot read this line without `use lib/lists`` | add that `use` line |
| `cannot read this line without `use NAME from FILE`` | a name another file shares: add that line |
| `no word fits it, or it uses a name that is never set`, then `did you mean ...` | take the phrase it lists, or look for another with `deflang find` |
| the same, with no suggestion | a name may be unset, or the phrase is not written the way any word is: `deflang find` the idea in other words |
| `does not take a whole number`, with `read as: ...` | the line was grouped another way than you meant: add parentheses where `read as` is wrong |
| `this line reads two ways: ..., and ...` | it shows both readings: write parentheses (or a comma) for the one you meant |
| `two words read this equally well: FILE:LINE and FILE:LINE` | two libraries define the same phrase: leave one `use` out, or give the file its own word |

`deflang words FILE` lists what the file can write now, and `deflang read FILE` how each line was grouped.
`deflang check FILE` says what could be cleaner in the words the file defines.

## Habits that save runs

- Write a few lines, run them, then write more. One unknown phrase stops the whole file at the first line it cannot read.
- When a phrase fails, `find` the idea before trying another spelling: the library may have it as `VALUE as a number`, not `number of VALUE`.
- Keep a name apart from the words of phrases (see the card's traps): a name that is also a word makes `hand is bust` set `hand`.
