# New bug found while testing current code

## Recursive term merge in `_update_terms` discards its result

`pipen_annotate/sections.py`, `_update_terms` recurses with
`_update_terms(base[key].terms, value.terms)` but ignores the returned copy.
As a result, when two parsed item trees share a parent item, override
attributes/help and new children under nested subterms are silently lost.
The current library source was not modified.

### Minimal reproducer

```python
from pipen_annotate.sections import SectionItems

def parse(lines):
    section = SectionItems(None, "Items")
    for line in lines:
        section.consume(line)
    return section.parse()

base = parse(["root: base", "    - child (x=1): base child"])
other = parse([
    "root: other",
    "    - child (y=2): other child",
    "    - added: added child",
])
merged = SectionItems.update_parsed(base, other)

print(dict(merged["root"].terms["child"].attrs))
print(merged["root"].terms["child"].help)
print(list(merged["root"].terms))
```

### Expected

- `merged["root"].terms["child"].attrs` contains both `x=1` and `y=2`
  (`{'x': '1', 'y': '2'}`).
- `merged["root"].terms["child"].help == "other child"`.
- `merged["root"].terms` contains both `child` and `added`.

### Actual

- Child attrs: `{'x': '1'}` (override attr `y` lost).
- Child help: `'base child'` (override help lost).
- Nested keys: `['child']` (new nested child `added` lost).
- Root-level merge works (`merged["root"].help == "other"`), confirming the
  recursion result is the discarded part.
