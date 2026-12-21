import copy
import re

_INDEX = re.compile(r"0|[1-9][0-9]*")


class PatchError(ValueError):
    pass


def _parse_pointer(pointer) -> list[str]:
    if not isinstance(pointer, str):
        raise PatchError(f"pointer must be a string: {pointer!r}")
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise PatchError(f"pointer must start with '/': {pointer!r}")
    tokens = []
    for raw in pointer[1:].split("/"):
        if re.search(r"~(?![01])", raw):
            raise PatchError(f"invalid escape in {pointer!r}")
        tokens.append(raw.replace("~1", "/").replace("~0", "~"))
    return tokens


def _index(container: list, token: str, *, allow_end: bool) -> int:
    if allow_end and token == "-":
        return len(container)
    if not _INDEX.fullmatch(token):
        raise PatchError(f"invalid array index {token!r}")
    i = int(token)
    limit = len(container) if allow_end else len(container) - 1
    if i > limit:
        raise PatchError(f"index {i} out of range")
    return i


def _resolve(doc, tokens: list[str]):
    node = doc
    for token in tokens:
        if isinstance(node, dict):
            if token not in node:
                raise PatchError(f"path not found: {token!r}")
            node = node[token]
        elif isinstance(node, list):
            node = node[_index(node, token, allow_end=False)]
        else:
            raise PatchError(f"cannot traverse into {type(node).__name__}")
    return node


def _json_equal(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_json_equal(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def _add(doc, tokens, value):
    if not tokens:
        return value
    parent = _resolve(doc, tokens[:-1])
    last = tokens[-1]
    if isinstance(parent, dict):
        parent[last] = value
    elif isinstance(parent, list):
        parent.insert(_index(parent, last, allow_end=True), value)
    else:
        raise PatchError("parent is not a container")
    return doc


def _remove(doc, tokens):
    if not tokens:
        raise PatchError("cannot remove the whole document")
    parent = _resolve(doc, tokens[:-1])
    last = tokens[-1]
    if isinstance(parent, dict):
        if last not in parent:
            raise PatchError(f"path not found: {last!r}")
        return parent.pop(last)
    if isinstance(parent, list):
        return parent.pop(_index(parent, last, allow_end=False))
    raise PatchError("parent is not a container")


def _member(op: dict, name: str):
    if name not in op:
        raise PatchError(f"operation is missing '{name}'")
    return op[name]


def apply_patch(document, patch: list[dict]):
    if not isinstance(patch, list):
        raise PatchError("patch must be a list")
    doc = copy.deepcopy(document)
    for op in patch:
        if not isinstance(op, dict):
            raise PatchError("each operation must be an object")
        kind = _member(op, "op")
        path = _parse_pointer(_member(op, "path"))
        if kind == "add":
            doc = _add(doc, path, copy.deepcopy(_member(op, "value")))
        elif kind == "remove":
            _remove(doc, path)
        elif kind == "replace":
            value = copy.deepcopy(_member(op, "value"))
            if not path:
                doc = value
            else:
                _resolve(doc, path)  # must exist
                _remove(doc, path)
                doc = _add(doc, path, value)
        elif kind == "move":
            source = _parse_pointer(_member(op, "from"))
            if source == path:
                _resolve(doc, path)
                continue
            if path[: len(source)] == source:
                raise PatchError("cannot move a value into itself")
            value = _remove(doc, source)
            doc = _add(doc, path, value)
        elif kind == "copy":
            source = _parse_pointer(_member(op, "from"))
            doc = _add(doc, path, copy.deepcopy(_resolve(doc, source)))
        elif kind == "test":
            if not _json_equal(_resolve(doc, path), _member(op, "value")):
                raise PatchError(f"test failed at {op['path']!r}")
        else:
            raise PatchError(f"unknown op {kind!r}")
    return doc
