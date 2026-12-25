#!/usr/bin/env python3
"""TrainingRobots project tool. Works on local files only: it never contacts anyone, orders or publishes."""
import argparse
import os
import re
import shutil
import sys
from datetime import timedelta
from pathlib import Path

sys.dont_write_bytecode = True
import bom_cost  # noqa: E402
import gates  # noqa: E402
import records  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent
FOLDERS = ["00-brief", "01-electronics", "02-enclosure", "03-firmware", "04-bom",
           "05-test", "06-packaging", "07-marketing", "08-sourcing"]
CORE = {"requirements.md": "00-brief", "decisions.md": "00-brief", "approvals.csv": "00-brief",
        "bom.csv": "04-bom", "costs.csv": "04-bom", "test-plan.csv": "05-test", "compliance.md": "05-test",
        "packaging-spec.md": "06-packaging", "claims.csv": "07-marketing", "positioning.md": "07-marketing",
        "orders.csv": "08-sourcing"}
EXTRA = {"rfq-budgetary.md": "08-sourcing", "rfq-firm.md": "08-sourcing", "suppliers.csv": "08-sourcing",
         "quotes.csv": "08-sourcing", "shopify-listing.md": "09-sales", "marketplace-listing.md": "09-sales",
         "release-checklist.md": "05-test", "stock.csv": "10-operations", "shipments.csv": "10-operations",
         "tickets.csv": "10-operations", "changes.csv": "10-operations"}


def fill(text, project):
    vols = project["volumes"]
    text = text.replace("cost_100,cost_1000", ",".join(f"cost_{v}" for v in vols)).replace("{{BLANKS}}", "," * (len(vols) - 1))
    for key, value in {"NAME": project["name"], "REVISION": project["revision"], "CURRENCY": project["currency"],
                       "MARKETS": ", ".join(project["markets"]) or "TBD", "VOLUMES": ", ".join(map(str, vols)),
                       "FIRST_RUN": str(project["first_run"]), "RULES": rules(project["markets"])}.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def rules(markets):
    rows = []
    for m in markets:
        path = SKILL / "assets/markets" / f"{m}.csv"
        if not path.is_file():
            rows.append(f"| {m} | TBD: no starter list for this market, research it | TBD | open | | |")
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            rule, _, question = line.partition(",")
            rows.append(f"| {m} | {rule} | TBD: {question} | open | | |")
    return "\n".join(rows) or "| TBD | TBD | TBD | open | | |"


def positive(text):
    value = bom_cost.num(text)
    if value is None or value <= 0:
        raise argparse.ArgumentTypeError("must be a number above zero")
    return value


def currency(text):
    if not re.fullmatch(r"[A-Z]{3}", text):
        raise argparse.ArgumentTypeError("use a three-letter code such as INR")
    return text


def volumes(text):
    if not all(re.fullmatch(r"\s*[1-9]\d*\s*", v) for v in text.split(",")):
        raise argparse.ArgumentTypeError("whole numbers separated by commas")
    return sorted({int(v) for v in text.split(",")})


def cmd_init(a):
    vols = sorted(set(a.volumes) | {a.first_run or a.volumes[0]})
    if (a.project / "project.json").exists():
        project = records.load(a.project)
        print("Existing project kept:", project["name"], project["revision"])
    else:
        project = {"skill": "trainingrobots 3.0", "name": a.name, "revision": "R1", "currency": a.currency,
                   "markets": [m.strip().upper() for m in a.markets.split(",") if m.strip()], "volumes": vols,
                   "first_run": a.first_run or a.volumes[0], "budget_limit": a.budget, "net_price": None, "cost_ceiling": None}
        a.project.mkdir(parents=True, exist_ok=True)
        records.save(a.project, project)
    for f in FOLDERS:
        (a.project / f).mkdir(exist_ok=True)
    for name, place in CORE.items():
        dest = a.project / place / name
        if not dest.exists():
            dest.write_text(fill((SKILL / "assets/templates" / name).read_text(encoding="utf-8"), project), encoding="utf-8")
            print("created", dest.relative_to(a.project))
    if project["budget_limit"] is None:
        print("No budget limit yet. Ask the user, then: set <project> budget_limit <amount>")
    else:
        print("Budget recorded as a limit. It does not approve any order.")


def cmd_set(a):
    project = records.load(a.project)
    if a.key == "revision":
        if not re.fullmatch(r"[A-Za-z0-9._-]+", a.value):
            sys.exit("Use a short revision such as R2")
        value = a.value
    else:
        try:
            value = positive(a.value)
        except argparse.ArgumentTypeError as e:
            sys.exit(f"{a.key} {e}")
        if a.key == "first_run":
            value = int(value)
            if value not in project["volumes"]:
                print(f"Add cost_{value} columns to bom.csv and costs.csv, otherwise there is no forecast.")
    old, project[a.key] = project.get(a.key), value
    records.save(a.project, project)
    print(f"{a.key}: {old} -> {value}")
    if a.key == "revision" and old != value:
        print("Approvals given for the old revision can no longer be used.")


