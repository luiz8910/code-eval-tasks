# Known-bad: unescapes ~0 before ~1 and uses Python == in `test` (True == 1).
import copy


class PatchError(ValueError):
    pass


def _tokens(p):
    if p == "":
        return []
    if not isinstance(p, str) or not p.startswith("/"):
        raise PatchError(p)
    return [t.replace("~0", "~").replace("~1", "/") for t in p[1:].split("/")]


def _get(doc, toks):
    for t in toks:
        try:
            doc = doc[t] if isinstance(doc, dict) else doc[int(t)]
        except (KeyError, IndexError, ValueError, TypeError):
            raise PatchError(t) from None
    return doc


def apply_patch(document, patch):
    if not isinstance(patch, list):
        raise PatchError
    doc = copy.deepcopy(document)
    for op in patch:
        if not isinstance(op, dict) or "op" not in op or "path" not in op:
            raise PatchError
        toks = _tokens(op["path"])
        kind = op["op"]
        try:
            if kind in ("add", "replace") and "value" not in op:
                raise PatchError
            if kind == "test":
                if _get(doc, toks) != op["value"]:
                    raise PatchError
                continue
            if kind in ("move", "copy"):
                src = _tokens(op["from"])
                val = copy.deepcopy(_get(doc, src))
                if kind == "move":
                    if toks == src:
                        continue
                    if toks[: len(src)] == src:
                        raise PatchError
                    parent = _get(doc, src[:-1])
                    del parent[src[-1] if isinstance(parent, dict) else int(src[-1])]
                kind, op = "add", {"value": val}
            if not toks:
                doc = copy.deepcopy(op["value"])
                continue
            parent = _get(doc, toks[:-1])
            last = toks[-1]
            if kind == "add":
                if isinstance(parent, dict):
                    parent[last] = copy.deepcopy(op["value"])
                else:
                    i = len(parent) if last == "-" else int(last)
                    if i > len(parent) or i < 0:
                        raise PatchError
                    parent.insert(i, copy.deepcopy(op["value"]))
            elif kind == "remove":
                del parent[last if isinstance(parent, dict) else int(last)]
            elif kind == "replace":
                key = last if isinstance(parent, dict) else int(last)
                if isinstance(parent, dict) and key not in parent:
                    raise PatchError
                parent[key] = copy.deepcopy(op["value"])
            else:
                raise PatchError(kind)
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            if isinstance(exc, PatchError):
                raise
            raise PatchError(str(exc)) from None
    return doc
