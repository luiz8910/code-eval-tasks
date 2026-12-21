import copy

import pytest

from solution import PatchError, apply_patch

BASE = {"name": "widget", "tags": ["a", "b"], "meta": {"owner": "ops", "count": 1}}


def patched(patch, doc=None):
    doc = copy.deepcopy(BASE) if doc is None else doc
    return apply_patch(doc, patch)


# --- RFC 6902 appendix A examples (abridged) ------------------------------

def test_add_object_member():
    assert apply_patch({"foo": "bar"}, [{"op": "add", "path": "/baz", "value": "qux"}]) == {"foo": "bar", "baz": "qux"}


def test_add_array_element():
    assert apply_patch({"foo": ["bar", "baz"]}, [{"op": "add", "path": "/foo/1", "value": "qux"}]) == {"foo": ["bar", "qux", "baz"]}


def test_remove_array_element():
    assert apply_patch({"foo": ["bar", "qux", "baz"]}, [{"op": "remove", "path": "/foo/1"}]) == {"foo": ["bar", "baz"]}


def test_move_array_element():
    doc = {"foo": ["all", "grass", "cows", "eat"]}
    assert apply_patch(doc, [{"op": "move", "from": "/foo/1", "path": "/foo/3"}]) == {"foo": ["all", "cows", "eat", "grass"]}


def test_add_nested_member_object():
    out = apply_patch({"foo": "bar"}, [{"op": "add", "path": "/child", "value": {"grandchild": {}}}])
    assert out == {"foo": "bar", "child": {"grandchild": {}}}


def test_append_with_dash_and_index_equal_to_length():
    assert patched([{"op": "add", "path": "/tags/-", "value": "c"}])["tags"] == ["a", "b", "c"]
    assert patched([{"op": "add", "path": "/tags/2", "value": "c"}])["tags"] == ["a", "b", "c"]


def test_add_replaces_existing_member():
    assert patched([{"op": "add", "path": "/name", "value": "gadget"}])["name"] == "gadget"


def test_replace_and_whole_document():
    assert patched([{"op": "replace", "path": "/meta/count", "value": 2}])["meta"]["count"] == 2
    assert patched([{"op": "replace", "path": "", "value": [1, 2]}]) == [1, 2]


def test_copy_is_deep():
    out = patched([{"op": "copy", "from": "/meta", "path": "/meta2"},
                   {"op": "replace", "path": "/meta2/owner", "value": "dev"}])
    assert out["meta"]["owner"] == "ops" and out["meta2"]["owner"] == "dev"


def test_move_to_same_path_is_noop():
    assert patched([{"op": "move", "from": "/name", "path": "/name"}]) == BASE


# --- JSON Pointer escaping ----------------------------------------------

def test_pointer_escapes():
    doc = {"a/b": 1, "m~n": 2, "~1": 3}
    assert apply_patch(doc, [{"op": "test", "path": "/a~1b", "value": 1}]) == doc
    assert apply_patch(doc, [{"op": "test", "path": "/m~0n", "value": 2}]) == doc
    assert apply_patch(doc, [{"op": "replace", "path": "/~01", "value": 30}])["~1"] == 30


@pytest.mark.parametrize("path", ["name", "/m~2n", "/bad~", "/tags/01", "/tags/-1", "/tags/1.0"])
def test_invalid_pointers(path):
    with pytest.raises(PatchError):
        patched([{"op": "replace", "path": path, "value": 0}])


def test_empty_string_key():
    assert apply_patch({"": 1}, [{"op": "replace", "path": "/", "value": 2}]) == {"": 2}


# --- test op equality --------------------------------------------------

@pytest.mark.parametrize(
    "actual, expected, ok",
    [
        (1, 1.0, True),
        (True, 1, False),
        (0, False, False),
        ({"a": 1, "b": [1, 2]}, {"b": [1, 2], "a": 1}, True),
        ([1, 2], [2, 1], False),
        ([True], [1], False),
        (None, None, True),
        ("1", 1, False),
    ],
)
def test_test_operation_json_equality(actual, expected, ok):
    patch = [{"op": "test", "path": "/v", "value": expected}]
    if ok:
        assert apply_patch({"v": actual}, patch) == {"v": actual}
    else:
        with pytest.raises(PatchError):
            apply_patch({"v": actual}, patch)


# --- errors, immutability and atomicity --------------------------------

@pytest.mark.parametrize(
    "patch",
    [
        [{"op": "remove", "path": "/missing"}],
        [{"op": "replace", "path": "/missing", "value": 1}],
        [{"op": "add", "path": "/missing/child", "value": 1}],
        [{"op": "add", "path": "/tags/3", "value": "x"}],
        [{"op": "remove", "path": "/tags/2"}],
        [{"op": "replace", "path": "/tags/-", "value": "x"}],
        [{"op": "move", "from": "/meta", "path": "/meta/inner"}],
        [{"op": "copy", "from": "/nope", "path": "/x"}],
        [{"op": "add", "path": "/name/x", "value": 1}],
        [{"op": "jump", "path": "/name"}],
        [{"op": "add", "path": "/x"}],
        [{"path": "/x", "value": 1}],
        [{"op": "move", "path": "/x"}],
        ["not-an-object"],
    ],
)
def test_invalid_operations_raise_patch_error(patch):
    with pytest.raises(PatchError):
        patched(patch)


def test_patch_must_be_a_list():
    with pytest.raises(PatchError):
        apply_patch({}, {"op": "add", "path": "/a", "value": 1})


def test_patch_error_is_value_error():
    assert issubclass(PatchError, ValueError)


def test_input_is_never_mutated():
    doc = copy.deepcopy(BASE)
    apply_patch(doc, [
        {"op": "add", "path": "/tags/-", "value": "z"},
        {"op": "replace", "path": "/meta/owner", "value": "dev"},
        {"op": "remove", "path": "/name"},
    ])
    assert doc == BASE


def test_failed_patch_is_atomic():
    doc = copy.deepcopy(BASE)
    with pytest.raises(PatchError):
        apply_patch(doc, [
            {"op": "replace", "path": "/meta/owner", "value": "dev"},
            {"op": "test", "path": "/name", "value": "something else"},
        ])
    assert doc == BASE


def test_added_value_is_not_aliased():
    value = {"k": [1]}
    out = apply_patch({}, [{"op": "add", "path": "/v", "value": value}])
    out["v"]["k"].append(2)
    assert value == {"k": [1]}
