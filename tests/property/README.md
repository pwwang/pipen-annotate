# Property tests for pipen-annotate

Property-based tests (pytest + Hypothesis) encode general invariants restored by
historical bug fixes: annotation merging, section parsing, markdown rendering,
metadata preservation, and consistency between structured and rendered output.

Run from the worktree root:

```bash
/home/pwwang/github/pipen-annotate/.venv/bin/python/bin/python -m pytest \
  tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis settings: `max_examples=50`, `deadline=None`, `database=None`; tests are
deterministic, offline, order-independent. See `mapping.json` / `MAPPING.md` for mapping.
