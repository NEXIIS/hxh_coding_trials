# HxH Coding Trials — Expanded Curriculum Design (Phase 1)

**Goal**: 15 levels, ~50 trials — from "Hello World" to algorithms & data structures

---

## Design Principles (from existing codebase)

1. **Teach, then test** — every trial leads with a lesson (per-language syntax)
2. **Cross-language gaps are features** — trials target documented differences (C no string type, Java `.length` vs `.length()`, Python mutable defaults)
3. **Locking = play order, not trial number** — `ordered_trial_sequence()` is source of truth
4. **Function enforcement** — AST for Python, regex for C/Java (honest about limitations)
5. **Atomic progress + file locking** — survives concurrent CLI + GUI

---

## Current Curriculum (Baseline)

| Level | Name | Trials | Concepts |
|-------|------|--------|----------|
| 1 | Output | 1 | `print`/`printf`/`println` |
| 2 | Variables & Arithmetic | 1 | `int`, `+`, `-`, `*`, `/` |
| 3 | Input | 1 | `input()`/`scanf`/`Scanner` |
| 4 | Conditionals | 2 | `if/elif/else`, `%` even/odd, chained ranges |
| 5 | Loops | 4 | `for` counting, `while` sentinel, nested, `continue` |
| 6 | Functions | 3 | def/return, multi-param, loop-in-function |
| 7 | Arrays & Lists | 3 | index access, length/sizeof/.length, max-finding |
| 8 | Strings | 3 | len/strlen/.length(), == vs equals/strcmp, char counting |
| 9 | Mixed Review | 3 | longest string, password validation, even counting |
| 10 | Capstone | 1 | multi-applicant PASS/FAIL with function |

---

## Expanded Curriculum (15 Levels, ~50 Trials)

### Level 11: Dictionaries & Maps (3 trials)
*New concept: key-value mappings — Python `dict`, C struct arrays, Java `HashMap`*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 23 | **The Hunter Registry** | Create dict/map, add entries, lookup by key | Python: `d[key]`, C: linear search struct array, Java: `map.get(key)` |
| 24 | **Frequency Counter** | Count occurrences of each input word | Python: `Counter`/dict, C: parallel arrays, Java: `Map.merge` |
| 25 | **Nen Type Registry** | Nested dict/map: category → list of users | Python: `dict[str, list[str]]`, C: array of structs with dynamic arrays, Java: `Map<String, List<String>>` |

**Key teaching moment**: C has no built-in map — must build from arrays/structs. Java `HashMap` vs Python `dict` iteration order.

---

### Level 12: File I/O (3 trials)
*New concept: reading/writing files — paths, modes, error handling*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 26 | **The Exam Archives** | Read all lines from file into list/array | Python: `open().readlines()`, C: `fgets` loop, Java: `Files.readAllLines` |
| 27 | **Writing Results** | Write computed results to output file | Python: `with open() as f: f.write()`, C: `fprintf`, Java: `Files.write` |
| 28 | **Log Parser** | Parse structured log file (CSV-like), compute stats | Python: `split(',')`, C: `strtok`/`sscanf`, Java: `split(",")` |

**Key teaching moment**: Python `with` auto-closes; C/Java need explicit close. Error handling: Python raises, C returns NULL, Java throws.

---

### Level 13: Recursion (3 trials)
*New concept: functions calling themselves — base case, stack frame, tree recursion*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 29 | **The Tower of Heaven** | Factorial / sum 1..n recursively | All three similar; Python recursion limit (~1000) vs C/Java stack |
| 30 | **Fibonacci Spiral** | Tree recursion (naive fib), then memoized | Python: `functools.lru_cache`, C: manual array memo, Java: `Map` memo |
| 31 | **Directory Walker** | Recursive directory traversal (simulated with nested lists) | Python: `os.walk`, C: manual stack, Java: `Files.walkFileTree` |

**Key teaching moment**: Tail recursion not optimized in any of the three. Memoization patterns differ.

---

### Level 14: Sorting & Searching (4 trials)
*New concept: algorithmic thinking — complexity, in-place vs new array, stability*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 32 | **Bubble Sort** | Implement bubble sort on array/list | Python: list mutable, C: array in-place, Java: array in-place |
| 33 | **Binary Search** | Search sorted array (iterative + recursive) | Index calculation identical; C needs count param |
| 34 | **Insertion Sort** | Insertion sort with shift visualization | Good for animation: show shifting elements |
| 35 | **Merge Sort** | Divide-and-conquer merge sort | Python: list slicing creates copies; C/Java need temp arrays |

**Key teaching moment**: Python `list.sort()` / `sorted()` are Timsort (O(n log n)). C `qsort` needs comparator function. Java `Arrays.sort` uses dual-pivot quicksort (primitives) / Timsort (objects).

---

### Level 15: Data Structures — Stacks & Queues (3 trials)
*New concept: LIFO/FIFO abstractions — implementation + built-ins*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 36 | **The Card Stack** | Stack: push/pop/peek with list/array | Python: `list.append/pop`, C: array + top index, Java: `ArrayDeque` |
| 37 | **The Waiting Line** | Queue: enqueue/dequeue/peek | Python: `collections.deque`, C: circular array, Java: `Queue`/`ArrayDeque` |
| 38 | **Balanced Brackets** | Stack application: validate `()[]{}` nesting | Classic stack problem; all three use same logic |

**Key teaching moment**: Python list is dynamic array (amortized O(1) append). C needs manual resize or fixed capacity. Java `ArrayDeque` is circular array.

