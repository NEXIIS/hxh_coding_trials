# Java reference notes

Source of truth for Java-specific trial content: the official Oracle Java
Tutorials (docs.oracle.com/javase/tutorial) and, where precision matters,
direct citations of the Java Language Specification (JLS).

## Verified against Trials 1-6

- `Scanner` (`java.util.Scanner`), `new Scanner(System.in)`, `.nextInt()` --
  confirmed as the standard, Oracle-documented way to read input from the
  console. Matches every Trial 3+ Java starter built so far.
- `for (int i = 1; i <= n; i++) { ... }` -- confirmed against Oracle's "The
  for Statement" tutorial page. Java's basic for loop is structurally
  identical to C's three-clause form; Java additionally has an
  "enhanced for" (`for (int x : someArray)`) for iterating collections,
  which will matter once the Arrays/Lists phase is built, but isn't used
  yet.
- `if` / `else if` / `else` -- confirmed against Oracle's "The if-then and
  if-then-else Statements" page. Matches Trials 4 and 5 exactly.
- **Remainder operator (`%`) sign:** confirmed directly from JLS §15.17.3 --
  the result has the same sign as the dividend (left operand), identical
  to C's rule. `(-3) % 2` is `-1` in Java (same as C): -3 divided by 2
  truncates toward zero to -1, and `(-1)*2 + (-1) = -3` checks out. As
  with C, this doesn't affect Trial 4's even/odd check (only `== 0` is
  tested), but it's the same trap waiting for any future trial that uses
  the actual remainder value rather than just checking for zero.

- **Method definitions** (Oracle's "Defining Methods" tutorial page):
  confirmed the six components, in order: modifiers, return type, name,
  parameter list in parens (empty parens for none -- unlike C, no
  explicit `void` needed there), an exception list, then the body in
  braces. Example confirmed straight from the page:
  `public double calculateAnswer(double wingSpan, int numberOfEngines) { ... }`.
  Since our trials call helper methods from `main`, which is `static`,
  those helpers need `static` too -- a method can't be called directly
  from a static context without it. `void` means no return value, same
  idea as C.

- **Arrays' `.length`.** Confirmed directly from the Java Language
  Specification (JLS, arrays chapter): "the public final field `length`,
  which contains the number of components of the array." It's a field,
  not a method -- `arr.length`, no parentheses -- which is exactly the
  opposite of `String`'s `.length()` (a method, confirmed separately
  below). Also confirmed: array indices run "from 0 to n-1, inclusive,"
  same 0-indexing as Python and C. Worth contrasting directly with the C
  notes (no built-in length at all) once that trial is written.
- **String `.length()`** -- confirmed directly from Oracle's official
  "Strings" tutorial page: "the length() method, which returns the
  number of characters contained in the string object," demonstrated as
  `palindrome.length()`. It's a method (parentheses required) -- the
  exact opposite of arrays' `.length` field (no parentheses). Easy to
  get backwards precisely because they look so similar.
- **`.equals()` vs `==` on Strings.** Confirmed from multiple sources
  including a documented real-world pitfall writeup: `==` on Strings
  compares object identity, not content. String *literals* often
  accidentally "work" with `==` due to compile-time interning, which is
  exactly what makes this trap dangerous -- it can look fine in a quick
  test and then fail on real input. Strings built at runtime (from
  `Scanner`, concatenation, `new String(...)`) are reliably NOT the same
  object even with identical content, so `==` on two separately-read
  `Scanner` inputs will reliably return `false` even when the text
  matches. `.equals()` is the correct content comparison. This means a
  trial built around comparing two `Scanner`-read strings will
  genuinely catch the `==` mistake as a real wrong-output failure, not
  just a theoretical one.

## Verified against Trials 20-22

- **`while` statement** (Oracle's "The while and do-while Statements"
  tutorial page): confirmed syntax `while (expression) { statements }`,
  testing the `boolean` expression before running the block, and
  continuing "until the expression evaluates to false." Structurally
  identical to Python's and C's `while` for Trial 20's purposes.
- **`continue`** (Oracle's "Branching Statements" tutorial page):
  confirmed directly -- the unlabeled form "skips to the end of the
  innermost loop's body and evaluates the boolean expression that
  controls the loop," with a separate labeled form for skipping an outer
  loop explicitly by name. Trial 22 only needs the unlabeled form (a
  single loop, no nesting).

## Not yet fetched

- `.substring()` and other String methods beyond `.length()`/`.equals()`
  -- not needed for the current roadmap yet.
