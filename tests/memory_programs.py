"""Programs over texts, lists and tables, for the differential test of native
executables. They are Python texts, not .def files, so they are not part of the
parse corpus. Each is run after `use core`."""
import random

# every word, what keeping a value copies, and `for each`
WORDS = {
 "texts": '''name is "Ada"
greeting is "hello " name
say greeting
n is length of name
say name " has " n " letters"
say words of "  a  bb   ccc "
say "a b" in upper case
say "ÀBC straße İ" in lower case
say "straße ŉ" in upper case
say greeting starts with "hel"
say greeting starts with "x"
say "a, b ,c" split by ","
say "file.tar.gz.gz" without ".gz" at the end
say "n=" 5
say 2.5 "x"
x is "12"
say x + 1
''',
 "lists": '''xs is [3, 9, 2]
say count of xs
say first of xs
say last of xs
say largest of xs
say smallest of xs
say sum of xs
say sum of [0.1, 0.2, 0.3]
say sum of [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1]
say sum of [10000000000000000.5, 1.5, 1.5, 0.1]
say xs joined with ", "
say xs # 2
say xs # 0
say xs contains 9
say xs contains 4
add 4 to xs
say xs
remove 9 from xs
say xs
xs
add "a" to other
say other
add other to xs
add "b" to other
say xs
say other
say [[1, 2], ["a", "it's"]]
say []
say count of []
say [1.0, True, None]
''',
 "copies": '''basket is ["apple"]
other is basket
add "gift" to basket
say basket
say other
box is ["x"]
shelf is []
add box to shelf
add "y" to box
say shelf
a is [1]
add a to a
say a
t is a new table
put basket in t at "b"
add "z" to basket
say t
u is t
put 1 in t at "n"
say u
say t over u
''',
 "tables": '''t is a new table
put 5 in t at "five"
put "six" in t at 6
put 7 in t at "five"
say t
say t at "five"
say t at 6
say t at "none"
say t has "five"
say t has "nope"
say names of t
say count of t
for each key in t : say key " " t at key
u is a new table
put 1 in u at "z"
say t over u
say u over t
say count of a new table
say t contains "five"
''',
 "loops": '''for each c in "héllo" : say c
for each x in [1, 2, 3] : say x * 10
xs is [1, 2, 3]
it is 0
for each it in xs : it is it * 2
say xs
say it
words is ["a"]
seen is []
for each w in words : add w "!" to seen
say seen
''',
 "grow": '''xs is [1]
def step A0 A1
    add A1 + 1 to A0
for each x in xs : step xs x if x < 5 otherwise None
say xs
shelf is [[1], [2]]
for each item in shelf : add 0 to item
say shelf
for each item in shelf : item is 5
say shelf
ys is ["a", "b"]
y is 0
for each y in ys : ys is ["new"]
say ys
say y
zs is [1, 2, 3]
z is 0
for each z in zs : remove z from zs
say zs
say z
''',
 "defs": '''def shout A0
    big is A0 in upper case
    big "!"
say shout "hi"
def grow A0
    add 1 to A0
    A0
xs is [7]
say grow xs
say xs
say grow [1]
say grow [1]
def reset A0
    A0 is []
reset xs
say xs
def couple of A0 and A1
    both is []
    add A0 to both
    add A1 to both
    both
p is couple of "a" and [1, 2]
say p
def total A0
    sum of A0
say total [1, 2, 3.5]
def name of person A0
    A0 at "name"
t is a new table
put "Bo" in t at "name"
say name of person t
def double each A0
    for each n in A0 : n is n * 2
ys is [1, 2]
double each ys
say ys
def label A0 A1
    A0 ": " A1
say label "x" 5
say label "y" [1]
def count down A0
    add A0 to seen
    count down (A0 - 1) if A0 > 0 otherwise seen
def build A0
    out is ""
    for each n in numbers from 1 to A0 : out is out "ab"
    out
say build 5
say length of build 1000
''',
 "numbers": '''r is numbers from 1 to 5
say r
add 6 to r
say r
say numbers from 3 to 0
say count of numbers from 1 to 100
say 1 = 1.0
say "a" = "a"
say [1] = [1.0]
say [1] = [2]
say "1" = 1
say [] = []
say [1] if [] otherwise "empty"
say "yes" if "x" otherwise "no"
say "yes" if "" otherwise "no"
say "٣" + 1
say "\\u200b" "|" 
say ["\\u200b", "\\n", "é", "\\x01", "😀"]
''',
 "a list has no names": 'say [1] has "a"\n',
 "a quote in a text": 'say "it\'s" + 1\n',
 "a text after a position": 'say [1] # "x"\n',
}
# each stops with the error the interpreter reports
ERRORS = {
 "len": "say count of 5\n",
 "first": "say first of []\n",
 "firsttext": 'say first of ""\n',
 "firstnum": "say first of 5\n",
 "firsttable": "say first of a new table\n",
 "lasttable": "say last of a new table\n",
 "max": "say largest of []\n",
 "min": "say smallest of []\n",
 "maxtext": 'say largest of ["a"]\n',
 "sumx": 'say sum of ["a"]\n',
 "sumint": 'say sum of 5\n',
 "item": "say [1] # 5\n",
 "itemf": "say [1] # 1.5\n",
 "itemtf": 'say "ab" # 1.5\n',
 "contains": "say 5 contains 1\n",
 "containst": 'say "abc" contains 1\n',
 "containsd": 't is a new table\nsay t contains [1]\n',
 "append": "x is 5\nadd 1 to x\n",
 "appendt": 'x is "s"\nadd 1 to x\n',
 "remove": 'x is [1]\nremove 2 from x\n',
 "removet": 'x is "abc"\nremove "b" from x\n',
 "removen": 'x is 5\nremove 2 from x\n',
 "putn": 'x is 5\nput 1 in x at "a"\n',
 "putl": 'x is [1]\nput 1 in x at "a"\n',
 "at": 'say [1] at "a"\n',
 "has": 'say 5 has "a"\n',
 "names": "say names of 5\n",
 "over": "say 5 over a new table\n",
 "over2": "t is a new table\nsay t over [1]\n",
 "split": 'say "a" split by ""\n',
 "each": "for each x in 5 : say x\n",
 "eachchg": 't is a new table\nput 1 in t at "a"\nfor each k in t : put 1 in t at "b"\n',
 "plus": 'say [1] + 1\n',
 "indef": 'def f A0\n    say "in"\n    first of A0\nsay f []\n',
 "indef2": 'def f A0\n    A0 is 5\n    A0 # 3\nxs is [1]\nsay f xs\n',
 "removedef": 'def f A0\n    remove 3 from A0\nxs is [1]\nf xs\n',
 "length": "say length of None\n",
}

