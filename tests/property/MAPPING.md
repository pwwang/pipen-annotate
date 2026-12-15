# Property-test mapping — pipen-annotate

- Repo: `pipen-annotate`
- Branch: `property-tests`
- Base: `origin/master`
- Command: `/home/pwwang/github/pipen-annotate/.venv/bin/python/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- Test count: 15

## Per-test invariants

### `tests/property/test_sections_property.py::test_output_template_blocks_all_restored`

- Invariant: Restoring template blocks in each comma-separated output item preserves every template block in the parsed default value.
- Primary fix: `87b7fb2811a33ef1e8223ed9e1189fbca99e6f9c`
- Pre-fix commit: `e84e1cee81ba9e8f2f7f3398d652fca0d0a78f4d`
- Pre-fix buggy behaviour the test should expose: With two or more template blocks in one output item, the old replacement reused the stale item string and left earlier template blocks as <template#N> placeholders (or overwrote earlier substitutions).
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_empty_string_default_markdown`

- Invariant: Rendering an item with an empty-string default distinguishes it from None using an explicit "" default literal, never empty backticks.
- Primary fix: `4ca2fa6d85386a24f959dd0626c0ee2670636d91`
- Pre-fix commit: `87241c067b30fdce4efe7eca8a891a8e5ce1b9bc`
- Pre-fix buggy behaviour the test should expose: An empty-string default was rendered as empty backticks (*Default: ``*) instead of an explicit empty-string literal, making it look blank/missing.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_text_parsed_to_markdown_accepts_show_hidden`

- Invariant: TextParsed.to_markdown accepts the show_hidden flag like other parsed objects and produces identical markdown regardless of its value.
- Primary fix: `b157ce7d3c99653bc3debff11d90f15fb66bcda4`
- Pre-fix commit: `01f5aa51eddee128087cbbdbbdadf61d895f9bb3`
- Pre-fix buggy behaviour the test should expose: TextParsed.to_markdown took no arguments, so calling the shared to_markdown(show_hidden=...) interface raised TypeError.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_item_terms_markdown_indent`

- Invariant: Nested ItemTerms rendered to markdown indent each child level by exactly one FORMAT_INDENT and non-root levels render identically regardless of stored level metadata.
- Primary fix: `22772edee7d0e3b144c78e5a8d2e540fefff85d1`
- Pre-fix commit: `5304cf320a0bd25b5ba699ebda01e4cce8beb5e7`
- Pre-fix buggy behaviour the test should expose: Sub-item markdown indentation used FORMAT_INDENT * level, so deeper nested sub-items were over-indented (and high level metadata exploded indentation) instead of one indent per nesting level.
- Related commits: `2220079f20d2f722ab92821f96fd84898f330779`
- Demonstrated: pending

### `tests/property/test_annotate_property.py::test_update_annotation_preserves_container_and_section_types`

- Invariant: _update_annotation returns the other annotation unchanged when base is None and preserves the container class of other while merging, and annotate keeps concrete parsed section classes.
- Primary fix: `10a6f65e6969789a23f358fdba97ca0edf6311d1`
- Pre-fix commit: `67609fb91b65934861c16f0fcd4b229c42aa2153`
- Pre-fix buggy behaviour the test should expose: Merging with base=None allocated a plain OrderedDiot instead of returning other, and merging with a base copied base's class rather than other's class, losing subclasses/identity.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_term_merge_preserves_base_nested_info`

- Invariant: Merging parsed item terms never silently loses base nested subterm attributes or help when keys collide during annotation update.
- Primary fix: `328e18b3a3f6ad2a1a7c9ecbd3a41774d35f6571`
- Pre-fix commit: `aa352618c38d5e4277932688a199d9d68dcca5ef`
- Pre-fix buggy behaviour the test should expose: Updating a section with overlapping nested terms used a shallow terms.update() that replaced the base child term and silently dropped its base-only attributes and help.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_annotate_property.py::test_update_annotation_unregistered_sections`

