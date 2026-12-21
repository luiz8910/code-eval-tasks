# Known-bad: works on a shallow copy, so nested changes leak into the caller's document,
# and a failing patch leaves earlier operations applied.
import re


class PatchError(ValueError):
    pass


def _tokens(p):
    if not isinstance(p, str):
        raise PatchError
    if p == "":
        return []
    if not p.startswith("/") or re.search(r"~(?![01])", p):
        raise PatchError
    return [t.replace("~1", "/").replace("~0", "~") for t in p[1:].split("/")]


def _idx(lst, t, end):
    if end and t == "-":
        return len(lst)
    if not re.fullmatch(r"0|[1-9][0-9]*", t):
        raise PatchError
    i = int(t)
    if i > (len(lst) if end else len(lst) - 1):
        raise PatchError
    return i


def _get(doc, toks):
    for t in toks:
        if isinstance(doc, dict):
            if t not in doc:
                raise PatchError
            doc = doc[t]
        elif isinstance(doc, list):
            doc = doc[_idx(doc, t, False)]
        else:
            raise PatchError
    return doc


def _eq(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_eq, a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    return type(a) is type(b) and a == b


def _put(doc, toks, val):
    if not toks:
        return val
    parent = _get(doc, toks[:-1])
    if isinstance(parent, dict):
        parent[toks[-1]] = val
    elif isinstance(parent, list):
        parent.insert(_idx(parent, toks[-1], True), val)
    else:
        raise PatchError
    return doc


def _pop(doc, toks):
    if not toks:
        raise PatchError
    parent = _get(doc, toks[:-1])
    if isinstance(parent, dict):
        if toks[-1] not in parent:
            raise PatchError
        return parent.pop(toks[-1])
    if isinstance(parent, list):
        return parent.pop(_idx(parent, toks[-1], False))
    raise PatchError


def apply_patch(document, patch):
    if not isinstance(patch, list):
        raise PatchError
    doc = dict(document) if isinstance(document, dict) else list(document)
    for op in patch:
        if not isinstance(op, dict) or "op" not in op or "path" not in op:
            raise PatchError
        k, toks = op["op"], _tokens(op["path"])
        if k in ("add", "replace", "test") and "value" not in op:
            raise PatchError
        if k in ("move", "copy") and "from" not in op:
            raise PatchError
        if k == "add":
            doc = _put(doc, toks, op["value"])
        elif k == "remove":
            _pop(doc, toks)
        elif k == "replace":
            _get(doc, toks)
            if toks:
                _pop(doc, toks)
            doc = _put(doc, toks, op["value"])
        elif k == "move":
            src = _tokens(op["from"])
            if src == toks:
                continue
            if toks[: len(src)] == src:
                raise PatchError
            doc = _put(doc, toks, _pop(doc, src))
        elif k == "copy":
            import copy
            doc = _put(doc, toks, copy.deepcopy(_get(doc, _tokens(op["from"]))))
        elif k == "test":
            if not _eq(_get(doc, toks), op["value"]):
                raise PatchError
        else:
            raise PatchError
    return doc
