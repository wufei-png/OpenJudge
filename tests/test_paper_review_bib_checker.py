"""Offline regression coverage for Paper Review BibTeX parsing."""

from cookbooks.paper_review.processors.bib_checker import BibChecker


def test_parse_brace_protected_title_and_numeric_year():
    bib = (
        "@article{example,title={Learning with {Transformers} for Vision},"
        "author={Doe, Jane and Smith, John},year=2025,doi={10.1234/example}}"
    )
    with BibChecker() as checker:
        (ref,) = checker.parse_bib_file(bib)

    assert ref.title == "Learning with {Transformers} for Vision"
    assert ref.authors == "Doe, Jane and Smith, John"
    assert ref.year == "2025"
    assert ref.doi == "10.1234/example"


def test_parse_multiple_entries_and_existing_field_forms():
    bib = r"""
    @inproceedings{first,
      booktitle = {Proceedings of {ML}},
      title = "A quoted title, with punctuation",
      author = "Jane Doe and John Smith",
      year = {2024},
      doi = "10.1234/first"
    }
    @article{second,
      month = jan,
      % The title retains its BibTeX case protection.
      title = {A {deeply {nested}} title},
      author = {Alice Example},
      year = "2023",
      journal = {arXiv: 2301.12345}
    }
    """
    with BibChecker() as checker:
        first, second = checker.parse_bib_file(bib)

    assert (first.key, first.title, first.authors, first.year, first.journal, first.doi) == (
        "first",
        "A quoted title, with punctuation",
        "Jane Doe and John Smith",
        "2024",
        "Proceedings of {ML}",
        "10.1234/first",
    )
    assert (second.key, second.title, second.authors, second.year, second.arxiv_id) == (
        "second",
        "A {deeply {nested}} title",
        "Alice Example",
        "2023",
        "2301.12345",
    )


def test_field_names_do_not_match_inside_other_fields():
    bib = "@article{key, subtitle={Wrong title}, note={year=1999}, title={Right title}, year=2025}"
    with BibChecker() as checker:
        (ref,) = checker.parse_bib_file(bib)

    assert ref.title == "Right title"
    assert ref.year == "2025"


def test_concatenated_and_hyphenated_fields_do_not_hide_later_fields():
    bib = '@article{key, custom-field = "prefix" # {suffix}, title = {Title}, year = 2025}'
    with BibChecker() as checker:
        (ref,) = checker.parse_bib_file(bib)

    assert ref.title == "Title"
    assert ref.year == "2025"
