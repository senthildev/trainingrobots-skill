# Stage 2: Electronics

## Order of work
1. **Block diagram**: power, MCU, radio, sensors, storage, user interface, connectors, protection. Label rails with voltage and peak current, and buses with voltage level.
2. **Power budget** before choosing a battery or regulator. For each load and each mode: current x duty. Battery life = usable capacity / average current. Use 70 to 80% of rated capacity to allow for ageing, cold and cutoff voltage. Check radio transmit peaks separately, as average current hides brown-outs.
3. **Parts.** Choose the ones that constrain the rest first: radio/MCU, battery and charger, sensor, display, connector. For each record MPN, datasheet link, stock, price breaks, lifecycle and an alternative. Prefer active parts with several distributors and packages the chosen assembler can place.
4. **Pin map**: a table of MCU pin, net, function, boot-strap restrictions, default state. Check strapping pins, input-only pins and ADC conflicts against the datasheet. This file is shared with firmware.
5. **Schematic**, then ERC. 6. **Layout**, then DRC. 7. **Review**. 8. **Fabrication files**.

## What can be generated
Reliable: block diagram, calculations, part comparison, pin map, connection table (net by net), design review, BOM, factory files from a finished board. Less reliable: writing KiCad schematic files directly. If you do, use symbols that exist in the installed libraries, keep to a small sheet, run ERC and render it for inspection. Board layout of RF, switching regulators or dense parts needs an engineer working in KiCad; provide placement and routing rules, and never describe an unrouted or unreviewed board as ready to order.

## Review checklist
- Every IC: decoupling at each supply pin, unused inputs tied, enable and reset defined, exposed pad connected
- Regulators: input/output capacitor values at DC bias, dropout, heat at worst-case current
- USB-C sink: separate 5.1 k pull-down on CC1 and CC2, ESD protection, correct D+/D- pairing
- Lithium cell: charge current within cell limit, protection circuit, thermistor where charging can happen hot or cold, polarity marked
- I2C: pull-ups present once, addresses unique; level shifting between rails
- External connectors: ESD and overcurrent protection, reverse polarity
- Radio: follow the module maker's keep-out and ground rules; antenna away from metal, battery and hand
- Programming and test: SWD/UART/USB access, test points on every rail and key bus, serial number location
- Mechanical: mounting holes, connector positions, board outline and height limits agreed with enclosure
- Mains: isolation, creepage, clearance, fuse. Stop and require a qualified engineer

## KiCad commands
`K` is the kicad-cli path printed by `doctor`.
```bash
"$K" sch erc --exit-code-violations --format json -o erc.json board.kicad_sch
"$K" pcb drc --exit-code-violations --schematic-parity --format json -o drc.json board.kicad_pcb
"$K" sch export pdf -o schematic.pdf board.kicad_sch
"$K" sch export bom --fields 'Reference,Value,Footprint,MPN,Manufacturer,QUANTITY,DNP' --group-by 'Value,Footprint,MPN' -o kicad-bom.csv board.kicad_sch
"$K" pcb export gerbers -o fab/ board.kicad_pcb
"$K" pcb export drill -o fab/ board.kicad_pcb
"$K" pcb export pos --format csv --units mm -o fab/positions.csv board.kicad_pcb
"$K" pcb export step -o board.step board.kicad_pcb      # hand to enclosure stage
"$K" pcb render --side top -o board-top.png board.kicad_pcb
```
Save `erc.json` and `drc.json` next to the design files in `01-electronics`: the prototype gate reads them, and rejects reports that are missing, older than the design or contain errors. Run `--help` if an option is rejected, since options change between versions. Explain any excluded ERC/DRC item rather than hiding it.

## BOM and cost
At concept stage, group small parts in one `MISC` row with MPN `UNVERIFIED`. Before the prototype gate, replace it with one row per real part, resistors and capacitors included, because the assembler needs every part number.

Fill `04-bom/bom.csv` from the schematic. Set `price_basis` to `quote`, `list` or `estimate`. Then fill `costs.csv` with assembly, PCB, enclosure, packaging, test time, freight, duty and one-time costs. All in one currency, with one `cost_<quantity>` column per quantity in both files. Set the target with `set <project> cost_ceiling 2400` and what the company keeps per sale (retail minus tax and channel fees) with `set <project> net_price 3400`. Then run `cost <project>`.