- Invariant: Updating annotations with unregistered/custom section names replaces their values without raising KeyError.
- Primary fix: `b68f69b23fc47ff0d0858cf77d33fc2a238fdaf2`
- Pre-fix commit: `111183afee9bc27c77ac8009ab98b4f5908604e5`
- Pre-fix buggy behaviour the test should expose: Annotation update indexed SECTION_TYPES[key] directly, raising KeyError for unregistered custom section names instead of replacing the value.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_annotate_property.py::test_bare_item_without_help_consumed`

- Invariant: Bare item lines ending with ':' and no help (including attribute-bearing ones) inside a section are consumed and parsed rather than silently dropped.
- Primary fix: `898eb4b6fd22245151272562e6edf39348704331`
- Pre-fix commit: `44b0dade7c31d82a82a7c832d35e84fa6d95022c`
- Pre-fix buggy behaviour the test should expose: A colon-terminated item line whose prefix was neither a known section nor an identifier was dropped by the docstring scanner, so the bare item vanished from the parsed section.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_input_actions_depend_on_type`

- Invariant: SectionInput sets action to append only for files/dirs input types and extend for all other types, with nargs '+'.
- Primary fix: `167f1018439002a5458e1a8188f439f1da7677de`
- Pre-fix commit: `88bb2a8ded5cd5c5c563565591b83e3f38de9451`
- Pre-fix buggy behaviour the test should expose: SectionInput assigned action='append' to every input key regardless of type, instead of 'extend' for non-files/dirs types.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_summary_multiline_short`

- Invariant: SectionSummary.parse joins all dedented lines before the first blank line into the short summary and keeps subsequent lines as long, independent of indentation style.
- Primary fix: `63a8ff7fab2303da788920bd8842919592480317`
- Pre-fix commit: `ee71aad9e584451a1b7c5f01903f7ac90de8b39c`
- Pre-fix buggy behaviour the test should expose: Only the first summary line became short and continuation lines of the short paragraph leaked into long, with indentation not consistently dedented.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_items_section_registered`

- Invariant: The built-in Items section is registered under the correctly spelled name and parses item entries as ItemTerms.
- Primary fix: `981c089c24392861486a07fcad6185f85212f546`
- Pre-fix commit: `2619ed3c4fe14cb634546d9e8c5bd9200dab91e5`
- Pre-fix buggy behaviour the test should expose: SECTION_TYPES registered the typo 'Iterms' instead of 'Items', so an Items section fell back to raw text parsing.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_item_without_help_parses_with_empty_help`

- Invariant: Item lines with no help after the colon parse with an empty help string and any attributes intact instead of crashing.
- Primary fix: `4f7549f802a7b357a0dba8ec6f5b1e7bd527d5ed`
- Pre-fix commit: `af77650eb25a916c129aa6952fdcb741dfd735a4`
- Pre-fix buggy behaviour the test should expose: When an item line had no help text (regex group None), parsing called help.lstrip() and raised AttributeError.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_output_falsy_returns_empty`

