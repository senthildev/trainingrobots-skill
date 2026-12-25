# TrainingRobots

**From idea to physical product.** TrainingRobots helps Claude develop, cost, source, test, package and sell an electronic product, while keeping every fact about it in one project folder. (It doesn't train robots.)

It's for makers, startups and small companies building a gadget, sensor, wearable or connected device.

## Install in Claude Code

```
/plugin install trainingrobots --marketplace senthildev/trainingrobots-skill
```

## Try these

> Use TrainingRobots to develop a USB-powered desk air monitor for home offices in India, retail about Rs 4,999, first batch 50, budget Rs 2 lakh. Take me to a concept I can review.

> Use TrainingRobots to work out the unit cost, margin and break-even for my product at 100, 500 and 2,000 units from this parts list.

> Use TrainingRobots to draft a quote request for two PCB assembly suppliers. Don't send anything.

> Use TrainingRobots to tell me what is still open before I can launch, and draft my Shopify listing.

## What it does

- **Define:** numbered requirements, cost target, biggest risks, and starter certification questions for India, the EU, the UK and the US
- **Design:** guidance for KiCad electronics, FreeCAD cases and firmware, plus a simple 3D-printable case generator
- **Cost:** unit cost, margin, break-even, and a warning when the first run is over budget
- **Source:** supplier records, quote requests and quote comparison
- **Prove:** test plan, compliance table and evidence for every public claim
- **Package and sell:** box template, artwork guidance, launch copy, and Shopify and marketplace listing drafts
- **Operate:** stock, shipment, support and change records

Checks at concept, prototype, production and launch list what is still open.

## You stay in control

Claude is instructed to ask before any order, payment, upload, message to a supplier, or publication. Each approval covers one action, recipient, amount and set of files, and expires. A budget is treated as a limit, not as permission to spend.

These approvals are records that Claude is told to follow. They can't technically block another tool from acting.

## Limits

- It doesn't replace a qualified engineer, an accredited test lab or legal advice. Products with batteries, mains voltage, medical or child use, or worn on the body need professional review before anyone uses them.
- Passing a check means the paperwork is complete, not that the product is safe or legal to sell.
- Certification lists are starting points and may be incomplete or out of date. Check the regulator's site.
- The case and box generators make prototypes, not production tooling.
- So far it has been tried on sample projects, not on a product taken all the way to market.

## What it runs, stores and sends

- **Runs:** the Python scripts in this plugin, when Claude calls them. Claude may also run KiCad, FreeCAD, Blender or Inkscape if you have them. The plugin installs nothing.
- **Stores:** plain text files in the project folder you choose. These can include names or contact details you add, such as a supplier contact or who gave an approval. They stay until you delete them.
- **Sends:** nothing. The scripts make no network requests, and the plugin includes no connectors, tracking or analytics.
- **Other services:** Claude may search the web, or use connectors you have added yourself, such as Shopify or Gmail. Those have their own privacy terms, as does Claude.

## Requirements

Claude must be able to run Python 3.9 or later. KiCad, FreeCAD, Blender and Inkscape are optional and are used only where installed. Tested in Claude Code on macOS.

## Troubleshooting

- **Something seems missing:** ask Claude to run the TrainingRobots `doctor` command, which lists the programs it can find.
- **"No project.json":** the project hasn't been set up. Ask Claude to create it.
- **An approval stopped working:** the files or revision changed, or it expired. Ask for a new one.
- **No cost forecast:** some prices are blank. Ask Claude which ones.

## Support

Report problems at [github.com/senthildev/trainingrobots-skill/issues](https://github.com/senthildev/trainingrobots-skill/issues). For a security problem, open an issue asking for a private contact and leave out the details.

## Licence

MIT. See the LICENSE file.
