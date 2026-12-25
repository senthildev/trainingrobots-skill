#!/usr/bin/env python3
"""Roll up BOM and other costs per unit at each volume, and flag BOM gaps.

Volumes come from the columns named cost_<quantity>. In costs.csv, kind is
"unit" (cost per product) or "one_time" (total, spread over that quantity).
"""
import csv
import math
import re


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() if isinstance(v, str) else ""
                 for k, v in r.items()} for r in csv.DictReader(f)]


def num(text):
    """Number, or None when blank or unreadable. Never treated as zero silently."""
    cleaned = re.sub(r"[A-Za-z]+\.?", "", text or "")      # drop "Rs." with its dot
    cleaned = re.sub(r"[^\d.,\-]", "", cleaned).rstrip(".,")
    if re.fullmatch(r"-?\d+,\d{1,2}", cleaned):        # decimal comma: 2,50
        cleaned = cleaned.replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+,\d+", cleaned):  # 1.234,50
        cleaned = cleaned.replace(".", "").replace(",", ".")
    else:                                              # 1,234.50 or 1,00,000
        cleaned = cleaned.replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def rollup(bom, other):
    """Costs by volume. A volume in "missing" has gaps, so its totals are too low."""
    vols = sorted({int(m.group(1)) for r in bom + other for k in r
                   for m in [re.fullmatch(r"cost_([1-9]\d*)", k)] if m})
    warn, missing = [], set()
    parts, unit, once = ({v: 0.0 for v in vols} for _ in range(3))
    for r in bom:
        name, gaps = r.get("ref") or r.get("description") or "unnamed row", []
        if not r.get("mpn") or "unverified" in r["mpn"].lower():
            gaps.append("no verified part number")
        if not r.get("alt_mpn"):
            gaps.append("no alternative part")
        if re.search(r"nrnd|obsolete|eol|last.?time", r.get("lifecycle", ""), re.I):
            gaps.append(f"lifecycle is {r['lifecycle']}")
        if not r.get("source_url") or not r.get("checked_date"):
            gaps.append("no source or date")
        if r.get("price_basis", "").lower() not in ("quote", "list"):
            gaps.append("price is an estimate, not a quote or list price")
        qty = num(r.get("qty"))
        if qty is None:
            gaps.append("quantity missing, so it is left out of the total")
            missing.update(vols)
        blank = [v for v in vols if num(r.get(f"cost_{v}")) is None]
        if blank:
            gaps.append("no price at " + ", ".join(map(str, blank)))
            missing.update(blank)
        for v in vols:
            if qty is not None and v not in blank:
                parts[v] += qty * num(r[f"cost_{v}"])
        if gaps:
            warn.append(f"{name}: " + "; ".join(gaps))
    for r in other:
        name, kind = r.get("item") or "unnamed cost", r.get("kind", "").lower()
        if kind not in ("unit", "one_time"):
            warn.append(f"{name}: kind must be unit or one_time")
            missing.update(vols)
            continue
        blank = [v for v in vols if num(r.get(f"cost_{v}")) is None]
        if blank:
            warn.append(f"{name}: no cost at " + ", ".join(map(str, blank)))
            missing.update(blank)
        for v in vols:
            if v not in blank:
                (unit if kind == "unit" else once)[v] += num(r[f"cost_{v}"])
    return {"volumes": vols, "parts": parts, "unit": unit, "once": once, "missing": missing, "warn": warn}


def report(c, currency="", price=None, ceiling=None):
    vols = c["volumes"]

    def star(v):
        return "*" if v in c["missing"] else ""

    def row(label, f):
        print(f"{label:<26}" + "".join(f"{f(v):>14}" for v in vols))

    landed = {v: c["parts"][v] + c["unit"][v] for v in vols}
    total = {v: landed[v] + c["once"][v] / v for v in vols}
    print(f"{'Per unit ' + currency:<26}" + "".join(f"{v:>14,}" for v in vols))
    row("Components", lambda v: f"{c['parts'][v]:,.2f}")
    row("Other unit costs", lambda v: f"{c['unit'][v]:,.2f}")
    row("Landed, no one-time", lambda v: f"{landed[v]:,.2f}{star(v)}")
    if ceiling is not None:
        row("Over(+)/under(-) target", lambda v: f"{landed[v] - ceiling:+,.2f}{star(v)}")
    row("One-time costs, spread", lambda v: f"{c['once'][v] / v:,.2f}")
    row("TOTAL per unit", lambda v: f"{total[v]:,.2f}{star(v)}")
    row("Whole run", lambda v: f"{total[v] * v:,.0f}{star(v)}")
    if price:
        row("Margin %", lambda v: f"{(price - total[v]) / price * 100:,.1f}{star(v)}")
        row("Break-even units", lambda v: (f"{math.ceil(c['once'][v] / (price - landed[v])):,}"
                                           if price > landed[v] else "never") + star(v))
    else:
        print("\nNo margin shown: set net_price first (retail minus tax and channel fees).")
    if c["missing"]:
        print("\n* Incomplete: costs are missing, so the real cost is higher.")
    if c["warn"]:
        print("\nTo resolve:")
        for w in c["warn"]:
            print(" -", w)
