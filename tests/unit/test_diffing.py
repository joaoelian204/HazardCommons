from hazardcommons_core.application.diffing import FieldChange, changed_fields, diff_row_sets

IGNORED = frozenset({"retrieved_at"})


def test_changed_fields_ignores_metadata_and_detects_null_transitions() -> None:
    before = {"magnitude": 4.6, "depth": None, "retrieved_at": 1}
    after = {"magnitude": 4.8, "depth": 10.0, "retrieved_at": 2}
    assert changed_fields(before, after, IGNORED) == (
        FieldChange("depth", None, 10.0),
        FieldChange("magnitude", 4.6, 4.8),
    )


def test_zero_and_null_are_different_values() -> None:
    assert changed_fields({"deaths": None}, {"deaths": 0}, IGNORED) == (FieldChange("deaths", None, 0),)


def test_row_set_diff_classifies_added_removed_and_modified() -> None:
    diff = diff_row_sets(
        [{"id": "a", "v": 1}, {"id": "b", "v": 1}, {"id": "c", "v": 1}],
        [{"id": "b", "v": 2}, {"id": "c", "v": 1}, {"id": "d", "v": 1}],
        key="id",
        ignored_fields=IGNORED,
    )
    assert diff.added == ("d",)
    assert diff.removed == ("a",)
    assert [(record.key, record.changes) for record in diff.modified] == [("b", (FieldChange("v", 1, 2),))]
