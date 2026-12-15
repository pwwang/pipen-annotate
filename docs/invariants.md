# Implicit invariants — `pipen-annotate`

Scope: `pipen-annotate` docstring-section parsing, inheritance merge, and memoization on classes. Two counterexamples affect annotation correctness/caching.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | Subclass annotations merge inherited nested section items (e.g. nested `Args` namespace options) with the subclass's items | `pipen_annotate/sections.py:408-428; annotate.py:109-129` | counterexample found | YES — annotation results are cached in `cls.__meta__`, so a wrong merge is cached permanently | Argument: `_update_terms` recursively merges attributes/help (415-425) but line 426 calls `_update_terms(base[key].terms, value.terms)` and discards the returned mapping; base was deep-copied at 410, so the recursive result is lost. Minimized `xfail` test `test_nested_terms_merge_from_subclass`: base `foo: Options: - x`, subclass `foo: Options: - y` → subclass still only has `x`. |
| INV-2 | `annotate(cls)` reflects the current state of `cls.__doc__` | `pipen_annotate/annotate.py:141-164, 270-273` | counterexample found | YES — result memoized in `cls.__meta__['annotate_annotated']` | Argument: `annotate` returns the marked cached dict when present and class is Proc/ProcGroup (141-145); `_format_doc` rewrites `cls.__doc__` afterwards (272-273). Minimized `xfail` test `test_annotate_reflects_updated_docstring`: `annotate` before and after `annotate.format_doc(P, vars={'x':'there'})` returns the stale `'Hi {{x}}.'`. |
| INV-3 | `annotate(cls)` is idempotent for an unchanged class (successive calls return equal annotations) | `pipen_annotate/annotate.py:141-164` | proven | YES — relies on the class-level cache; only safe while docstrings/marks are immutable after first call | Argument: first call computes and stores the dict in `cls.__meta__` via `mark(annotate_annotated=annotated)` (162); later calls return that same object (141-145). Passing test `test_annotate_idempotent`. |
| INV-4 | `Proc` annotations always contain Summary/Input/Output/Envs sections (even when the docstring omits them) | `pipen_annotate/annotate.py:92-105` | proven | No | Argument: after parsing, missing sections are filled by constructing the corresponding Section and `.parse()`ing it (93-100); ProcGroup gets `Args` (102-105). Passing test `test_annotate_default_sections`. |
| INV-5 | `mark()` metadata is not inherited across `Proc`/`ProcGroup` subclasses (needed so cached annotations are per-class) | `pipen/utils.py:748-768; pipen/proc.py:370; pipen_annotate/annotate.py:160-162` | argued-only | YES — if `__meta__` were shared, the cached annotation of a base would leak into subclasses | Argument: `Proc.__init_subclass__` resets `cls.__meta__` (pipen/proc.py:370); `annotate` stores the annotation via `mark` on each class. For non-Proc plain classes passed to annotate (`is_proc_or_pg` false path re-annotates every time, 145-146), no cache is used. Argued-only cross-repo dependency. |

## Details
### INV-1
- Invariant: Subclass annotations merge inherited nested section items (e.g. nested `Args` namespace options) with the subclass's items
- Location: `pipen_annotate/sections.py:408-428; annotate.py:109-129`
- Status: **counterexample found**
- Optimization relevance: YES — annotation results are cached in `cls.__meta__`, so a wrong merge is cached permanently
- Evidence: Argument: `_update_terms` recursively merges attributes/help (415-425) but line 426 calls `_update_terms(base[key].terms, value.terms)` and discards the returned mapping; base was deep-copied at 410, so the recursive result is lost. Minimized `xfail` test `test_nested_terms_merge_from_subclass`: base `foo: Options: - x`, subclass `foo: Options: - y` → subclass still only has `x`.

### INV-2
- Invariant: `annotate(cls)` reflects the current state of `cls.__doc__`
- Location: `pipen_annotate/annotate.py:141-164, 270-273`
- Status: **counterexample found**
- Optimization relevance: YES — result memoized in `cls.__meta__['annotate_annotated']`
- Evidence: Argument: `annotate` returns the marked cached dict when present and class is Proc/ProcGroup (141-145); `_format_doc` rewrites `cls.__doc__` afterwards (272-273). Minimized `xfail` test `test_annotate_reflects_updated_docstring`: `annotate` before and after `annotate.format_doc(P, vars={'x':'there'})` returns the stale `'Hi {{x}}.'`.

### INV-3
- Invariant: `annotate(cls)` is idempotent for an unchanged class (successive calls return equal annotations)
- Location: `pipen_annotate/annotate.py:141-164`
- Status: **proven**
- Optimization relevance: YES — relies on the class-level cache; only safe while docstrings/marks are immutable after first call
- Evidence: Argument: first call computes and stores the dict in `cls.__meta__` via `mark(annotate_annotated=annotated)` (162); later calls return that same object (141-145). Passing test `test_annotate_idempotent`.

### INV-4
- Invariant: `Proc` annotations always contain Summary/Input/Output/Envs sections (even when the docstring omits them)
- Location: `pipen_annotate/annotate.py:92-105`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: after parsing, missing sections are filled by constructing the corresponding Section and `.parse()`ing it (93-100); ProcGroup gets `Args` (102-105). Passing test `test_annotate_default_sections`.

### INV-5
- Invariant: `mark()` metadata is not inherited across `Proc`/`ProcGroup` subclasses (needed so cached annotations are per-class)
- Location: `pipen/utils.py:748-768; pipen/proc.py:370; pipen_annotate/annotate.py:160-162`
- Status: **argued-only**
- Optimization relevance: YES — if `__meta__` were shared, the cached annotation of a base would leak into subclasses
- Evidence: Argument: `Proc.__init_subclass__` resets `cls.__meta__` (pipen/proc.py:370); `annotate` stores the annotation via `mark` on each class. For non-Proc plain classes passed to annotate (`is_proc_or_pg` false path re-annotates every time, 145-146), no cache is used. Argued-only cross-repo dependency.