# what a name stands for: defs, loop items, and values that come and go
NAMES_AND_DEFS = {
 "item-def": '''def bump A0
    A0 is A0 + 1
xs is [1, 2]
n is 0
for each n in xs : bump n
say xs
say n
''',
 "item-def-lines": '''def wipe A0
    add 0 to A0
    A0 is A0 "!"
    say A0
xs is [[1], [2]]
n is 0
for each n in xs : wipe n
say xs
say n
''',
 "param-loop": '''def f A0
    for each A0 in [4, 5] : say A0
v is 1
f v
say v
def g A0 A1
    for each A1 in A0 : A1 is A1 * 2
    A0
w is 0
say g [1, 2] w
say w
''',
 "nested": '''xs is [[1, 2], [3]]
row is 0
cell is 0
def twice each A0
    c is 0
    for each c in A0 : c is c * 2
for each row in xs : twice each row
say xs
say row
''',
 "replace-after-remove": '''def f A0 A1
    remove A1 from A0
    A1
xs is [5, 5, 6]
k is 0
for each k in xs : k is k + 100
say xs
t is a new table
put 1 in t at "a"
put 2 in t at "b"
key is 0
for each key in t : key is key "!"
say t
say key
''',
 "returns": '''def make A0
    out is []
    add A0 to out
    out
a is make [1]
b is make a
add 2 to a
say a
say b
def pick A0
    first of A0
c is pick b
add 9 to c
say b
say c
d is make "t"
say d
say make make make 1
''',
 "inline": '''def head A0
    A0 # 1
def joined A0 A1
    A0 "-" A1
say head ["a"]
say joined "x" [1]
def same A0
    A0
xs is [1]
ys is same xs
add 2 to ys
say xs
say ys
''',
 "inline-error": '''def sum two A0 A1
    A0 + A1
say sum two "a" [1]
''',
 "recursion": '''def down A0 A1
    add A0 to A1
    down (A0 - 1) A1 if A0 > 0 otherwise A1
def depth A0
    box is []
    add A0 to box
    less is A0 - 1
    deeper is []
    deeper is depth less if A0 > 0 otherwise []
    add deeper to box
    box
say depth 5
def tree A0
    t is a new table
    less is A0 - 1
    next is "leaf"
    next is tree less if A0 > 0 otherwise "leaf"
    put next in t at "next"
    t
say tree 4
''',
 "forever": '''def go A0
    keep is []
    add A0 to keep
    go A0 "x"
say go "a"
''',
 "if-heap": '''x is "a" if 1 otherwise [2]
say x
x is "a" if 0 otherwise [2]
say x
n is 0
for each n in numbers from 1 to 3 : x is x "!" if n = 2 otherwise n
say x
say n
''',
 "var-kinds": '''v is 1
say v
v is "one"
say v
w is []
add v to w
v is w
say v
v is count of v
say v + 1
v is a new table
say v
v is numbers from 1 to 2
add v to v
say v
''',
 "loop-items": '''xs is [1]
i is 0
for each i in xs : xs is "gone"
say xs
say i
for each i in [] : say "no"
say i
for each i in "" : say "no"
for each i in a new table : say "no"
say i
''',
 "results": '''"text line"
[1, 2]
a new table
x is [3]
x
x # 1
count of x
def nothing here A0
    b is A0
    b
nothing here []
''',
 "literal-fresh": '''def go
    x is [1]
    add 9 to x
    x
say go
say go
def grow A0
    add 2 to A0
    A0
say grow [1]
say grow [1]
for each n in numbers from 1 to 3 : say grow [8]
''',
}

