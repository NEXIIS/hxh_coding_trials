# C reference notes

Source of truth for C-specific trial content: cppreference.com (the de facto
community-maintained reference, closely tracking the ISO C standard) and,
where precision matters, direct citations of the C99/C11 standard text.
C has no single Python-docs-style official tutorial, so cppreference is the
most authoritative freely available source in practice.

## Verified against Trials 1-6

- `scanf("%d", &n)` is the correct, standard idiom for reading a single
  integer -- matches cppreference's own examples. Confirmed our existing
  Trial 3/4/5/6 starters use it correctly (address-of operator required,
  since scanf writes through a pointer).
- `printf`/`scanf` format specifiers: `%d` for `int`, matches every trial
  built so far -- none of them use floats, so no `%f` precision questions
  come up yet.
- `for (int i = 1; i <= n; i++)` -- the three-clause for loop (init;
  condition; increment) is C's only for-loop form (no C-style
  range-based/enhanced for like Java's). Confirmed Trial 6's C solution
  uses this correctly.
- **Remainder operator (`%`) sign, since C99/C11:** the result takes the
  sign of the *dividend* (left operand), not always positive. `-3 % 2` is
  `-1` in C, not `1` (this was implementation-defined before C99 -- fixed
  by the standard since). Confirmed this doesn't affect Trial 4's
  even/odd check, since it only tests `== 0`, and a remainder of 0 is 0
  regardless of sign convention. Would matter a lot if a future trial
  needed the *value* of a negative remainder, not just whether it's zero.
- **Function definitions** (cppreference.com/c/language/function_definition,
  the C-specific page, not the C++ one -- the two are easy to conflate on
  cppreference since it covers both): `return_type name(params) { body }`.
  Confirmed examples: `int f(int a, int b) { return 7; }` and, for a
  function taking no parameters, `int g(void) { return 8; }` -- C wants an
  explicit `void` for "no parameters," unlike Python or Java where empty
  parentheses alone are enough. Parameters are passed by value: a function
  can't modify the caller's variable through a plain (non-pointer)
  parameter -- confirmed from the same page ("every named parameter is an
  lvalue" with its own storage, not an alias to the caller's variable).
- **Arrays have no built-in length.** Confirmed from cppreference and a
  corroborating source: C arrays don't carry their own size anywhere --
  `sizeof(arr) / sizeof(arr[0])` (total bytes divided by one element's
  bytes) is the standard idiom for getting the element count. This only
  works in the same scope where the array was declared with a known,
  fixed size -- it breaks once the array is passed into a function, where
  it decays to a bare pointer (not needed for this level's trials, but
  worth knowing before a later one passes arrays into functions).
- **C has no built-in string type at all.** A "string" is just a `char`
  array ending in a null character (`'\0'`), confirmed from cppreference.
  This is the single biggest conceptual difference from Python/Java in
  this whole curriculum. Two functions from `<string.h>`, confirmed
  directly:
  - `strlen(str)` -- returns the length up to (not including) the null
    terminator. Confirmed a real, distinct trap from the array-length one
    above: `sizeof` on a char array gives the *buffer's total size*, not
    the string's actual content length -- cppreference's own example has
    an 11-character string sitting in a 100-byte buffer, where
    `sizeof(mystr)` is 100 but `strlen(mystr)` is 11. These answer
    different questions and are easy to conflate.
  - `strcmp(s1, s2)` -- returns 0 when the strings are equal (not `1`/
    `true` -- this trips people expecting a boolean). `==` cannot be used
    to compare string content at all here (it would compare pointer
    addresses); `strcmp(...) == 0` is the actual content-equality check.
  - Reading a whitespace-free word into a `char` array via
    `scanf("%s", buffer)` is the standard idiom for this level's trials
    (all test names are single words, sidestepping the separate question
    of reading a line with spaces).

## Verified against Trials 20-22

- **`while` loop** (cppreference.com/c/language/while): `while (expression)
  statement` "executes a statement repeatedly until the expression becomes
  equal to zero," testing *before* each iteration (same as Python's and
  Java's `while` -- all three test up front, none of them are a do-while).
  Confirmed Trial 20's read-react-read-again shape matches this directly.
- **`continue`** (cppreference.com/c/language/continue): "causes a jump...
  to the end of the loop body," skipping "the remaining portion of the
  enclosing for, while, or do-while loop body." Confirmed from the page's
  own nested-loop example that when loops are nested, only the
  *immediately enclosing* loop is affected -- matters for Trial 22, which
  uses a single (non-nested) loop, so there's no ambiguity about which
  loop `continue` applies to, but it's worth having confirmed for when a
  future trial nests loops with `continue` inside them.

## Not yet fetched

- Arrays of structs, pointers beyond what's covered above -- not needed
  yet for the current roadmap.
