# Stage 6: Prove and build

## Contents
1 Build phases, 2 Testing, 3 Compliance, 4 Factory package

## 1. Build phases
- **EVT** (about 5 to 20 units): does the design work?
- **DVT** (about 20 to 100): production-intent parts and processes; reliability and certification samples
- **PVT** (first production-line units): does the factory make it repeatably?
Don't pay for hard tooling or final certification while the board or enclosure is still changing.

## 2. Testing
Every requirement maps to a row in `05-test/test-plan.csv`, with sample size, pass limit, result and evidence file. Usual set: function, battery life, temperature range, drop in and out of the box, connector cycles, ESD, radio range in the case, charging heat, packaging transit. Do a cheap pre-compliance emissions scan before the formal lab booking, since a failure there costs a redesign plus a retest.

## 3. Compliance: what to check
Confirm each on the official source and record the link and date. This is a prompt list, not legal advice.

| Market | Usually check |
|---|---|
| USA | FCC Part 15 (intentional radiators need certification; a module's grant only covers use within its conditions), state battery/chemical rules, CPSC for children |
| EU | CE: RED (radio, including its cybersecurity requirements) or EMC + LVD, RoHS, WEEE, Battery Regulation, General Product Safety Regulation, common charger (USB-C) rules, EU-based responsible person |
| EU, connected products | Cyber Resilience Act: vulnerability and incident reporting applies from 11 Sep 2026, main obligations from 11 Dec 2027 |
| UK | UKCA/CE acceptance, PSTI rules for connected consumer products |
| India | BIS registration for listed electronics and cells/batteries, WPC equipment approval for radio, Legal Metrology pack declarations, e-waste and battery waste rules |
| Anywhere with lithium | UN 38.3 test summary, IEC 62133-2, carrier limits and transport marks |
| Common safety standard | IEC 62368-1 for electronics |
| Medical or health claims | FDA, EU MDR, India CDSCO: get regulatory advice before design freeze and before writing any claim |

Radio modules reduce work but do not remove it: the finished product still needs its own assessment, correct antenna and labelling.

## 4. Factory package
Gerbers, drill, position file, BOM with approved alternatives, schematic PDF, assembly drawing with polarity, STEP and 2D drawings with critical tolerances, firmware binary with checksum and flashing steps, test procedure and fixture needs, cosmetic standard, packing instructions, golden sample. Put one revision number on everything and list it in a README.

For quotes and orders see sourcing.md.