# random programs: most use the words with values that fit, every fourth anything
CONSTANTS = ["0", "1", "2", "-1", "3", "1.5", '"a"', '"b c"', '""', '"7"', "[]", "[1, 2]", '["x"]', "[[1], []]", "True", "None"]

def pick(r, names):
    return r.choice(names) if names and r.random() < 0.7 else r.choice(CONSTANTS)

LISTS = ["[]", "[1, 2]", "[3, 1.5]", '["x", "y"]']
NUMBERS = ["0", "1", "2", "-1", "1.5", '"7"']
TEXTS = ['"a"', '"b c"', '""', '"Aa,b"', '","']

def typed(r, names):
    """A value that mostly fits."""
    def of(constants, likely):
        have = [n for n in names if n in likely]
        if have and r.random() < 0.6:
            return r.choice(have)
        return r.choice(constants)
    lists = lambda: of(LISTS, ["pile", "seen", "own"])
    tables = lambda: of(["a new table"] if False else ["shelf"], ["shelf", "box"]) if any(n in names for n in ["shelf", "box"]) else "[]"
    numbers = lambda: of(NUMBERS, ["north", "count"])
    texts = lambda: of(TEXTS, ["south"])
    return r.choice([
        lambda: f"count of {lists()}", lambda: f"{lists()} contains {numbers()}", lambda: f"{lists()} joined with {texts()}",
        lambda: f"sum of {r.choice(['[1, 2]', '[0.1, 0.2, 0.3]', '[1, \"2\"]'])}", lambda: f"{lists()} # 1",
        lambda: f"{numbers()} + {numbers()}", lambda: f"{lists()} = {lists()}", lambda: f"length of {texts()}",
        lambda: f"words of {texts()}", lambda: f"{texts()} in upper case", lambda: f"{texts()} split by \",\"",
        lambda: f"{texts()} without \"b\" at the end", lambda: f'{texts()} "-" {lists()}', lambda: f'"<" {tables()}',
        lambda: f"{tables()} at \"k\"", lambda: f"{tables()} has \"j\"", lambda: f"names of {tables()}",
        lambda: f"{tables()} over {tables()}", lambda: lists(), lambda: tables(), lambda: texts(), lambda: numbers(),
        lambda: f"{lists()} if {lists()} otherwise {texts()}",
    ])()

