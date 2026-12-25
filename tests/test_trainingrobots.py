"""Run: python3 -m unittest discover -s tests   (from the repository folder). No network, no real orders."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "plugins/trainingrobots/skills/trainingrobots"
TOOL = SKILL / "scripts/trainingrobots.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
from bom_cost import num  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / "my project"

    def run_(self, *args, ok=True):
        r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True, cwd=self.tmp.name)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def init(self, *extra):
        return self.run_("init", self.p, "--name", "Demo", "--volumes", "100,500", "--first-run", "500",
                         "--markets", "IN", "--budget", "200000", *extra)

    def write(self, rel, text):
        f = self.p / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def bom(self, price=100, basis="quote"):
        self.write("04-bom/bom.csv", "ref,qty,mpn,alt_mpn,lifecycle,source_url,checked_date,price_basis,cost_100,cost_500\n"
                                     f"U1,2,ABC-1,ABC-2,active,http://x,2026-12-26,{basis},{price},{price}\n")
        self.write("04-bom/costs.csv", "item,kind,cost_100,cost_500\nAssembly,unit,50,40\nTooling,one_time,5000,5000\n")

    def approve(self, action, to="self", maximum="0", files=(), extra=()):
        out = self.run_("approval", "request", self.p, "--action", action, "--to", to, "--max", maximum, "--files", *files)
        aid = out.split()[0]
        self.run_("approval", "record", self.p, aid, "--by", "Tester", "--words", "yes, do it", *extra)
        return aid

    def order(self, **kw):
        row = dict(order_id="O1", supplier="Fab Co", item="boards", revision="R1", amount="1000", currency="INR", approval_id="",
                   provider_reference="F-1", placed_date="", status="placed", paid="0")
        row.update(kw)
        with open(self.p / "08-sourcing/orders.csv", "w", newline="") as f:
            w = csv.DictWriter(f, row)
            w.writeheader()
            w.writerow(row)

    def today(self):
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).date().isoformat()

    def edit_approval(self, **kw):
        f = self.p / "00-brief/approvals.csv"
        with open(f) as h:
            rows = list(csv.DictReader(h))
        rows[-1].update(kw)
        with open(f, "w", newline="") as h:
            w = csv.DictWriter(h, rows[0])
            w.writeheader()
            w.writerows(rows)

    def complete(self):
        """A project whose paperwork is complete up to launch."""
        self.init()
        self.bom()
        self.run_("set", self.p, "net_price", "900")
        self.write("ev.pdf", "x")
        self.write("00-brief/requirements.md", "| ID | Requirement |\n|---|---|\n| R1 | 5 V [ACCEPTED: today] |\n\n"
                   "| Assumption that could kill it | Cheapest test | Result |\n|---|---|---|\n| a | b | held |\n")
        self.write("00-brief/decisions.md", "No custom PCB: ready-made boards\n")
        self.write("05-test/compliance.md", "| Market | Rule or standard | Applies? Why | Status | Source and date | Evidence file |\n"
                   "|---|---|---|---|---|---|\n| IN | BIS | yes | certificate held | site, today | ev.pdf |\n")
        self.write("05-test/test-plan.csv", "id,requirement,result,status,evidence\nT1,R1,5.0,pass,ev.pdf\n")
        self.write("05-test/release-checklist.md", "- [x] all done: ev.pdf\n")
        self.write("06-packaging/packaging-spec.md", "| Mark or text | Market | Earned? | Evidence |\n|---|---|---|---|\n| BIS | IN | yes | ev.pdf |\n")
        self.write("07-marketing/claims.csv", "id,claim,evidence,status\nC1,x,ev.pdf,approved\n")
        self.write("07-marketing/positioning.md", "done\n")
        for g in ("concept", "prototype", "production"):
            self.approve(f"gate:{g}")


class Project(Base):
    def test_init_is_small_filled_in_and_never_overwrites(self):
        self.init()
        files = [f for f in self.p.rglob("*") if f.is_file()]
        self.assertLessEqual(len(files), 12)
        for f in files:
            self.assertNotIn("{{", f.read_text(), f)
        self.assertIn("BIS", (self.p / "05-test/compliance.md").read_text())
        self.write("00-brief/requirements.md", "mine")
        self.run_("init", self.p, "--name", "Other")
        self.assertEqual((self.p / "00-brief/requirements.md").read_text(), "mine")
        self.assertEqual(json.loads((self.p / "project.json").read_text())["name"], "Demo")

    def test_bad_input_is_refused(self):
        self.run_("init", self.p, "--name", "x", "--volumes", "100,x", ok=False)
        self.run_("init", self.p, "--name", "x", "--currency", "rupees", ok=False)
        self.run_("status", self.p, ok=False)
        self.init()
        self.run_("set", self.p, "budget_limit", "lots", ok=False)
        self.run_("add", self.p, "nope", ok=False)
        self.run_("add", self.p, "rfq-firm", "--as", "../../x", ok=False)

    def test_every_template_and_market(self):
        self.run_("init", self.p, "--name", "D", "--markets", "IN,EU,UK,US,JP")
        for line in self.run_("add", self.p, "list").splitlines():
            self.run_("add", self.p, line.split()[0])
        self.run_("add", self.p, "rfq-firm", ok=False)
        self.run_("add", self.p, "rfq-firm", "--as", "rfq-firm-S2")
        for f in self.p.rglob("*"):
            if f.is_file():
                self.assertNotIn("{{", f.read_text(), f)

    def test_numbers(self):
        for text, want in {"2,50": 2.5, "1,234.50": 1234.5, "1.234,50": 1234.5, "1,000": 1000, "Rs. 45": 45,
                           "1,00,000": 100000, "": None, ".05": .05, "TBD": None}.items():
            self.assertEqual(num(text), want, text)

    def test_dieline(self):
        out = Path(self.tmp.name) / "d.svg"
        subprocess.run([sys.executable, str(SKILL / "scripts/dieline.py"), "--length", "90", "--width", "40", "--height", "60", "--out", str(out)],
                       check=True, capture_output=True)
        self.assertTrue(ET.parse(out).getroot().tag.endswith("svg"))


class Money(Base):
    def test_cost_and_live_budget_warning(self):
        self.init()
        self.bom(price=100)                       # 2x100 + 40 + 5000/500 = 250 a unit, 125,000 a run
        self.run_("set", self.p, "net_price", "500")
        out = self.run_("cost", self.p)
        self.assertIn("250.00", out)
        self.assertIn("50.0", out)
        self.assertIn("INR 125,000", self.run_("status", self.p))
        self.assertNotIn("OVER BUDGET", out)
        self.bom(price=1000)
        self.assertIn("OVER BUDGET", self.run_("status", self.p))
        self.assertIn("OVER BUDGET", self.run_("cost", self.p))

    def test_missing_costs_are_never_shown_as_a_full_forecast(self):
        self.init()
        self.bom()
        self.write("04-bom/costs.csv", "item,kind,cost_100,cost_500\nAssembly,unit,50,\n")
        self.assertIn("costs missing", self.run_("status", self.p))

    def test_orders_need_matching_approval(self):
        self.init()
        self.order(placed_date=self.today())
        self.assertIn("no recorded user approval", self.run_("status", self.p))
        aid = self.approve("order boards", "Fab Co", "1000")
        self.order(approval_id=aid, placed_date=self.today())
        self.assertNotIn("PROBLEM", self.run_("status", self.p))
        for change, text in ((dict(amount="1001"), "exceed"), (dict(supplier="Else"), "supplier differs"), (dict(revision="R2"), "differs from approval"),
                             (dict(provider_reference=""), "without the supplier's reference"), (dict(placed_date="2020-01-01"), "outside the dates"),
                             (dict(currency="USD"), "convert"), (dict(status="done"), "status must be"), (dict(amount=""), "no amount")):
            self.order(**{**dict(approval_id=aid, placed_date=self.today()), **change})
            self.assertIn(text, self.run_("status", self.p), change)

    def test_overspending_blocks_every_gate(self):
        self.complete()
        aid = self.approve("order boards", "Fab Co", "999999")
        self.order(approval_id=aid, amount="999999", placed_date=self.today())
        for g in ("concept", "launch"):
            self.assertIn("over the limit", self.run_("gate", self.p, g, ok=False))


class Approvals(Base):
    def setUp(self):
        super().setUp()
        self.init()
        self.write("fab.zip", "v1")

    def test_usable_only_after_user_and_while_unchanged(self):
        self.run_("approval", "request", self.p, "--action", "order", "--to", "Fab", "--max", "100", "--files", "fab.zip")
        self.run_("approval", "check", self.p, "A1", ok=False)
        self.run_("approval", "record", self.p, "A1", "--by", "Me", "--words", " ", ok=False)
        self.run_("approval", "record", self.p, "A1", "--by", "Me", "--words", "yes")
        self.run_("approval", "check", self.p, "A1")
        self.write("fab.zip", "v2")
        self.assertIn("files changed", self.run_("approval", "check", self.p, "A1", ok=False))
        self.write("fab.zip", "v1")
        self.run_("set", self.p, "revision", "R2")
        self.assertIn("project is now R2", self.run_("approval", "check", self.p, "A1", ok=False))

    def test_change_between_asking_and_recording(self):
        self.run_("approval", "request", self.p, "--action", "order", "--to", "Fab", "--files", "fab.zip")
        self.write("fab.zip", "v2")
        self.run_("approval", "record", self.p, "A1", "--by", "Me", "--words", "yes", ok=False)

    def test_expired_revoked_and_hand_edited(self):
        self.approve("order", "Fab", "10")
        self.edit_approval(expires="2020-01-01T00:00:00+00:00")
        self.assertIn("expired", self.run_("approval", "check", self.p, "A1", ok=False))
        self.approve("order", "Fab", "10")
        self.edit_approval(user_words="")
        self.run_("approval", "check", self.p, "A2", ok=False)
        self.approve("order", "Fab", "10")
        self.run_("approval", "revoke", self.p, "A3")
        self.run_("approval", "check", self.p, "A3", ok=False)

    def test_files_outside_project_refused(self):
        (self.p.parent / "secret").write_text("x")
        self.run_("approval", "request", self.p, "--action", "x", "--to", "y", "--files", "../secret", ok=False)

    def test_gate_with_open_items_needs_explicit_acceptance(self):
        self.run_("approval", "request", self.p, "--action", "gate:concept", "--to", "self")
        self.run_("approval", "record", self.p, "A1", "--by", "Me", "--words", "ok", ok=False)
        self.run_("approval", "record", self.p, "A1", "--by", "Me", "--words", "ok", "--accept-open")
        self.assertIn("open items", (self.p / "00-brief/approvals.csv").read_text())


class Gates(Base):
    def test_new_project_blocked_and_complete_project_passes(self):
        self.init()
        for g in ("concept", "prototype", "production", "launch"):
            self.run_("gate", self.p, g, ok=False)
        self.tmp.cleanup()
        os.makedirs(self.tmp.name)
        self.complete()
        for g in ("concept", "prototype", "production", "launch"):
            self.assertIn("paperwork complete", self.run_("gate", self.p, g))

    def test_each_gap_blocks_launch(self):
        cases = [("05-test/release-checklist.md", "- [ ] proof\n", "open item"),
                 ("09-sales/shopify-listing.md", "DRAFT FOR REVIEW: claims\n", "open item"),
                 ("07-marketing/claims.csv", "id,claim,evidence,status\nC1,x,missing.pdf,approved\n", "no evidence"),
                 ("06-packaging/packaging-spec.md", "| Mark or text | Earned? | Evidence |\n|---|---|---|\n| CE | no | |\n", "mark on box"),
                 ("05-test/test-plan.csv", "id,requirement,result,status,evidence\nT1,R9,5,pass,ev.pdf\n", "R1: no test"),
                 ("00-brief/decisions.md", "nothing\n", "no KiCad board"),
                 ("00-brief/requirements.md", "| ID | Requirement |\n|---|---|\n| R1 | 5 V |\n\n| Assumption that could kill it | Cheapest test | Result |\n"
                  "|---|---|---|\n| cost | quote | Failed: too high |\n", "risk not cleared")]
        self.complete()
        for rel, text, want in cases:
            f = self.p / rel
            old = f.read_text() if f.exists() else None
            self.write(rel, text)
            self.assertIn(want, self.run_("gate", self.p, "launch", ok=False), rel)
            f.write_text(old) if old is not None else f.unlink()
        self.bom(basis="estimate")
        self.assertIn("still an estimate", self.run_("gate", self.p, "launch", ok=False))
        self.bom(price=1000)
        self.assertIn("over the limit", self.run_("gate", self.p, "launch", ok=False))
        self.bom()
        self.edit_approval(status="revoked")
        self.assertIn("not approved the production gate", self.run_("gate", self.p, "launch", ok=False))

    def test_unanswered_rule_is_listed_once(self):
        self.init()
        out = self.run_("gate", self.p, "concept", ok=False)
        self.assertEqual(out.count("WPC"), 1)

    def test_kicad_reports(self):
        self.complete()
        self.write("01-electronics/b.kicad_pcb", "x")
        gate = lambda ok: self.run_("gate", self.p, "prototype", ok=ok)
        self.assertIn("drc.json: missing", gate(False))
        self.write("01-electronics/drc.json", json.dumps({"violations": [{"severity": "error", "description": "short"}]}))
        self.assertIn("1 DRC error", gate(False))
        self.write("01-electronics/drc.json", json.dumps({"violations": [{"severity": "warning"}]}))
        gate(True)
        later = os.stat(self.p / "01-electronics/drc.json").st_mtime + 60
        os.utime(self.p / "01-electronics/b.kicad_pcb", (later, later))
        self.assertIn("older than the design", gate(False))
        self.write("01-electronics/drc.json", "[]")
        self.assertIn("not a readable", gate(False))


if __name__ == "__main__":
    unittest.main()
