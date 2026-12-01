# Tests:
# reset clears all runtime data
# categories/subcategories/tags indexes populate
# descriptions load
# weights load
import json

from sentence_generator.data.loader import (
    RESOURCE_DIR,
    GlobalState,
    load_descriptions,
    load_subjects,
    load_weights,
    reset_runtime_state,
)


def test_loader_loads_runtime_data():
    reset_runtime_state()
    load_subjects()
    load_descriptions()
    load_weights()

    assert len(GlobalState.all_subjects) > 0
    assert len(GlobalState.index["categories"]) > 0
    assert len(GlobalState.index["subcategories"]) > 0
    assert len(GlobalState.index["tags"]) > 0
    assert len(GlobalState.index["x_descriptions"]) > 0
    assert len(GlobalState.index["xy_descriptions"]) > 0
    assert len(GlobalState.weights_data) > 0

def test_reset_runtime_state_clears_loaded_data():
    load_subjects()
    load_descriptions()
    load_weights()
    reset_runtime_state()

    assert GlobalState.all_subjects == {}
    assert len(GlobalState.index["categories"]) == 0
    assert len(GlobalState.index["subcategories"]) == 0
    assert len(GlobalState.index["tags"]) == 0
    assert len(GlobalState.index["x_descriptions"]) == 0
    assert len(GlobalState.index["xy_descriptions"]) == 0
    assert GlobalState.weights_data == {}

def test_all_categories_populate():
    reset_runtime_state()
    load_subjects()

    expected_categories = {"creatures", "plants", "items", "shapes"}
    loaded_categories = set()

    for category in GlobalState.index["categories"]:
        loaded_categories.add(category)
    assert loaded_categories == expected_categories


def test_all_subjects_load():
    reset_runtime_state()
    load_subjects()

    filenames = ("creatures.json", "plants.json", "objects.json", "shapes.json")
    expected_ids = set()

    for filename in filenames:
        path = RESOURCE_DIR / filename
        with path.open(encoding="utf-8") as file:
            records = json.load(file)

        for entry in records:
            expected_ids.add(entry["id"])

    loaded_ids = set(GlobalState.all_subjects.keys())
    assert loaded_ids == expected_ids


def test_subject_ids_are_unique():
    filenames = ("creatures.json", "plants.json", "objects.json", "shapes.json")
    collected_ids = []

    for filename in filenames:
        path = RESOURCE_DIR / filename
        with path.open(encoding="utf-8") as file:
            records = json.load(file)

        for entry in records:
            collected_ids.append(entry["id"])

    assert len(collected_ids) == len(set(collected_ids))


def test_subjects_index_under_subcategory():
    reset_runtime_state()
    load_subjects()

    for subject in GlobalState.all_subjects.values():
        subcategory = subject['subcategory']
        assert subject['id'] in GlobalState.index['subcategories'][subcategory]


def test_subjects_index_under_tags():
    reset_runtime_state()
    load_subjects()

    for subject in GlobalState.all_subjects.values():
        subject_tags = subject['tags']
        for tag in subject_tags:
            assert subject['id'] in GlobalState.index['tags'][tag]


def test_all_descriptions_load():
    reset_runtime_state()
    load_descriptions()
    filenames = ("x_descriptions.json", "xy_descriptions.json")

    seen_ids = []
    index_ids = set(GlobalState.index["x_descriptions"].keys()) | set(GlobalState.index["xy_descriptions"].keys())

    for filename in filenames:
        path = RESOURCE_DIR / filename
        with path.open(encoding="utf-8") as file:
            records = json.load(file)
        description_index = "x_descriptions" if filename == "x_descriptions.json" else "xy_descriptions"

        for description in records:
            desc_id = description["desc_id"]
            assert description == GlobalState.index[description_index][desc_id]

            seen_ids.append(desc_id)

    assert len(seen_ids) == len(GlobalState.index["x_descriptions"].keys()) + len(GlobalState.index["xy_descriptions"].keys())
    assert set(seen_ids) == index_ids