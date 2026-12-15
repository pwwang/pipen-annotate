from copy import deepcopy

from hypothesis import assume, given, settings, strategies as st
from diot import OrderedDiot

from pipen_annotate.annotate import (
    SECTION_TYPES,
    _update_annotation,
    annotate,
)
from pipen_annotate.sections import (
    ItemTerm,
    ItemTerms,
    SummaryParsed,
)

PROP = settings(max_examples=50, deadline=None, database=None)


# ------------------------------------------------------------------ 10a6f65e
class _SpecialOrderedDiot(OrderedDiot):
    pass


_KEYS = st.text(alphabet="abcxyz_", min_size=1, max_size=5)
_VALUES = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(),
    st.text(max_size=5),
    st.lists(st.integers(), max_size=3),
    st.dictionaries(_KEYS, st.integers(), max_size=2),
)


@PROP
@given(
    base_dict=st.dictionaries(_KEYS, _VALUES, max_size=4),
    other_dict=st.dictionaries(_KEYS, _VALUES, max_size=4),
)
def test_update_annotation_preserves_container_and_section_types(
    base_dict, other_dict
):
    base = OrderedDiot(base_dict, diot_nest=False)
    other = _SpecialOrderedDiot(other_dict, diot_nest=False)
    base_before = deepcopy(dict(base))
    other_before = deepcopy(dict(other))

    # With no base, the other annotation is returned as-is.
    assert _update_annotation(None, other) is other

    merged = _update_annotation(base, other)
    assert type(merged) is _SpecialOrderedDiot
    assert list(merged) == list(base) + [
        key for key in other if key not in base
    ]
    for key in other:
        assert merged[key] == other[key]
    for key in base:
        if key not in other:
            assert merged[key] == base[key]
    assert dict(base) == base_before
    assert dict(other) == other_before

    # Parsed section objects keep their concrete section classes.
    cls = type(
        "AnnotationTypes",
        (),
        {
            "__doc__": "Summary\n\nEnvs:\n    a: help\n",
            "envs": {"a": 1},
        },
    )
    annotated = annotate(cls)
    assert type(annotated["Summary"]) is SummaryParsed
    assert type(annotated["Envs"]) is ItemTerms
    assert type(annotated["Envs"]["a"]) is ItemTerm


# ------------------------------------------------------------------ b68f69b2
_LINE_ST = st.lists(
    st.text(alphabet="abcXYZ.,!?", min_size=1, max_size=5),
    min_size=1,
    max_size=3,
).map(" ".join)
_LINES_ST = st.lists(_LINE_ST, min_size=1, max_size=3)


@PROP
@given(
    token=st.text(alphabet="abcXYZ", min_size=1, max_size=5),
    base_lines=_LINES_ST,
    sub_lines=_LINES_ST,
)
def test_update_annotation_unregistered_sections(token, base_lines, sub_lines):
    section_name = f"Custom {token}"
    assume(section_name not in SECTION_TYPES)

    def make_doc(lines):
        body = "\n".join(f"    {line}" for line in lines)
        return f"Summary\n\n{section_name}:\n{body}\n"

    base_cls = type("BaseCls", (), {"__doc__": make_doc(base_lines)})
    sub_cls = type(
        "SubCls", (base_cls,), {"__doc__": make_doc(sub_lines)}
    )

    base_annotated = annotate(base_cls)
    assert list(base_annotated[section_name].lines) == base_lines

    annotated = annotate(sub_cls)
    # Unregistered section keys are replaced without KeyError.
    assert list(annotated[section_name].lines) == sub_lines


# ------------------------------------------------------------------ 898eb4b6
@st.composite
def _annotated_item_lines(draw):
    n = draw(st.integers(min_value=1, max_value=4))
    items = []
    for i in range(n):
        name = (
            draw(
                st.text(
                    alphabet="abcdefghijklmnopqrstuvwxyz_",
                    min_size=1,
                    max_size=4,
                )
            )
            + str(i)
        )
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
@given(items=_annotated_item_lines())
def test_bare_item_without_help_consumed(items):
    lines = []
    for name, attr, help_ in items:
        attr_str = ""
        if attr is not None:
            aname, aval = attr
            attr_str = (
                f" ({aname})" if aval is None else f" ({aname}={aval})"
            )
        line = f"{name}{attr_str}:"
        if help_ is not None:
            line += f" {help_}"
        lines.append(line)

    doc = "Summary\n\nItems:\n" + "".join(
        f"    {line}\n" for line in lines
    )
    cls = type("BareItems", (), {"__doc__": doc})
    annotated = annotate(cls)

    parsed = annotated["Items"]
    assert isinstance(parsed, ItemTerms)
    assert list(parsed) == [name for name, _, _ in items]
    for name, attr, help_ in items:
        term = parsed[name]
        assert term.help == (help_ or "")
        if attr is None:
            assert dict(term.attrs) == {}
        else:
            aname, aval = attr
            assert term.attrs[aname] == (True if aval is None else aval)


# ------------------------------------------------------------------ 9e95eeb6
@PROP
@given(
    first=st.sampled_from(list("abcXYZé")),
    tail=st.text(alphabet="abcXYZ 012.,!?_-", max_size=20),
)
def test_single_line_docstring_summary(first, tail):
    text = first + tail
    cls = type("OneLiner", (), {"__doc__": text})
    annotated = annotate(cls)
    assert annotated["Summary"].short == text.strip()
    assert annotated["Summary"].long == ""
