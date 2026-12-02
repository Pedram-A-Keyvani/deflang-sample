"""Programs for the differential test and the benchmarks.

They are Python texts, not .def files, so they are not part of the parse corpus.
"""

SUM_OF_SQUARES = """use core

def A0 timesitself
    A0 * A0

def total of squares to A0
    total is 0
    for each n in numbers from 1 to A0 : total is total + n timesitself
    total

"""

ONE_LINE_CALLS = """use core

def multiply A0 by A1
    A0 * A1

def repeated calls A0
    result is 0
    for each n in numbers from 1 to A0 : result is multiply n by 3
    result

"""

RECURSION = """use core

def fibonacci A0
    lower is A0 - 1
    lowest is A0 - 2
    A0 if A0 < 2 otherwise fibonacci lower + fibonacci lowest

"""
