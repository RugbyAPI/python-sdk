"""Every endpoint in the API's own specification can be reached, with every parameter it takes and none it does not."""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path
from typing import Any, Iterator

import pytest

import rugbyapi

SPEC = {(e["method"], e["path"]): e for e in json.loads((Path(__file__).parent / "endpoints.json").read_text(encoding="utf-8"))}
RESOURCES = ("matches", "competitions", "seasons", "teams", "players", "referees", "stats", "analytics", "archive",
             "account")


def methods(client: Any) -> Iterator[tuple[str, Any]]:
    for r in RESOURCES:
        for name, fn in inspect.getmembers(getattr(client, r), inspect.ismethod):
            if not name.startswith("_"):
                yield f"{r}.{name}", fn


NAMES = [n for n, _ in methods(rugbyapi.Client("k"))]


@pytest.mark.parametrize("name", NAMES)
def test_a_method_sends_what_its_endpoint_takes(rugby, q, name):
    fn = dict(methods(rugby))[name]
    doc = re.match(r"``(GET) (/v1/[^`]+)``", inspect.getdoc(fn) or "")
    assert doc, f"{name} does not say which endpoint it calls"
    spec = SPEC[(doc.group(1), doc.group(2))]
    args: dict[str, Any] = {p: "x1" for p in inspect.signature(fn).parameters}
    q.page([])
    fn(**args)
    path = re.sub(r"\{\w+\}", "x1", spec["path"])
    assert (q.requests[0].method, q.path()) == (spec["method"], path)
    in_path = set(re.findall(r"\{(\w+)\}", spec["path"]))
    assert set(q.query()) == set(spec["params"]) - in_path
    text = " ".join((inspect.getdoc(fn) or "").split())
    assert ("free" if text.endswith("Free key.") else "live" if text.endswith("Live.") else "archive") == spec["plan"]


def test_every_endpoint_has_exactly_one_method(rugby):
    docs = [re.match(r"``(GET) (/v1/[^`]+)``", inspect.getdoc(f) or "") for _, f in methods(rugby)]
    assert sorted(m.groups() for m in docs if m) == sorted(SPEC)
