# TrainingRobots

**From idea to physical product.** A Claude skill for people building a gadget, sensor, wearable or other electronic device. (It doesn't train robots.)

It helps Claude work through requirements, parts and cost, KiCad boards, FreeCAD cases, firmware, testing, certification, supplier quotes, packaging, marketing and online sales, while keeping one set of project facts.

## Install

In Claude Code:

```bash
claude plugin marketplace add senthildev/trainingrobots-skill
claude plugin install trainingrobots@trainingrobots-skill
```

In the Claude app: zip the folder `plugins/trainingrobots/skills/trainingrobots`, then use Customize > Skills > Add > Upload skill.

## Try it

> Use TrainingRobots to develop a USB-powered desk air monitor for home offices in India, retail about Rs 4,999, first batch 50, budget Rs 2 lakh. Take me to a concept I can review.

## What it includes

- **Project setup** with templates and starter rule lists for India, the EU, the UK and the US
- **Costing**: unit cost, margin, break-even, and a warning when the first run exceeds the budget
- **Gates** at concept, prototype, production and launch that list what is still open
- **Approvals** tied to one action, supplier, amount and set of files, with an expiry
- **Generators** for a simple 3D-printable case and a folding-carton template

## Needs

Python 3.9 or later. Optional: KiCad, FreeCAD, Blender and Inkscape. Tested on macOS.

## Limits: please read

- It doesn't replace a qualified engineer, an accredited test lab or legal advice. Batteries, mains voltage, medical, child and body-worn products need professional review before anyone uses them.
- A passed gate means the paperwork is complete, not that the product is safe or legal to sell.
- Rule lists are starting points and may be incomplete or out of date. Check the regulator's site.
- Approvals are a record Claude is told to follow. They can't technically block another tool from acting.
- Case and box generators make prototypes, not production tooling.
- So far it has been tried on sample projects, not on a product taken all the way to market.

## Privacy

The scripts work on files in your project folder, make no network requests and collect nothing. Claude and any connectors you use have their own privacy terms.

## Tests

`python3 -m unittest discover -s tests`

## Licence

MIT. See [LICENSE](LICENSE).
