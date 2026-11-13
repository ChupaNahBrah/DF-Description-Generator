from sentence_generator.data.filters import (
    filter_categories_for_tag,
    subject_filter_by_subcategory_tag,
)
from sentence_generator.data.loader import GlobalState


def test_subcategory_filter_matches_any_required_tag(monkeypatch):
    test_subjects = {
        101: {"tags": ["organic"]},
        102: {"tags": ["shape"]},
        103: {"tags": ["organic", "shape"]},
        104: {"tags": ["pointy"]}
    }

    test_index = {
        "subcategories": {
            "test_subcategory": [101, 102, 103, 104]
        }
    }

    monkeypatch.setattr(GlobalState, "all_subjects", test_subjects)
    monkeypatch.setattr(GlobalState, "index", test_index)

    result = subject_filter_by_subcategory_tag(
        subcategory="test_subcategory",
        tag_filter=["organic", "shape"]
    )

    assert set(result) == {101, 102, 103}


def test_subcategory_filter_returns_all_without_restrictions(monkeypatch):
    test_subjects = {
        101: {"tags": ["organic"]},
        102: {"tags": ["shape"]},
        103: {"tags": ["organic", "shape"]},
        104: {"tags": ["pointy"]}
    }

    test_index = {
        "subcategories": {
            "test_subcategory": [101, 102, 103, 104]
        }
    }

    monkeypatch.setattr(GlobalState, "all_subjects", test_subjects)
    monkeypatch.setattr(GlobalState, "index", test_index)

    result = subject_filter_by_subcategory_tag(
        subcategory="test_subcategory",
        tag_filter=[]
    )

    assert set(result) == {101, 102, 103, 104}


def test_subcategory_filter_excluded_tag_overrides_required(monkeypatch):
    test_subjects = {
        101: {"tags": ["organic"]},
        102: {"tags": ["shape"]},
        103: {"tags": ["organic", "shape"]},
        104: {"tags": ["pointy"]}
    }

    test_index = {
        "subcategories": {
            "test_subcategory": [101, 102, 103, 104]
        }
    }

    monkeypatch.setattr(GlobalState, "all_subjects", test_subjects)
    monkeypatch.setattr(GlobalState, "index", test_index)

    result = subject_filter_by_subcategory_tag(
        subcategory="test_subcategory",
        tag_filter=["organic", "shape"],
        excluded_tags=["shape"]
    )

    assert set(result) == {101}


def test_category_filter_offers_valid_subcategories(monkeypatch):
    test_subjects = {
        101: {"tags": ["organic"], "subcategory": "eligible"},
        103: {"tags": ["organic", "shape"], "subcategory": "blocked"}
    }

    test_index = {
        "categories": {
            "test_category": {"eligible", "blocked"}
        },
        "tags": {
            "organic": {101: test_subjects[101], 103: test_subjects[103]},
            "shape": {103: test_subjects[103]}
        }
    }

    monkeypatch.setattr(GlobalState, "all_subjects", test_subjects)
    monkeypatch.setattr(GlobalState, "index", test_index)

    category_result = filter_categories_for_tag(
        tag_filter=["organic"],
        excluded_tags=["shape"]
    )

    assert category_result == {"test_category": {"eligible"}}