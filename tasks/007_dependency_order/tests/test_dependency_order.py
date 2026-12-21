import pytest

from solution import CycleError, build_order


def assert_valid_order(deps, order):
    pos = {p: i for i, p in enumerate(order)}
    nodes = set(deps) | {d for ds in deps.values() for d in ds}
    assert set(order) == nodes and len(order) == len(nodes)
    for pkg, needs in deps.items():
        for d in needs:
            assert pos[d] < pos[pkg], f"{d} must come before {pkg}"


def assert_real_cycle(deps, cycle):
    assert len(cycle) >= 2 and cycle[0] == cycle[-1]
    assert len(set(cycle[:-1])) == len(cycle) - 1, "cycle must not repeat nodes"
    for a, b in zip(cycle, cycle[1:]):
        assert b in deps.get(a, []), f"{a} does not depend on {b}"


def test_simple_chain():
    assert build_order({"app": ["lib"], "lib": ["core"], "core": []}) == ["core", "lib", "app"]


def test_leaf_only_packages_are_included():
    assert build_order({"app": ["requests", "attrs"]}) == ["attrs", "requests", "app"]


def test_alphabetical_tie_break_is_applied_at_every_step():
    deps = {"b": [], "a": ["c"], "c": [], "d": ["b"]}
    # ready: b, c -> b ; then c, d -> c ; then a, d -> a ; then d
    assert build_order(deps) == ["b", "c", "a", "d"]


def test_diamond():
    deps = {"app": ["left", "right"], "left": ["base"], "right": ["base"], "base": []}
    assert build_order(deps) == ["base", "left", "right", "app"]


def test_duplicates_are_harmless():
    assert build_order({"a": ["b", "b", "b"]}) == ["b", "a"]


def test_empty_input():
    assert build_order({}) == []


def test_independent_packages_sorted():
    assert build_order({"zeta": [], "alpha": [], "mid": []}) == ["alpha", "mid", "zeta"]


def test_order_is_independent_of_dict_insertion_order():
    a = {"x": ["m"], "y": ["m"], "m": [], "n": []}
    b = dict(reversed(list(a.items())))
    assert build_order(a) == build_order(b) == ["m", "n", "x", "y"]


def test_self_dependency_is_a_cycle():
    deps = {"a": ["a"]}
    with pytest.raises(CycleError) as info:
        build_order(deps)
    assert info.value.cycle == ["a", "a"]


def test_cycle_path_is_real():
    deps = {"a": ["b"], "b": ["c"], "c": ["a"], "d": ["a"], "e": []}
    with pytest.raises(CycleError) as info:
        build_order(deps)
    assert_real_cycle(deps, info.value.cycle)
    assert set(info.value.cycle) == {"a", "b", "c"}


def test_cycle_reported_even_when_hanging_off_a_valid_part():
    deps = {"root": ["x"], "x": ["y"], "y": ["z"], "z": ["y"], "ok": []}
    with pytest.raises(CycleError) as info:
        build_order(deps)
    assert_real_cycle(deps, info.value.cycle)
    assert set(info.value.cycle) == {"y", "z"}


def test_cycle_error_is_a_value_error():
    with pytest.raises(ValueError):
        build_order({"a": ["b"], "b": ["a"]})


def test_large_chain_no_recursion_limit():
    n = 50_000
    deps = {f"p{i:05d}": [f"p{i - 1:05d}"] for i in range(1, n)}
    order = build_order(deps)
    assert order[0] == "p00000" and order[-1] == f"p{n - 1:05d}"
    assert len(order) == n


def test_wide_graph_valid_order():
    deps = {f"svc{i}": [f"lib{i % 7}", "core"] for i in range(200)}
    deps.update({f"lib{i}": ["core"] for i in range(7)})
    order = build_order(deps)
    assert_valid_order(deps, order)
    assert order[0] == "core"