- Invariant: SectionOutput with a falsy output declaration parses to an empty ItemTerms named after the section regardless of consumed lines.
- Primary fix: `9ae269e92e469a46c761d7718d82f21277860894`
- Pre-fix commit: `91bf74b06df0c24aff984a0ce0a22544a51e247d`
- Pre-fix buggy behaviour the test should expose: Parsing an output section whose class output was None (or another falsy value) did not short-circuit and raised an output type error / processed output incorrectly.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_sections_property.py::test_envs_none_equivalent_to_empty`

- Invariant: SectionEnvs treats a None envs mapping exactly like an empty mapping and leaves parsed items without defaults.
- Primary fix: `05a638a7e9db40c5c9ee5e7a4cc2bb68063b7bd4`
- Pre-fix commit: `f45d92520f592811ef40a9e5ad8b34751a9a4bfc`
- Pre-fix buggy behaviour the test should expose: When class envs was None, _update_attrs_with_cls called envs.items() and raised AttributeError instead of behaving like an empty mapping.
- Related commits: none
- Demonstrated: pending

### `tests/property/test_annotate_property.py::test_single_line_docstring_summary`

- Invariant: A single-line docstring without newlines produces a Summary with the stripped text as short and an empty long.
- Primary fix: `9e95eeb6743624959d11977683744da0408d66ce`
- Pre-fix commit: `b2928bac5d8d8816e47de71d675fd5ab9a3b8eb6`
- Pre-fix buggy behaviour the test should expose: Docstring preprocessing did first, rest = docstring.split('\n', 1), which raised ValueError for one-line docstrings with no newline.
- Related commits: none
- Demonstrated: pending

## Per-commit mapping

| sha | date | module | subject | test / reason |
|---|---|---|---|---|
| `87b7fb2811a33ef1e8223ed9e1189fbca99e6f9c` | 2026-04-20 | `pipen_annotate/sections.py` | fix: correct output replacement logic in SectionOutput class | `tests/property/test_sections_property.py::test_output_template_blocks_all_restored` |
| `b77843b926581b5efed23b1b74ed79ef9cdb0ae0` | 2023-10-21 | `-` | Fix test | tests only |
| `4ca2fa6d85386a24f959dd0626c0ee2670636d91` | 2023-10-21 | `pipen_annotate/sections.py` | Fix when default value is an empty string in `.to_markdown()` | `tests/property/test_sections_property.py::test_empty_string_default_markdown` |
| `b157ce7d3c99653bc3debff11d90f15fb66bcda4` | 2023-10-21 | `pipen_annotate/sections.py` | Fix missing argument for `TextParsed.to_markdown()` | `tests/property/test_sections_property.py::test_text_parsed_to_markdown_accepts_show_hidden` |
| `22772edee7d0e3b144c78e5a8d2e540fefff85d1` | 2023-10-21 | `pipen_annotate/sections.py` | Fix indent for sub-items in `.to_markdown()` | `tests/property/test_sections_property.py::test_item_terms_markdown_indent` |
| `2220079f20d2f722ab92821f96fd84898f330779` | 2023-10-21 | `pipen_annotate/sections.py` | Fix indent for sub-items in `.to_markdown()` | `tests/property/test_sections_property.py::test_item_terms_markdown_indent` |
| `10a6f65e6969789a23f358fdba97ca0edf6311d1` | 2023-06-11 | `pipen_annotate/annotate.py` | 🐛 Fix subclass of section not kept | `tests/property/test_annotate_property.py::test_update_annotation_preserves_container_and_section_types` |
| `328e18b3a3f6ad2a1a7c9ecbd3a41774d35f6571` | 2023-05-26 | `pipen_annotate/sections.py` | 🐛 Fix terms of SectionIterms object not being updated recursively | `tests/property/test_sections_property.py::test_term_merge_preserves_base_nested_info` |
| `b68f69b23fc47ff0d0858cf77d33fc2a238fdaf2` | 2023-04-10 | `pipen_annotate/annotate.py` | 🐛 Fix a bug for unregistered sections when update annotation | `tests/property/test_annotate_property.py::test_update_annotation_unregistered_sections` |
| `898eb4b6fd22245151272562e6edf39348704331` | 2023-03-08 | `pipen_annotate/annotate.py` | 🐛 Fix bare item (without help) not being consumed | `tests/property/test_annotate_property.py::test_bare_item_without_help_consumed` |
| `8fdd725bb14246fe923889481e20a55842748430` | 2023-03-08 | `pipen_annotate/annotate.py` | 🚨 Fix linting issue | linting/formatting only - no runtime change |
| `63a8ff7fab2303da788920bd8842919592480317` | 2023-03-03 | `pipen_annotate/sections.py` | 🚑 Fix multiline short in summary | `tests/property/test_sections_property.py::test_summary_multiline_short` |
| `981c089c24392861486a07fcad6185f85212f546` | 2023-02-27 | `pipen_annotate/annotate.py` | ✏️ Fix typo in SECTION_TYPES | `tests/property/test_sections_property.py::test_items_section_registered` |
| `4f7549f802a7b357a0dba8ec6f5b1e7bd527d5ed` | 2023-02-27 | `pipen_annotate/sections.py` | 🐛 Fix when help is None | `tests/property/test_sections_property.py::test_item_without_help_parses_with_empty_help` |
| `9ae269e92e469a46c761d7718d82f21277860894` | 2023-02-22 | `pipen_annotate/sections.py` | 🐛 Fix when output is None | `tests/property/test_sections_property.py::test_output_falsy_returns_empty` |
| `05a638a7e9db40c5c9ee5e7a4cc2bb68063b7bd4` | 2023-02-22 | `pipen_annotate/sections.py` | 🐛 Fix when envs is None | `tests/property/test_sections_property.py::test_envs_none_equivalent_to_empty` |
| `9e95eeb6743624959d11977683744da0408d66ce` | 2023-02-21 | `pipen_annotate/annotate.py` | 🐛 Fix parsing for one-liner docstring | `tests/property/test_annotate_property.py::test_single_line_docstring_summary` |
| `58fdd77ba171422aeebc1b5c7d5de38000b895c4` | 2023-02-21 | `-` | 📝 Fix README.md | docs only |
| `167f1018439002a5458e1a8188f439f1da7677de` | 2023-02-21 | `pipen_annotate/sections.py` | 🐛 Fix actions for input arguments | `tests/property/test_sections_property.py::test_input_actions_depend_on_type` |

## New bugs discovered

While writing these tests a bug in the current code was found and is documented with a minimal reproducer in `tests/property/NEW_BUGS.md`; library code was not patched here:

- Recursive term merge in `_update_terms` discards its result

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_sections_property.py::test_output_template_blocks_all_restored` | `e84e1cee81ba9e8f2f7f3398d652fca0d0a78f4d` | failed (assertion) at pre-fix | E       case=('out0:var:{{a}}{{a}}P', |
| `tests/property/test_sections_property.py::test_empty_string_default_markdown` | `87241c067b30fdce4efe7eca8a891a8e5ce1b9bc` | failed (assertion) at pre-fix | assert '*Default: `""`*.' in _markdown_for_default("") |
| `tests/property/test_sections_property.py::test_text_parsed_to_markdown_accepts_show_hidden` | `01f5aa51eddee128087cbbdbbdadf61d895f9bb3` | failed (assertion) at pre-fix | assert parsed.to_markdown(show_hidden=True) == base |
| `tests/property/test_sections_property.py::test_item_terms_markdown_indent` | `5304cf320a0bd25b5ba699ebda01e4cce8beb5e7` | failed (assertion) at pre-fix | E     ? ++++ |
| `tests/property/test_annotate_property.py::test_update_annotation_preserves_container_and_section_types` | `67609fb91b65934861c16f0fcd4b229c42aa2153` | failed (assertion) at pre-fix | E   Falsifying example: test_update_annotation_preserves_container_and_section_types( |
| `tests/property/test_sections_property.py::test_term_merge_preserves_base_nested_info` | `aa352618c38d5e4277932688a199d9d68dcca5ef` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-aa352618c3/pipen_ann |
| `tests/property/test_annotate_property.py::test_update_annotation_unregistered_sections` | `111183afee9bc27c77ac8009ab98b4f5908604e5` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerm' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-111183afee/pipen_anno |
| `tests/property/test_annotate_property.py::test_bare_item_without_help_consumed` | `44b0dade7c31d82a82a7c832d35e84fa6d95022c` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerm' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-44b0dade7c/pipen_anno |
| `tests/property/test_sections_property.py::test_input_actions_depend_on_type` | `88bb2a8ded5cd5c5c563565591b83e3f38de9451` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-88bb2a8ded/pipen_ann |
| `tests/property/test_sections_property.py::test_summary_multiline_short` | `ee71aad9e584451a1b7c5f01903f7ac90de8b39c` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-ee71aad9e5/pipen_ann |
| `tests/property/test_sections_property.py::test_items_section_registered` | `2619ed3c4fe14cb634546d9e8c5bd9200dab91e5` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-2619ed3c4f/pipen_ann |
| `tests/property/test_sections_property.py::test_item_without_help_parses_with_empty_help` | `af77650eb25a916c129aa6952fdcb741dfd735a4` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-af77650eb2/pipen_ann |
| `tests/property/test_sections_property.py::test_output_falsy_returns_empty` | `91bf74b06df0c24aff984a0ce0a22544a51e247d` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-91bf74b06d/pipen_ann |
| `tests/property/test_sections_property.py::test_envs_none_equivalent_to_empty` | `f45d92520f592811ef40a9e5ad8b34751a9a4bfc` | errored at pre-fix | E   ImportError: cannot import name 'ItemTerms' from 'pipen_annotate.sections' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-f45d92520f/pipen_ann |
| `tests/property/test_annotate_property.py::test_single_line_docstring_summary` | `b2928bac5d8d8816e47de71d675fd5ab9a3b8eb6` | errored at pre-fix | E   ImportError: cannot import name '_update_annotation' from 'pipen_annotate.annotate' (/home/pwwang/github/.opt-run/property/prefix/pipen-annotate-b2928bac5d/ |

Summary: 15 mapped tests; errored: 10, failed (assertion): 5.