def cmd_add(a):
    if a.template == "list":
        for name, place in EXTRA.items():
            print(f"{Path(name).stem:<22}{place}/{name}")
        return
    match = [n for n in EXTRA if Path(n).stem == a.template]
    if not match:
        sys.exit("Unknown template. Run: add <project> list")
    name = match[0]
    if a.as_name and not re.fullmatch(r"[A-Za-z0-9._-]+", a.as_name):
        sys.exit("--as must be a plain file name")
    dest = a.project / EXTRA[name] / ((a.as_name or Path(name).stem) + Path(name).suffix)
    project = records.load(a.project)
    if dest.exists():
        sys.exit(f"{dest} already exists. Use --as to give the new one another name.")
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(fill((SKILL / "assets/optional" / name).read_text(encoding="utf-8"), project), encoding="utf-8")
    print("created", dest)


def cmd_cost(a):
    project = records.load(a.project)
    bom = bom_cost.read(a.project / "04-bom/bom.csv")
    if not bom:
        sys.exit("The BOM has no rows yet.")
    c = bom_cost.rollup(bom, bom_cost.read(a.project / "04-bom/costs.csv"))
    if not c["volumes"]:
        sys.exit("The BOM needs at least one cost_<quantity> column, such as cost_100.")
    bom_cost.report(c, project["currency"], project.get("net_price"), project.get("cost_ceiling"))
    m = records.money(a.project, project)
    if m["over_forecast"]:
        print("\nOVER BUDGET", m["over_forecast"])


def cmd_status(a):
    p = records.load(a.project)
    m, cur = records.money(a.project, p), p["currency"]

    def show(v):
        return "not set" if v is None else f"{cur} {v:,.0f}"
    print(f"{p['name']}  revision {p['revision']}  markets {', '.join(p['markets']) or 'not set'}")
    forecast = show(m["forecast"]) if m["forecast"] is not None else (
        f"at least {show(m['partial'])}, costs missing" if m["partial"] is not None else "no costs yet")
    print(f"First run {p['first_run']:,}: {forecast}")
    print(f"Budget limit {show(p.get('budget_limit'))}   ordered {show(m['committed'])}   paid {show(m['paid'])}")
    if m["over_forecast"]:
        print("OVER BUDGET", m["over_forecast"])
    for i in m["issues"]:
        print("PROBLEM", i)
    rows = records.approvals(a.project)
    for r in rows:
        if r["status"] == "revoked":
            continue
        bad = records.problems(a.project, p, r)
        state = "waiting for the user" if r["status"] == "pending" else "usable now" if not bad else "not usable: " + "; ".join(bad)
        if r["action"].startswith("gate:") and records.granted(r):
            state = f"approved at {r['revision']}"
        print(f"Approval {r['approval_id']} {r['action']} -> {r['destination']}: {state}")
    for g in gates.ORDER:
        issues = gates.check(a.project, g)[0]
        print(f"Gate {g:<11}{'paperwork complete' if not issues else str(len(issues)) + ' open'}")


def cmd_gate(a):
    issues, accepted, notes = gates.check(a.project, a.gate)
    if accepted:
        print(f"{len(accepted)} assumption(s) accepted by the user, still unproven:")
        for i in accepted:
            print(" ~", i)
    for n in notes:
        print("NOTE", n)
    if issues:
        print(f"{a.gate}: {len(issues)} open")
        for i in issues:
            print(" -", i)
        sys.exit(1)
    print(f"{a.gate}: paperwork complete. This does not check that the engineering is right, and it approves nothing.")


