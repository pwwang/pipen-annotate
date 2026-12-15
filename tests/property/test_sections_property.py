import re

from hypothesis import given, settings, strategies as st

from pipen_annotate.annotate import SECTION_TYPES, annotate
from pipen_annotate.sections import (
    ItemTerms,
    SectionEnvs,
    SectionInput,
    SectionItems,
    SectionOutput,
    SectionSummary,
    SectionText,
)
from pipen_annotate.utils import FORMAT_INDENT

PROP = settings(max_examples=50, deadline=None, database=None)


def _md_sentence(line):
    if line and line[-1] in (".", "?", ":", "!"):
        return line + "<br />"
    return line


# ------------------------------------------------------------------ 87b7fb28
@st.composite
def _output_template_cases(draw):
    n_items = draw(st.integers(min_value=1, max_value=3))
    entries = []
    for i in range(n_items):
        # The first entry always has multiple template blocks in one item.
        min_blocks = 2 if i == 0 else 1
        n_blocks = draw(st.integers(min_value=min_blocks, max_value=4))
        blocks = []
        for _ in range(n_blocks):
            var = draw(
                st.text(
                    alphabet="abcdefghijklmnopqrstuvwxyz",
                    min_size=1,
                    max_size=4,
                )
            )
            blocks.append("{{" + var + "}}")
        literal_parts = draw(
            st.lists(
                st.text(alphabet="XYZ_", min_size=1, max_size=4),
                min_size=0,
                max_size=2,
            )
        )
        parts = literal_parts[: len(blocks)]
        while len(parts) < len(blocks) - 1:
            parts.append("P")
        typ = draw(
            st.sampled_from(["var", "file", "dir", "files", "dirs"])
        )
        suffix = ""
        for b in blocks:
            suffix += b
        for p in parts:
            suffix += p
        if not suffix:
            suffix = "s"
        entries.append(
            {
                "name": f"out{i}",
                "type": typ,
                "suffix": suffix,
                "entry": f"out{i}:{typ}:{suffix}",
            }
        )
    output = ", ".join(e["entry"] for e in entries)
    return output, entries


@PROP
@given(case=_output_template_cases())
def test_output_template_blocks_all_restored(case):
    output, entries = case
    cls = type("TemplateOutput", (), {"output": output})
    section = SectionOutput(cls, "Output")
    for entry in entries:
        section.consume(f"{entry['name']}: help {entry['name']}")
    parsed = section.parse()

    assert list(parsed) == [e["name"] for e in entries]
    for entry in entries:
        term = parsed[entry["name"]]
        assert term.help == f"help {entry['name']}"
        assert term.attrs["otype"] == entry["type"]
        # All template blocks in an item must be restored, not just the last.
        assert term.attrs["default"] == entry["suffix"]
    # Parsing is deterministic / idempotent.
    assert section.parse() == parsed


# ------------------------------------------------------------------ 4ca2fa6d
def _markdown_for_default(value):
    cls = type("EnvDefault", (), {"envs": {"x": value}})
    section = SectionEnvs(cls, "Envs")
    section.consume("x: help")
    parsed = section.parse()
    return parsed["x"].to_markdown()


@PROP
@given(
    value=st.one_of(
        st.just(""),
        st.none(),
        st.text(alphabet="abcXYZ012 !_-é", min_size=1, max_size=10),
    )
)
def test_empty_string_default_markdown(value):
    # Boundary is always checked too.
    assert '*Default: `""`*.' in _markdown_for_default("")
    assert "*Default: ``*." not in _markdown_for_default("")

    md = _markdown_for_default(value)
    if value is None:
        assert "*Default:" not in md
    elif value == "":
        assert '*Default: `""`*.' in md
        assert "*Default: ``*." not in md
    else:
        assert f"*Default: `{value}`*." in md


# ------------------------------------------------------------------ b157ce7d
@PROP
@given(
    lines=st.lists(
        st.text(alphabet="abc XYZ.,!?:;", min_size=1, max_size=12),
        max_size=4,
    )
)
def test_text_parsed_to_markdown_accepts_show_hidden(lines):
    section = SectionText(None, "Text")
    for line in lines:
        section.consume(line)
    parsed = section.parse()
    base = parsed.to_markdown()
    assert parsed.to_markdown() == base
    assert parsed.to_markdown(show_hidden=True) == base
    assert parsed.to_markdown(show_hidden=False) == base
    assert parsed.to_markdown(True) == base
    assert parsed.to_markdown(False) == base


