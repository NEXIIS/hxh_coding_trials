# Python reference notes

Source of truth for Python-specific trial content going forward: the
official CPython tutorial at docs.python.org. This file tracks what's been
verified there, so later trials build on confirmed behavior rather than
approximation. Updated as more topics get covered.

## Control flow -- docs.python.org/3/tutorial/controlflow.html

- **`range(n)`** stops *before* `n` -- it never includes it. `range(5)`
  yields 0,1,2,3,4. To include `n` itself, use `range(1, n + 1)`.
  This is Trial 6's whole point -- it's the single most common loop
  off-by-one for beginners, confirmed directly in the docs rather than
  assumed.
- `for` in Python iterates over the items of a sequence directly (a list,
  a string, a `range`) -- it is not an index-counter loop like C's `for`.
  Matters for how Trial 6+ should be worded: "loop from 1 to n" is a
  `range()` idiom, not the language's only loop shape.
- `break` exits the innermost loop; `continue` skips to the next
  iteration; both `for` and `while` support an `else` clause that runs
  only if the loop finished without hitting a `break`.
- **`while` statement** (confirmed directly from the language reference,
  not just the tutorial, for Trial 20): "repeated execution as long as an
  expression is true." Tests the expression, runs the body if true, and
  (for Trial 20's purposes) a `continue` "skips the rest of the suite and
  returns to testing the expression" -- the read-then-react-then-read-again
  shape Trial 20's sentinel loop depends on. Where `for` iterates a known
  sequence, `while` is condition-based -- the right tool exactly when the
  count isn't known ahead of time, which is the whole point of Trial 20.
- Functions: `def name(params):`, body indented, first statement can be a
  docstring. A function with no `return` (or a bare `return`) returns
  `None` -- it does not error or return 0.
- Default argument values are evaluated once, at definition time, not on
  every call. A mutable default (e.g. `def f(a, L=[])`) is a well-known
  trap: the same list is reused across calls. Worth a trial once we reach
  Functions.

## Data structures -- docs.python.org/3/tutorial/datastructures.html

- Core list methods: `append`, `insert`, `remove` (by value, raises
  `ValueError` if missing), `pop` (by index, defaults to last item),
  `sort`, `reverse`.
- List comprehensions (`[x*2 for x in vec]`) are the idiomatic way to
  build a list from another sequence -- worth introducing once basic
  loops are solid, not before.
- Dictionaries are unordered key:value mappings; `d[key]` raises
  `KeyError` on a missing key, `d.get(key)` returns `None` instead.

## Strings -- docs.python.org/3/library/stdtypes.html#text-sequence-type-str

Confirmed straight from the official page:
- Strings support all the same "common sequence operations" the same
  page lists for lists/tuples, including `len(s)` (0-indexed, same
  convention as lists).
- `str.count(sub)` returns the number of non-overlapping occurrences of
  a substring.
- `.upper()` / `.lower()` each return a new string -- strings are
  immutable, same as everywhere else in Python.
- `==` compares content correctly with no special handling needed --
  unlike Java, where this is a real trap (see java-reference-notes.md).

## Not yet fetched

- Exceptions / error handling -- not on the current roadmap, but the
  `KeyError`/`ValueError`/`IndexError` behaviors above will come up
  naturally once trials involve lists or dicts.
