#!/usr/bin/env python3
"""What is still open before each gate. Used by trainingrobots.py gate."""
import json
import re

from bom_cost import num, read
import records

NEEDS = {
    "concept": ["00-brief/requirements.md", "00-brief/decisions.md", "05-test/compliance.md"],
    "prototype": ["04-bom/bom.csv"],
    "production": ["04-bom/costs.csv", "05-test/test-plan.csv", "06-packaging/packaging-spec.md"],
    "launch": ["07-marketing/claims.csv", "07-marketing/positioning.md", "05-test/release-checklist.md"],
}
ORDER = list(NEEDS)
OPEN = re.compile(r"\bTBD\b|\bTODO\b|UNVERIFIED|\[NEEDS EVIDENCE|\[ASSUMPTION|- \[ \]", re.I)
ACCEPTED = re.compile(r"\[ACCEPTED", re.I)   # assumption the user has knowingly agreed to
NOT_NEEDED = ("not applicable", "n/a")


def table(path, first_header):
    """Rows of the Markdown table whose first heading is first_header."""
    out, head = [], None
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip().startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = [c.lower() for c in cells]
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells) and head[0] == first_header:
            out.append(dict(zip(head, cells + [""] * len(head))))
    return out


def kicad_issues(folder):
    """Each KiCad design needs a check report that is newer than it and has no errors."""
    area, out = folder / "01-electronics", []
    boards, sheets = sorted(area.rglob("*.kicad_pcb")), sorted(area.rglob("*.kicad_sch"))
    if not boards:
        text = (folder / "00-brief/decisions.md")
        if not text.is_file() or "no custom pcb" not in text.read_text(encoding="utf-8-sig").lower():
            out.append("01-electronics: no KiCad board. If using ready-made boards, record 'No custom PCB' in decisions.md")
    for designs, name, label in ((boards, "drc.json", "DRC"), (sheets, "erc.json", "ERC")):
        for folder_ in sorted({d.parent for d in designs}):
            newest = max(d.stat().st_mtime for d in designs if d.parent == folder_)
            rel, rep = (folder_ / name).relative_to(folder), folder_ / name
            if not rep.is_file():
                out.append(f"{rel}: missing. Run the {label} check in references/electronics.md")
                continue
            if rep.stat().st_mtime < newest:
                out.append(f"{rel}: older than the design. Run {label} again")
            try:
                d = json.loads(rep.read_text(encoding="utf-8"))
                found = [v for k in ("violations", "unconnected_items", "schematic_parity") for v in d.get(k, [])]
                found += [v for s in d.get("sheets", []) for v in s.get("violations", [])]
                errors = [v for v in found if v.get("severity") == "error" and not v.get("excluded")]
            except (ValueError, AttributeError, TypeError):
                out.append(f"{rel}: not a readable KiCad report")
                continue
            if errors:
                out.append(f"{rel}: {len(errors)} {label} error(s), first: {errors[0].get('description', '')[:70]}")
    return out