# ---------------------------------------------------------- 22772ede, 2220079f
@st.composite
def _item_trees(draw):
    levels = draw(st.integers(min_value=3, max_value=4))

    def build(level):
        count = draw(st.integers(min_value=1, max_value=2))
        nodes = []
        for i in range(count):
            base_name = draw(
                st.text(
                    alphabet="abcdefghijklmnopqrstuvwxyz",
                    min_size=1,
                    max_size=3,
                )
            )
            name = f"{base_name}{i}"
            words = draw(
                st.lists(
                    st.text(
                        alphabet="abcXYZ.,!?",
                        min_size=1,
                        max_size=5,
                    ),
                    min_size=1,
                    max_size=3,
                )
            )
            help_ = " ".join(words)
            children = build(level + 1) if level < levels - 1 else []
            nodes.append((name, help_, children))
        return nodes

    return build(0)


def _render_item_tree(nodes, depth, doc_lines, expected_lines):
    for name, help_, children in nodes:
        marker = "" if depth == 0 else "- "
        doc_lines.append(
            f"{FORMAT_INDENT * depth}{marker}{name}: {help_}"
        )
        expected_lines.append(
            f"{FORMAT_INDENT * depth}- `{name}`:"
        )
        expected_lines.append(
            f"{FORMAT_INDENT * (depth + 1)}{_md_sentence(help_)}"
        )
        _render_item_tree(children, depth + 1, doc_lines, expected_lines)


@PROP
@given(tree=_item_trees())
def test_item_terms_markdown_indent(tree):
    doc_lines = []
    expected_lines = []
    _render_item_tree(tree, 0, doc_lines, expected_lines)

    section = SectionItems(None, "Items")
    for line in doc_lines:
        section.consume(line)
    parsed = section.parse()

    expected = "\n".join(expected_lines)
    assert parsed.to_markdown() == expected

    # A non-root ItemTerms is always indented by exactly one FORMAT_INDENT,
    # independent of its level metadata.
    assert parsed._get_meta("level") == 0
    parsed._set_meta("level", 1)
    md1 = parsed.to_markdown()
    parsed._set_meta("level", 7)
    md7 = parsed.to_markdown()
    parsed._set_meta("level", 0)
    assert md1 == md7
    assert md1 == "\n".join(
        FORMAT_INDENT + line for line in expected.splitlines()
    )


# ------------------------------------------------------------------ 328e18b3
@st.composite
def _term_merge_case(draw):
    root_name = draw(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz_", min_size=1, max_size=5)
    )
    child_name = draw(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz_", min_size=1, max_size=5)
    )
    suffix1 = draw(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=3)
    )
    suffix2 = draw(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=3)
    )

    def words():
        return " ".join(
            draw(
                st.lists(
                    st.text(alphabet="abcXYZ", min_size=1, max_size=4),
                    min_size=1,
                    max_size=2,
                )
            )
        )

    root_base_help, root_other_help = words(), words()
    child_base_help, child_other_help = words(), words()
    base_lines = [
        f"{root_name} (b_{suffix1}=0): {root_base_help}",
        f"    - {child_name} (bc_{suffix1}=1): {child_base_help}",
    ]
    other_lines = [
        f"{root_name} (o_{suffix2}=9): {root_other_help}",
        f"    - {child_name} (oc_{suffix2}=2): {child_other_help}",
    ]
    return {
        "root_name": root_name,
        "child_name": child_name,
        "base_lines": base_lines,
        "other_lines": other_lines,
        "root_base_attr": f"b_{suffix1}",
        "root_other_attr": f"o_{suffix2}",
        "child_base_attr": f"bc_{suffix1}",
        "root_other_help": root_other_help,
        "child_base_help": child_base_help,
    }


