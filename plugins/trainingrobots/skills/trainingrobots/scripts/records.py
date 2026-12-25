#!/usr/bin/env python3
"""Project settings, approvals and money. Used by trainingrobots.py."""
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone

from bom_cost import num, read, rollup

APPROVALS = "00-brief/approvals.csv"
ORDERS = "08-sourcing/orders.csv"
FIELDS = ["approval_id", "revision", "action", "destination", "files", "files_sha256", "max_amount",
          "currency", "expires", "status", "approved_by", "approved_at", "user_words"]


def now():
    return datetime.now(timezone.utc)


def load(folder):
    path = folder / "project.json"
    if not path.is_file():
        sys.exit(f"No project.json in {folder}. Create the project with init first.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        data["name"], data["revision"], data["currency"], data["first_run"]
    except (ValueError, KeyError, TypeError) as e:
        sys.exit(f"{path} is damaged: {e!r}")
    return data


def save(folder, data):
    (folder / "project.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def approvals(folder):
    path = folder / APPROVALS
    return read(path) if path.is_file() else []


def save_approvals(folder, rows):
    with open(folder / APPROVALS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def fingerprint(folder, files):
    """One hash over the names and contents of the approved files."""
    h = hashlib.sha256()
    for name in sorted(files):
        path = (folder / name).resolve()
        if folder.resolve() not in path.parents or not path.is_file():
            sys.exit(f"{name}: not a file inside the project")
        h.update(name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest() if files else ""


def granted(row):
    return row.get("status") == "approved" and bool(row.get("approved_by")) and bool(row.get("user_words"))


def problems(folder, project, row):
    """Why this approval can't be used right now. Empty means it can."""
    out = []
    if not granted(row):
        out.append(f"status is {row.get('status') or 'blank'}, not an approval recorded with the user's words")
    try:
        if datetime.fromisoformat(row["expires"]) < now():
            out.append(f"expired {row['expires']}")
    except (ValueError, TypeError):
        out.append("no readable expiry")
    if row.get("revision") != project["revision"]:
        out.append(f"given for {row.get('revision')}, project is now {project['revision']}")
    files = [f for f in row.get("files", "").split(";") if f]
    gone = [f for f in files if not (folder / f).is_file()]
    if gone:
        out.append("file missing: " + ", ".join(gone))
    elif fingerprint(folder, files) != row.get("files_sha256"):
        out.append("files changed since approval")
    return out


def money(folder, project):
    """Everything worked out live from the files, so it can't drift."""
    cur, limit, issues = project["currency"], project.get("budget_limit"), []
    out = {"forecast": None, "unit_total": None, "partial": None, "over_forecast": "", "issues": issues}
    bom, costs = folder / "04-bom/bom.csv", folder / "04-bom/costs.csv"
    rows = read(bom) if bom.is_file() else []
    if rows:
        c, v = rollup(rows, read(costs) if costs.is_file() else []), project["first_run"]
        if v in c["volumes"]:
            unit = c["parts"][v] + c["unit"][v] + c["once"][v] / v
            out["partial"] = unit * v
            if v not in c["missing"] and costs.is_file():
                out["unit_total"], out["forecast"] = unit, unit * v
    if limit is not None and out["partial"] is not None and out["partial"] > limit:
        out["over_forecast"] = (f"budget: first run of {project['first_run']} is forecast at {cur} {out['partial']:,.0f}"
                                f"{'' if out['forecast'] is not None else ' or more'}, over the limit of {cur} {limit:,.0f}")
    committed = paid = 0.0
    by_approval, known = {}, {r["approval_id"]: r for r in approvals(folder)}
    path = folder / ORDERS
    for o in read(path) if path.is_file() else []:
        oid, status = o.get("order_id") or "unnamed", o.get("status", "").lower()
        if status not in ("draft", "placed", "received", "cancelled"):
            issues.append(f"order {oid}: status must be draft, placed, received or cancelled")
            continue
        paid += num(o.get("paid")) or 0          # a cancelled order may still have cost money
        if status in ("draft", "cancelled"):
            continue
        amount = num(o.get("amount"))
        if amount is None:
            issues.append(f"order {oid}: no amount")
            continue
        if o.get("currency") != cur:
            issues.append(f"order {oid}: convert the amount to {cur}")
        committed += amount
        if not o.get("provider_reference"):
            issues.append(f"order {oid}: marked {status} without the supplier's reference")
        a = known.get(o.get("approval_id"))
        if not a or not granted(a):
            issues.append(f"order {oid}: no recorded user approval")
            continue
        by_approval[a["approval_id"]] = by_approval.get(a["approval_id"], 0) + amount
        if a.get("revision") != o.get("revision"):
            issues.append(f"order {oid}: revision {o.get('revision') or 'blank'} differs from approval {a['approval_id']} ({a.get('revision')})")
        if a.get("destination", "").lower() != o.get("supplier", "").lower():
            issues.append(f"order {oid}: supplier differs from approval {a['approval_id']}")
        if not o.get("placed_date") or not (a["approved_at"][:10] <= o["placed_date"] <= a["expires"][:10]):
            issues.append(f"order {oid}: placed outside the dates of approval {a['approval_id']}")
    for aid, total in by_approval.items():
        top = num(known[aid].get("max_amount")) or 0
        if total > top:
            issues.append(f"approval {aid}: orders of {cur} {total:,.0f} exceed the {cur} {top:,.0f} approved")
    if limit is not None and max(committed, paid) > limit:
        issues.append(f"budget: {cur} {max(committed, paid):,.0f} ordered or paid, over the limit of {cur} {limit:,.0f}")
    out.update(committed=committed, paid=paid)
    return out