def value(r, names, defs):
    if CAREFUL and r.random() < 0.93:
        if defs and r.random() < 0.15:
            name, arity = r.choice(defs)
            return f"{name} " + " and ".join(r.choice(["pile", "[1]", "seen", "own"] if "own" in names else ["pile", "[1]", "seen"]) for _ in range(arity))
        return typed(r, names)
    a, b = pick(r, names), pick(r, names)
    forms = [a, f"count of {a}", f"first of {a}", f"last of {a}", f"{a} # {b}", f"{a} contains {b}",
             f"{a} joined with {b}", f"sum of {a}", f"largest of {a}", f"smallest of {a}",
             f"{a} + {b}", f"{a} = {b}", f"{a} < {b}", f"length of {a}", f"words of {a}",
             f"{a} in upper case", f"{a} starts with {b}", f"{a} split by {b}", f"{a} without {b} at the end",
             f'{a} "-" {b}', f'"<" {a}', f"{a} at {b}", f"{a} has {b}", f"names of {a}", f"{a} over {b}",
             f"numbers from 1 to {r.randint(1, 4)}", "a new table", f"{a} if {b} otherwise {pick(r, names)}"]
    if defs and r.random() < 0.3:
        name, arity = r.choice(defs)
        return f"{name} " + " and ".join(pick(r, names) for _ in range(arity))
    if r.random() < 0.3:
        return a
    return r.choice(forms)

def statement(r, names, containers, defs, loop=None):
    """One line; `containers` are names that hold a list or a table."""
    k = r.random()
    lists, tables = containers
    if k < 0.2 and lists:
        return f"add {pick(r, names)} to {r.choice(lists)}"
    if k < 0.25 and lists:
        return f"remove {pick(r, names)} from {r.choice(lists)}"
    if k < 0.38 and tables:
        return f"put {pick(r, names)} in {r.choice(tables)} at {r.choice(['\"k\"', '\"j\"', '1'])}"
    if k < 0.5:
        return f"{r.choice(names)} is {value(r, names, defs)}"
    if k < 0.65 and loop is None:
        item = r.choice(["each", "other"])
        over = r.choice(names)
        if r.random() < 0.8 and (lists or tables):
            over = r.choice(lists + tables)
        step = r.choice([f"{item} is {value(r, names + [item], [])}", f"add {pick(r, [item])} to seen",
                         f"say {item}", f"add 9 to {item}", f'put 1 in {item} at "z"'])
        if over == "seen" and ("seen" in step):
            step = f"say {item}"
        if r.random() < 0.3 and defs and over != "seen":
            n, arity = r.choice(defs)
            step = f"{n} " + " and ".join([item] + [pick(r, [item]) for _ in range(arity - 1)])
        return f"for each {item} in {over} : {step}"
    if k < 0.8 and defs:
        n, arity = r.choice(defs)
        return f"{n} " + " and ".join(pick(r, names) for _ in range(arity))
    return ("say " if r.random() < 0.7 else "") + value(r, names, defs)

CAREFUL = False

def random_program(seed):
    global CAREFUL
    r = random.Random(seed)
    CAREFUL = seed % 4 != 0
    text, defs = "use core\n", []
    for word in ["alpha", "beta", "gamma"][:r.randint(0, 3)]:
        arity = r.randint(1, 2)
        params = [f"A{n}" for n in range(arity)]
        text += f"def {word} " + " and ".join(params) + "\n"
        text += "    own is []\n    box is a new table\n    seen is []\n    each is 0\n    other is 0\n"
        names = params + ["own", "box"]
        for _ in range(r.randint(1, 4)):
            containers = (["own", "seen"] + params, ["box"] + ([] if CAREFUL else params))
            text += "    " + statement(r, names, containers, defs) + "\n"
        text += f"    {value(r, names + ['seen'], defs)}\n\n"
        defs.append((word, arity))
    top = ["north", "south", "pile", "shelf"]
    text += f"north is {r.choice(NUMBERS if CAREFUL else CONSTANTS)}\nsouth is {r.choice(TEXTS if CAREFUL else CONSTANTS)}\npile is {r.choice(['[]', '[1, 2]', '[[1], [2]]', '[\"a\"]'])}\n"
    text += "shelf is a new table\nseen is []\neach is 0\nother is 0\n"
    if r.random() < 0.5:
        text += 'put pile in shelf at "k"\n'
    for _ in range(r.randint(2, 9)):
        text += statement(r, top, (["pile", "seen"], ["shelf"]), defs) + "\n"
        if r.random() < 0.4:
            text += f"say {r.choice(top + ['seen', 'each'])}\n"
    return text + "say north\nsay south\nsay pile\nsay shelf\nsay seen\n"