@PROP
@given(case=_term_merge_case())
def test_term_merge_preserves_base_nested_info(case):
    base_section = SectionItems(None, "Items")
    for line in case["base_lines"]:
        base_section.consume(line)
    base = base_section.parse()

    other_section = SectionItems(None, "Items")
    for line in case["other_lines"]:
        other_section.consume(line)
    other = other_section.parse()

    merged = SectionItems.update_parsed(base, other)
    root = merged[case["root_name"]]
    assert root.help == case["root_other_help"]
    assert root.attrs[case["root_base_attr"]] == "0"
    assert root.attrs[case["root_other_attr"]] == "9"

    child = root.terms[case["child_name"]]
    # Base-only nested attributes/help must not be silently lost.
    assert child.attrs[case["child_base_attr"]] == "1"
    assert child.help == case["child_base_help"]


# ------------------------------------------------------------------ 9ae269e9
@PROP
@given(
    lines=st.lists(
        st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=8),
        max_size=3,
    )
)
def test_output_falsy_returns_empty(lines):
    for falsy_output in (None, "", [], (), {}):
        cls = type("FalsyOutput", (), {"output": falsy_output})
        section = SectionOutput(cls, "Output")
        for line in lines:
            section.consume(line)
        parsed = section.parse()
        assert parsed == {}
        assert isinstance(parsed, ItemTerms)
        assert parsed._get_meta("name") == "Output"


# ------------------------------------------------------------------ 05a638a7
@st.composite
def _annotated_items(draw):
    n = draw(st.integers(min_value=1, max_value=4))
    items = []
    for i in range(n):
        name = f"{draw(st.text(alphabet='abcxyzé', min_size=1, max_size=4))}{i}"
        words = draw(
            st.lists(
                st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=5),
                min_size=1,
                max_size=3,
            )
        )
        help_ = " ".join(words)
        attr = draw(
            st.one_of(
                st.none(),
                st.just(("flag", None)),
                st.tuples(
                    st.text(alphabet="abcxyz", min_size=1, max_size=3),
                    st.text(alphabet="abcxyz", min_size=1, max_size=3),
                ),
            )
        )
        items.append({"name": name, "help": help_, "attr": attr})
    return items


@PROP
@given(items=_annotated_items())
def test_envs_none_equivalent_to_empty(items):
    lines = []
    for item in items:
        if item["attr"] is None:
            lines.append(f"{item['name']}: {item['help']}")
        else:
            aname, aval = item["attr"]
            if aval is None:
                lines.append(f"{item['name']} ({aname}): {item['help']}")
            else:
                lines.append(
                    f"{item['name']} ({aname}={aval}): {item['help']}"
                )

    class ClsNone:
        envs = None

    class ClsEmpty:
        envs = {}

    sec_none = SectionEnvs(ClsNone, "Envs")
    sec_empty = SectionEnvs(ClsEmpty, "Envs")
    for line in lines:
        sec_none.consume(line)
        sec_empty.consume(line)
    parsed_none = sec_none.parse()
    parsed_empty = sec_empty.parse()

    assert str(parsed_none) == str(parsed_empty)
    assert parsed_none.to_markdown() == parsed_empty.to_markdown()
    assert list(parsed_none) == [i["name"] for i in items]
    for item in items:
        term = parsed_none[item["name"]]
        assert term.help == item["help"]
        assert "default" not in term.attrs


# ------------------------------------------------------------------ 4f7549f8
@st.composite
def _no_help_item_cases(draw):
    n = draw(st.integers(min_value=1, max_value=4))
    items = []
    for i in range(n):
        name = f"{draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz', min_size=1, max_size=4))}{i}"
        attr = draw(
            st.one_of(
                st.none(),
                st.just(("flag", None)),
                st.tuples(
                    st.text(alphabet="abcxyz", min_size=1, max_size=3),
                    st.text(alphabet="abcxyz", min_size=1, max_size=3),
                ),
            )
        )
        if i == 0:
            help_ = None
        else:
            help_ = draw(
                st.one_of(
                    st.none(),
                    st.lists(
                        st.text(alphabet="abcXYZ", min_size=1, max_size=4),
                        min_size=1,
                        max_size=2,
                    ).map(" ".join),
                )
            )
        items.append((name, attr, help_))
    return items


