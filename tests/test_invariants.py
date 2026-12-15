import pytest
from pipen import Proc
from pipen_annotate import annotate


def test_annotate_idempotent():
    class P(Proc):
        """Short summary."""
        input = "a:var"

    a1 = annotate(P)
    a2 = annotate(P)
    assert a1 == a2


def test_annotate_default_sections():
    class P(Proc):
        """Only summary."""
        input = "a:var"

    a = annotate(P)
    for key in ("Summary", "Input", "Output", "Envs"):
        assert key in a


@pytest.mark.xfail(strict=True, reason=(
    "_update_terms calls _update_terms(base[key].terms, value.terms) without "
    "assigning the returned mapping (sections.py:426), so nested terms "
    "declared only in a subclass are dropped."
))
def test_nested_terms_merge_from_subclass():
    class BaseP(Proc):
        """Base.

        Args:
            foo: Foo.
              Options:
                - x: X in base
        """

    class SubP(BaseP):
        """Sub.

        Args:
            foo: Foo.
              Options:
                - y: Y in sub
        """

    asub = annotate(SubP)
    assert "y" in asub.Args["foo"].terms


@pytest.mark.xfail(strict=True, reason=(
    "annotate() memoizes the result in cls.__meta__ on first call; later "
    "docstring rewrites such as annotate.format_doc() are not reflected."
))
def test_annotate_reflects_updated_docstring():
    class P(Proc):
        """Hi {{x}}."""
        input = "a:var"

    annotate(P)
    annotate.format_doc(P, vars={"x": "there"})
    second = annotate(P)
    assert second.Summary.short == "Hi there."
