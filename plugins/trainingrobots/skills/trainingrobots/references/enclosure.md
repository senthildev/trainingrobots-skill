# Stage 3: Enclosure

## Inputs
Board STEP file (or outline, holes, component heights), battery and connector sizes from datasheets, button/LED/sensor positions, environment and drop requirements, planned process and quantity.

## Pick the process by quantity
- 1 to 50: FDM or SLA printing. 50 to about 1000: MJF/SLS printing, vacuum casting, CNC or a customised stock case. Above that: compare injection moulding, with tooling cost spread over the run. Get quotes; the crossover moves with size and complexity.
- An off-the-shelf case with machined openings is often the fastest first product.

## Design rules (starting points; the supplier's guide wins)
| | FDM print | Injection moulding |
|---|---|---|
| Wall | 2 mm | 1.5 to 2.5 mm, uniform |
| Clearance between parts | 0.3 to 0.4 mm | 0.1 to 0.2 mm |
| Draft | none | 1 degree or more, extra for texture |
| Ribs | any | 50 to 60% of wall |
| Screws | heat-set inserts | bosses, 50 to 60% wall, off the outer wall |

- Board to wall: at least 0.5 mm plus tolerance. Allow for solder, wires and cable bend radius.
- Lithium pouch cells swell: leave the space the cell maker specifies, no sharp edges or screws near the cell.
- Keep metal, batteries and conductive paint out of the antenna zone.
- Temperature sensors need airflow and distance from heat sources, otherwise they measure the product.
- Waterproof ratings (IP) need a sealing concept from the start and a real test.
- Plan assembly order, screw access, the compliance label area and repair.

## Method (FreeCAD)
1. Export the board: `kicad-cli pcb export step -o board.step board.kicad_pcb`. Without a board yet, use its planned outline, holes and tallest part.
2. For a rectangular board, start with the bundled generator:
   ```bash
   /Applications/FreeCAD.app/Contents/Resources/bin/python <skill>/scripts/enclosure.py \
     --length 60 --width 40 --above 10 --below 4 --hole 4,4 --hole 56,36 \
     --opening front,30,0,10,4 --board-step board.step --out <folder>/02-enclosure
   ```
   Coordinates are mm from the board's lower-left corner. An opening is side, centre along that side, height above the board's top face, width, height. It writes an editable `case.FCStd`, STEP for suppliers and STL for printing, and prints PASS/FAIL fit checks. Fix any FAIL and read each CHECK line.
   It is a prototype case for 3D printing: no draft, seals, snap fits, battery bay or display window. The lid posts sit beyond the left and right ends of the board, so put USB and similar connectors on the front or back.
3. For anything else, write a FreeCAD Python script with dimensions as named values at the top: block out battery, board and connectors as solids, then shell, split line, bosses, openings. Copy the generator's checks (closed solid, no overlap with board or lid, STEP reads back, STL watertight). Import FreeCAD before other modules, because loading it clears names defined earlier.
4. A clear overlap check covers only the parts present in the STEP file. Components without a 3D model are invisible to it, so list them and check their heights by hand. Plugs and cables need room too.
5. Look at it: open `case.FCStd` in FreeCAD, or render the STL files in Blender with the lid lifted.
6. Export STEP for suppliers, STL or 3MF for printing. Tell the user the orientation, material and settings.
7. Print, assemble with a real board, record measured fit problems in decisions.md, revise.

If the user chooses Fusion, follow the same order with its connector, in a new design.

Render from the same model used for manufacturing, so marketing images match the product.
