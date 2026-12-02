"""The Gallery Info shows the five info fields with their labels (D-0937, D-0990), headless.

`source_url` is shown under the word "Method source" (D-0990), `contact` under "Contact"; name, description and date keep
the words HOME's panel gives them. Both are links when the value is a web address.
Run: PYTHONPATH=. ./.venv/bin/python -m pytest app/tests/test_gallery_info_labels.py -q
"""
import re

from app.modules.info_view import GALLERY_INFO_LABELS, GALLERY_INFO_LINK_KEYS, info_view_ui

INFO = {"ui_label": "Dumbbell", "description": "Two states.", "contact": "https://example.org/issues",
        "submission_date": "2026-05-03", "source_url": "https://example.org/method"}


def _html(info=INFO) -> str:
    return str(info_view_ui(info, empty_text="none", link_keys=GALLERY_INFO_LINK_KEYS, labels=GALLERY_INFO_LABELS))


def _label_texts(html: str) -> list:
    return re.findall(r'<small class="text-muted">([^<]*)</small>', html)


def test_the_five_fields_show_with_their_labels():
    assert _label_texts(_html()) == ["ui_label", "description", "Contact", "submission_date", "Method source"]


def test_the_source_label_is_exactly_method_source_and_the_raw_key_is_not_shown():
    labels = _label_texts(_html())
    assert "Method source" in labels and "source_url" not in labels


def test_contact_and_method_source_are_links():
    html = _html()
    assert 'href="https://example.org/issues"' in html and 'href="https://example.org/method"' in html


def test_a_value_that_is_not_a_web_address_is_not_a_link():
    html = _html({**INFO, "source_url": "see the paper"})
    assert "href=\"see the paper\"" not in html and ": see the paper" in html