---

### Level 16: Data Structures — Linked Lists (3 trials)
*New concept: pointers/references, dynamic allocation, traversal*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 39 | **Node Chain** | Build singly-linked list, traverse, print | C: `struct Node*`, Python: class with `next`, Java: class with `next` |
| 40 | **Insert & Delete** | Insert at head/tail, delete by value | C: pointer-to-pointer or double pointer; Python/Java: reference reassignment |
| 41 | **Reverse In-Place** | Reverse linked list iteratively | Three-pointer technique identical across all three |

**Key teaching moment**: This is where C shines (explicit pointers) and Python/Java use references. Memory management: C manual `malloc`/`free`, Python/Java GC.

---

### Level 17: Data Structures — Trees (3 trials)
*New concept: hierarchical data, recursion natural fit*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 42 | **Binary Tree Builder** | Build tree from input, inorder traversal | C: `struct Node { int val; struct Node *left, *right; }`, Python/Java: class |
| 43 | **Tree Height & Size** | Recursive height, node count | Natural recursion in all three |
| 44 | **BST Search/Insert** | Binary search tree operations | C: double pointer for insert; Python/Java: return new root |

**Key teaching moment**: Trees expose recursion elegance. C struct vs Python/Java class.

---

### Level 18: Modules & Packages (2 trials)
*New concept: code organization, imports, visibility*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 45 | **The Hunter Library** | Split code across files, import functions | Python: `from module import func`, C: `.h` + `.c` + compile together, Java: `package` + `import` |
| 46 | **Standard Library Tour** | Use `math`/`random`/`datetime` (Python), `<stdlib.h>`/`<time.h>` (C), `java.util.*` (Java) | Show ecosystem differences |

**Key teaching moment**: Python modules are files. C headers separate declaration/definition. Java packages mirror directory structure.

---

### Level 19: Error Handling (3 trials)
*New concept: exceptions, error codes, graceful failure*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 47 | **Try-Except-Catch** | Handle division by zero, file not found | Python: `try/except`, C: check return codes/errno, Java: `try/catch` |
| 48 | **Custom Errors** | Define and raise/throw custom exceptions | Python: `class MyError(Exception)`, C: enum error codes, Java: `extends Exception` |
| 49 | **Finally / Defer** | Cleanup (file close) on success or failure | Python: `finally`, C: manual cleanup / `goto cleanup`, Java: `finally` / try-with-resources |

**Key teaching moment**: C has no exceptions — error codes + `errno`. Java checked vs unchecked. Python EAFP vs LBYL.

---

### Level 20: Capstone II — The Hunter Exam Finals (2 trials)
*New concept: synthesis of everything — larger program, multiple files*

| Trial | Title | Concept | Cross-Language Gap |
|-------|-------|---------|-------------------|
| 50 | **The Final Exam — Part 1** | Multi-file project: read applicants from file, process with functions, use dict/map for stats, write results | All concepts combined; C requires Makefile or multi-file compile |
| 51 | **The Final Exam — Part 2** | Add menu-driven interface, error handling, data persistence | Full application loop |

---

## Total: 15 Levels, 51 Trials (23→51 = +29 new trials)

| Level Range | Theme | Trial Count |
|-------------|-------|-------------|
| 1-5 | Basics (I/O, vars, conditionals, loops) | 9 |
| 6-10 | Core CS (functions, arrays, strings, review, capstone) | 13 |
| 11-15 | Data Structures I (dicts, files, recursion, sorting, stacks/queues) | 16 |
| 16-18 | Data Structures II (linked lists, trees, modules) | 8 |
| 19-20 | Advanced (errors, capstone II) | 5 |

---

## HxH Theming per Level Arc

| Arc | Levels | Narrative |
|-----|--------|-----------|
| **Heavens Arena** | 1-5 | Tower climbing — each floor a trial |
| **Yorknew City** | 6-10 | Auction house — functions = items, arrays = catalogs |
| **Greed Island** | 11-15 | Card game — dicts = spell cards, files = save slots |
| **Chimera Ant** | 16-18 | Evolution — linked lists = cells, trees = colony |
| **13th Chairman Election** | 19-20 | Politics — error handling = debate, capstone = vote |

---

## Implementation Notes

### Trial Numbering Strategy
- Keep existing 1-22 unchanged (backward compatibility)
- New trials: 23-51
- Levels 11-20 append to `LEVELS` dict
- `ordered_trial_sequence()` auto-handles play order

### New Engine Features Needed (Phase 2)
1. **Property-based testing** — random inputs, verify invariants
2. **Hidden test cases** — not shown to user, prevent hardcoding
3. **Performance budgets** — max time/memory per trial
4. **XP/rank system** — per-trial XP, level ranks (Rookie → Hunter → Pro)
5. **Streak tracking** — daily login, consecutive passes
6. **Achievement badges** — "First Blood", "Polyglot", "Speedrunner"

### GUI Animations (Phase 3)
- Spring physics for progress rings
- Particle burst on level-up
- Code morph: user code → reference solution diff
- Nen-type color aura (Enhancement=blue, Emission=red, etc.)

---

## Next Steps

1. **Review & approve** this curriculum design
2. **Phase 2**: Implement engine v3 (property tests, hidden cases, XP, streaks)
3. **Phase 3**: GUI rewrite with animation core + HxH theming
4. **Phase 4**: Write all 29 new trial definitions in `checker.py`
5. **Phase 5**: MCP server for trial generation & analytics

---

**Ready for Phase 2 when you approve the curriculum.**