@PROP
@given(items=_no_help_item_cases())
def test_item_without_help_parses_with_empty_help(items):
    lines = []
    for name, attr, help_ in items:
        attr_str = ""
        if attr is not None:
            aname, aval = attr
            attr_str = f" ({aname})" if aval is None else f" ({aname}={aval})"
        line = f"{name}{attr_str}:"
        if help_ is not None:
            line += f" {help_}"
        lines.append(line)

    section = SectionItems(None, "Items")
    for line in lines:
        section.consume(line)
    parsed = section.parse()

    assert list(parsed) == [name for name, _, _ in items]
    for name, attr, help_ in items:
        term = parsed[name]
        assert term.help == (help_ or "")
        if attr is None:
            assert dict(term.attrs) == {}
        else:
            aname, aval = attr
            assert term.attrs[aname] == (True if aval is None else aval)


# ------------------------------------------------------------------ 167f1018
@st.composite
def _input_cases(draw):
    n = draw(st.integers(min_value=1, max_value=4))
    pairs = []
    for i in range(n):
        key = f"k{i}_{draw(st.text(alphabet='abcxyz', min_size=1, max_size=3))}"
        if i == 0:
            # Guarantee a non-files/dirs type on the first item.
            itype = draw(st.sampled_from(["var", "file", "dir", "custom"]))
        else:
            itype = draw(
                st.one_of(
                    st.none(),
                    st.sampled_from(
                        ["var", "file", "dir", "files", "dirs", "custom"]
                    ),
                )
            )
        pairs.append((key, itype))
    container = draw(st.sampled_from(["str", "list", "tuple"]))
    return pairs, container


@PROP
@given(case=_input_cases())
def test_input_actions_depend_on_type(case):
    from pipen.defaults import ProcInputType

    pairs, container = case
    specs = [
        key if itype is None else f"{key}:{itype}" for key, itype in pairs
    ]
    if container == "str":
        input_value = ", ".join(specs)
    elif container == "list":
        input_value = list(specs)
    else:
        input_value = tuple(specs)
    cls = type("InputProc", (), {"input": input_value})

    section = SectionInput(cls, "Input")
    for i, (key, _) in enumerate(pairs):
        if i % 2 == 0:
            section.consume(f"{key}: help {i}")
    parsed = section.parse()

    consumed = [k for i, (k, _) in enumerate(pairs) if i % 2 == 0]
    missing = [k for i, (k, _) in enumerate(pairs) if i % 2 != 0]
    assert list(parsed) == consumed + missing
    for i, (key, itype) in enumerate(pairs):
        term = parsed[key]
        expected_type = ProcInputType.VAR if itype is None else itype
        assert term.attrs["itype"] == expected_type
        expected_action = (
            "append"
            if expected_type in (ProcInputType.FILES, ProcInputType.DIRS)
            else "extend"
        )
        assert term.attrs["action"] == expected_action
        assert term.attrs["nargs"] == "+"
        assert term.help == (f"help {i}" if i % 2 == 0 else "")


# ------------------------------------------------------------------ 63a8ff7f
@PROP
@given(
    indented=st.booleans(),
    short_lines=st.lists(
        st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=8),
        min_size=2,
        max_size=4,
    ),
    long_lines=st.lists(
        st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=8),
        min_size=0,
        max_size=3,
    ),
)
def test_summary_multiline_short(indented, short_lines, long_lines):
    if indented:
        lines = ["    " + line for line in short_lines]
    else:
        lines = [short_lines[0]] + [
            "    " + line for line in short_lines[1:]
        ]
    if long_lines:
        lines.append("")
        lines.extend("    " + line for line in long_lines)

    section = SectionSummary(None, "Summary")
    for line in lines:
        section.consume(line)
    parsed = section.parse()
    assert parsed.short == " ".join(short_lines)
    assert parsed.long == "\n".join(long_lines)
    assert section.parse() == parsed


# ------------------------------------------------------------------ 981c089c
@PROP
@given(
    name=st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=5),
    help_=st.lists(
        st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=5),
        min_size=1,
        max_size=3,
    ).map(" ".join),
)
def test_items_section_registered(name, help_):
    assert SECTION_TYPES["Items"] is SectionItems
    assert "Iterms" not in SECTION_TYPES

    doc = f"Summary\n\nItems:\n    {name}: {help_}\n"
    cls = type("ItemsClass", (), {"__doc__": doc})
    annotated = annotate(cls)
    assert isinstance(annotated["Items"], ItemTerms)
    assert annotated["Items"][name]["help"] == help_
