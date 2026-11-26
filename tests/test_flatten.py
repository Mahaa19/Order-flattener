import copy

from order_flattener.flatten import JsonValue, flatten_dict


def test_flat_dict_is_unchanged() -> None:
    assert flatten_dict({"a": 1, "b": "x"}) == {"a": 1, "b": "x"}


def test_nested_dicts_use_dotted_keys() -> None:
    assert flatten_dict({"a": {"b": {"c": 1}}}) == {"a.b.c": 1}


def test_lists_use_index_keys() -> None:
    assert flatten_dict({"a": [10, 20]}) == {"a.0": 10, "a.1": 20}


def test_list_of_dicts() -> None:
    data: dict[str, JsonValue] = {"items": [{"sku": "A1"}, {"sku": "B2"}]}
    assert flatten_dict(data) == {"items.0.sku": "A1", "items.1.sku": "B2"}


def test_custom_separator() -> None:
    assert flatten_dict({"a": {"b": 1}}, sep="_") == {"a_b": 1}


def test_empty_containers_are_kept_as_leaves() -> None:
    assert flatten_dict({"a": {}, "b": []}) == {"a": {}, "b": []}


def test_none_and_bool_are_leaves() -> None:
    assert flatten_dict({"a": None, "b": False}) == {"a": None, "b": False}


def test_input_is_not_modified() -> None:
    data: dict[str, JsonValue] = {"a": {"b": [1, {"c": 2}]}}
    before = copy.deepcopy(data)
    flatten_dict(data)
    assert data == before