def check(folder, gate):
    """Returns (issues, accepted assumptions, notes)."""
    level, issues, accepted, notes = ORDER.index(gate), [], [], []

    def at(name):
        return level >= ORDER.index(name)

    def has_evidence(value):
        """Evidence is a link or a file inside the project."""
        return bool(value) and (value.startswith(("http://", "https://")) or (folder / value).is_file())

    needed = [f for g in ORDER[:level + 1] for f in NEEDS[g]]
    if gate == "launch":
        needed += [str(p.relative_to(folder)) for p in sorted((folder / "09-sales").glob("*.md"))]
    for rel in needed:
        p = folder / rel
        if not p.is_file():
            hint = " (create it with: add <project> release-checklist)" if "release-checklist" in rel else ""
            issues.append(f"{rel}: missing{hint}")
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
            if OPEN.search(line) or (gate == "launch" and "DRAFT FOR REVIEW" in line):
                issues.append(f"{rel}:{i}: open item: {line.strip()[:90]}")
            elif ACCEPTED.search(line):
                accepted.append(f"{rel}:{i}: {line.strip()[:90]}")
        if p.suffix == ".csv" and not read(p):
            issues.append(f"{rel}: no rows yet")

    ids = [r["id"] for r in table(folder / "00-brief/requirements.md", "id") if re.fullmatch(r"R\d+", r["id"])]
    if not ids:
        issues.append("00-brief/requirements.md: no numbered requirements")

    rules = table(folder / "05-test/compliance.md", "market")
    if not rules:
        issues.append("05-test/compliance.md: no rules listed")
    for r in rules:
        name, status = f"compliance: {r['market']} {r.get('rule or standard', '')}", r.get("status", "").lower()
        if not r.get("source and date") and not any(OPEN.search(v) for v in r.values()):   # open rows are listed above
            issues.append(f"{name}: no source and date")
        if at("launch") and not status.startswith(NOT_NEEDED):
            if status != "certificate held" or not has_evidence(r.get("evidence file", "")):
                issues.append(f"{name}: status is {status or 'blank'}; needs 'certificate held' with an evidence file, or 'not applicable'")
        elif at("production") and status in ("", "open"):
            issues.append(f"{name}: status is {status or 'blank'}; no certification work has started")

    project = records.load(folder)
    money = records.money(folder, project)
    issues += money["issues"]
    if at("prototype"):
        for r in table(folder / "00-brief/requirements.md", "assumption that could kill it"):
            if not re.match(r"held\b", r.get("result", ""), re.I):
                issues.append(f"risk not cleared: {r['assumption that could kill it'][:60]}: {r.get('result') or 'not tested'}"[:150]
                              + ". Result must start with 'Held'")
        issues += kicad_issues(folder)
        if project.get("budget_limit") is None:
            issues.append("project.json: no budget limit set by the user")
        before = ORDER[level - 1]
        ok = [r for r in records.approvals(folder) if r.get("action") == f"gate:{before}" and records.granted(r)]
        if not ok:
            issues.append(f"approvals: the user has not approved the {before} gate")
        elif ok[-1]["revision"] != project["revision"]:
            notes.append(f"{before} gate was approved at {ok[-1]['revision']}; the project is now {project['revision']}. Check it still holds")
        bom = folder / "04-bom/bom.csv"
        for r in read(bom) if bom.is_file() else []:
            name = r.get("ref") or r.get("description") or "unnamed row"
            if not r.get("mpn"):
                issues.append(f"BOM {name}: no part number")
            if at("production") and r.get("price_basis", "").lower() not in ("quote", "list"):
                issues.append(f"BOM {name}: price is still an estimate")
    if money["over_forecast"]:
        (issues if at("production") else notes).append(money["over_forecast"])
    if at("production"):
        if money["forecast"] is None:
            issues.append(f"cost: no complete forecast for the first run of {project.get('first_run')}")
        if not project.get("net_price"):
            issues.append("project.json: net_price not set, so margin is unknown")
        elif money["unit_total"] is not None and money["unit_total"] >= project["net_price"]:
            notes.append("the first run loses money at this net price")

    plan = folder / "05-test/test-plan.csv"
    if at("production") and plan.is_file():
        tests = read(plan)
        covered = {i for t in tests for i in re.findall(r"R\d+", t.get("requirement", ""))}
        issues += [f"{i}: no test in test-plan.csv" for i in ids if i not in covered]
        for t in tests:
            if t.get("status", "").lower() != "pass":
                issues.append(f"test {t.get('id')}: status is {t.get('status') or 'blank'}")
            elif not t.get("result") or not has_evidence(t.get("evidence", "")):
                issues.append(f"test {t.get('id')}: marked pass without a result and an evidence file or link")

    if gate == "launch":
        for r in table(folder / "06-packaging/packaging-spec.md", "mark or text"):
            earned = r.get("earned?", "").lower()
            if not earned.startswith(NOT_NEEDED) and (earned != "yes" or not has_evidence(r.get("evidence", ""))):
                issues.append(f"mark on box: {r['mark or text']}: not shown as earned with evidence")
        claims = folder / "07-marketing/claims.csv"
        for c in read(claims) if claims.is_file() else []:
            if not has_evidence(c.get("evidence", "")):
                issues.append(f"claim {c.get('id')}: no evidence file or link: {c.get('claim', '')[:60]}")
            if c.get("status", "").lower() != "approved":
                issues.append(f"claim {c.get('id')}: not approved")
    return issues, accepted, notes