def cmd_approval(a):
    project, rows = records.load(a.project), records.approvals(a.project)
    if a.step == "request":
        if a.action.startswith("gate:") and a.action[5:] not in gates.ORDER:
            sys.exit("Gate must be one of: " + ", ".join(gates.ORDER))
        files = sorted({os.path.normpath(f) for f in a.files})
        if any(";" in f for f in files):
            sys.exit("Rename files that contain a semicolon")
        aid = f"A{max([int(r['approval_id'][1:]) for r in rows if re.fullmatch(r'A[0-9]+', r['approval_id'])] or [0]) + 1}"
        rows.append(dict(approval_id=aid, revision=project["revision"], action=a.action, destination=a.to, files=";".join(files),
                         files_sha256=records.fingerprint(a.project, files), max_amount=f"{a.max:g}" if a.max < 1e6 else f"{a.max:.2f}",
                         currency=project["currency"], expires=(records.now() + timedelta(days=a.days)).isoformat(timespec="seconds"),
                         status="pending"))
        records.save_approvals(a.project, rows)
        print(f"{aid} is waiting for the user. Show them exactly this:")
        print(f"  {a.action} -> {a.to}, up to {project['currency']} {a.max:,.2f}, revision {project['revision']}, valid {a.days} days")
        for f in files:
            print("  file:", f)
        limit, m = project.get("budget_limit"), records.money(a.project, project)
        if limit is not None and m["committed"] + a.max > limit:
            print(f"  WARNING: with orders already placed this goes over the budget of {project['currency']} {limit:,.0f}")
        if a.action.startswith("gate:"):
            print(f"  Open items at this gate: {len(gates.check(a.project, a.action[5:])[0])}")
        return
    row = next((r for r in rows if r["approval_id"] == a.id), None)
    if not row:
        sys.exit(f"No approval {a.id}")
    if a.step == "record":
        if row["status"] != "pending":
            sys.exit(f"{a.id} is {row['status']}. Make a new request.")
        if not a.by.strip() or not a.words.strip():
            sys.exit("Record who approved and their own words.")
        bad = [b for b in records.problems(a.project, project, row) if not b.startswith("status is")]
        if bad:
            sys.exit(f"{a.id} is out of date: {'; '.join(bad)}. Make a new request.")
        words = a.words
        if row["action"].startswith("gate:"):
            n = len(gates.check(a.project, row["action"][5:])[0])
            if n and not a.accept_open:
                sys.exit(f"{n} items are still open at this gate. If the user has seen them and still approves, add --accept-open.")
            words += f" [with {n} open items]" if n else ""
        row.update(status="approved", approved_by=a.by, approved_at=records.now().isoformat(timespec="seconds"), user_words=words)
        records.save_approvals(a.project, rows)
        print(f"{a.id} recorded.")
    elif a.step == "revoke":
        row["status"] = "revoked"
        records.save_approvals(a.project, rows)
        print(f"{a.id} revoked.")
    else:
        bad = records.problems(a.project, project, row)
        if bad:
            sys.exit(f"STOP {a.id}: " + "; ".join(bad))
        print(f"OK {a.id}: {row['action']} -> {row['destination']}, up to {row['currency']} {float(row['max_amount']):,.2f}. Nothing beyond this.")


def cmd_doctor(_):
    mac = "/Applications/"
    tools = [("KiCad checks and factory files", "kicad-cli", mac + "KiCad/KiCad.app/Contents/MacOS/kicad-cli"),
             ("FreeCAD case design (its Python)", "", mac + "FreeCAD.app/Contents/Resources/bin/python"),
             ("Blender product images", "blender", mac + "Blender.app/Contents/MacOS/Blender"),
             ("Inkscape artwork", "inkscape", mac + "Inkscape.app/Contents/MacOS/inkscape"),
             ("Bambu Studio 3D printing", "", mac + "BambuStudio.app"), ("CMake firmware builds", "cmake", ""),
             ("ESP-IDF firmware", "idf.py", ""), ("Zephyr / nRF firmware", "west", ""), ("Flutter phone app", "flutter", ""),
             ("Node", "node", "")]
    for label, command, path in tools:
        found = (command and shutil.which(command)) or (path if path and os.path.exists(path) else None)
        print(f"{'found  ' if found else 'MISSING'} {label:<34}{found or ''}")
    print("Connectors can't be seen from here: check this session's own tool list.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, func, project=True):
        s = sub.add_parser(name)
        s.set_defaults(func=func)
        if project:
            s.add_argument("project", type=Path)
        return s
    s = add("init", cmd_init)
    s.add_argument("--name", required=True)
    s.add_argument("--volumes", type=volumes, default=[100, 500, 2000], help="quantities to cost")
    s.add_argument("--first-run", type=lambda t: volumes(t)[0], help="default: the smallest volume")
    s.add_argument("--currency", type=currency, default="INR")
    s.add_argument("--markets", default="", help="for example IN,UK. Starter lists: IN, EU, UK, US")
    s.add_argument("--budget", type=positive)
    s = add("set", cmd_set)
    s.add_argument("key", choices=["revision", "budget_limit", "net_price", "cost_ceiling", "first_run"])
    s.add_argument("value")
    s = add("add", cmd_add)
    s.add_argument("template")
    s.add_argument("--as", dest="as_name")
    add("status", cmd_status)
    add("cost", cmd_cost)
    add("gate", cmd_gate).add_argument("gate", choices=gates.ORDER)
    add("doctor", cmd_doctor, project=False)
    steps = sub.add_parser("approval").add_subparsers(dest="step", required=True)
    for step in ("request", "record", "check", "revoke"):
        s = steps.add_parser(step)
        s.set_defaults(func=cmd_approval)
        s.add_argument("project", type=Path)
        if step == "request":
            s.add_argument("--action", required=True)
            s.add_argument("--to", required=True)
            s.add_argument("--max", type=lambda t: 0.0 if t == "0" else positive(t), default=0.0)
            s.add_argument("--files", nargs="*", default=[])
            s.add_argument("--days", type=int, choices=range(1, 91), metavar="1-90", default=14)
        else:
            s.add_argument("id")
        if step == "record":
            s.add_argument("--by", required=True)
            s.add_argument("--words", required=True, help="the user's own words")
            s.add_argument("--accept-open", action="store_true")
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
