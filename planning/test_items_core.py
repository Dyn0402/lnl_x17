"""Helpers for planning/test_items.py: the item and cable records, quantities per set-up, totals.

Kept apart from the data so that test_items.py reads as a list. Nothing here is specific to an item.
"""
from __future__ import annotations

import math

CONFIG_IDS: list[str] = []          # filled by test_items.py (order of CONFIGS)
ITEMS: list[dict] = []
CABLES: list[dict] = []

HOWS = ("have", "borrow", "rent", "buy", "make")
STATES = ("in hand", "agreed", "asked", "ordered", "in progress", "to ask", "to order", "to make", "to find", "to decide")
PRIOS = ("need", "upgrade", "spare")
PCONFS = ("quote", "catalogue", "rental", "estimate", "guess", "none")


def per_cfg(v, default=None) -> dict:
    """A value given once (all set-ups) or as a dict by set-up id -> dict by set-up id."""
    if isinstance(v, dict):
        bad = set(v) - set(CONFIG_IDS)
        assert not bad, bad
        return {c: v.get(c, default) for c in CONFIG_IDS}
    return {c: v for c in CONFIG_IDS}


def item(id, sec, name, *, qty=1, unit="", spec="", calc="", how, frm="", org, who="", state, conf="", prio="need",
         each=None, lump=None, pconf="none", basis="", fb_each=None, fb=None, fb_basis="", need="", hw="", cash_hw=None, note="", ask="",
         only="", qty_txt=None):
    """One line of the list.

    qty      number, or {set-up id: number}; a set-up with no entry (or 0) does not use the item
    each     (central, low, high) EUR per unit, multiplied by qty;  lump = the same for the whole line (may be a dict by set-up)
    fb_each  EUR per unit if the loan or rental falls through;  fb = the same for the whole line
    how      have | borrow | rent | buy | make;  org = the provider, for the 'Who brings what' view
    hw       the plan.py HARDWARE id this line belongs to ("" if plan.py has no line for it)
    cash_hw  the plan.py HARDWARE id whose BUDGET line holds this line's cash, if not `hw` (the rental fees: "cernrent")
    only     a short tag shown when the item belongs to one set-up only
    """
    assert how in HOWS, (id, how)
    assert state in STATES, (id, state)
    assert prio in PRIOS, (id, prio)
    assert pconf in PCONFS, (id, pconf)
    assert not (each and lump), id
    q = per_cfg(qty)
    lumpc = per_cfg(lump) if lump is not None else None
    fbc = per_cfg(fb) if fb is not None else None
    qt = per_cfg(qty_txt) if qty_txt is not None else None
    per = {}
    for c in CONFIG_IDS:
        n = q[c]
        if not n:
            per[c] = None
            continue
        if each:
            e, lo, hi = (round(x * n) for x in each)
        elif lumpc and lumpc[c]:
            e, lo, hi = lumpc[c]
        else:
            e = lo = hi = 0
        assert lo <= e <= hi, (id, c, lo, e, hi)
        f = round(fb_each * n) if fb_each else (fbc[c] if fbc and fbc[c] else 0)
        per[c] = dict(qty=(qt[c] if qt and qt[c] else n), n=n, eur=e, lo=lo, hi=hi, fallback=f)
    if how == "have":
        assert all(p is None or p["eur"] == 0 for p in per.values()), (id, "an item in hand costs nothing")
    ITEMS.append(dict(id=id, sec=sec, name=name, spec=spec, unit=unit, calc=calc, how=how, frm=frm, org=org, who=who, state=state,
                      conf=conf, prio=prio, pconf=pconf, basis=basis, fb_basis=fb_basis, need=need, hw=hw, note=note, ask=ask,
                      only=only, per=per, cash_hw=cash_hw if cash_hw is not None else hw))


def cable(grp, sig, frm, to, n, kind, *, conn="LEMO 00 ↔ LEMO 00", note="", matched=False):
    """One row of the connection table: n identical cables of one kind (a key of CABLE_KINDS in test_items.py)."""
    CABLES.append(dict(grp=grp, sig=sig, frm=frm, to=to, conn=conn, n={c: (v or 0) for c, v in per_cfg(n, 0).items()}, kind=kind,
                       note=note, matched=matched))


def cable_count(kind: str) -> dict:
    """Cables of one kind in the connection table, by set-up."""
    return {c: sum(r["n"][c] for r in CABLES if r["kind"] == kind) for c in CONFIG_IDS}


def with_spares(n: int, frac: float = 0.2, least: int = 2) -> int:
    """The number to collect: the count plus 20 % spares, at least 2."""
    return n + max(least, math.ceil(frac * n)) if n else 0
