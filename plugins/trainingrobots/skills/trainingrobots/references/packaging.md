# Stage 7: Packaging

Packaging has four jobs: survive shipping, sell or explain the product, carry legally required information, and set up a good first use. An online-only product needs the first more than shelf appeal.

## Steps
1. **Facts**: final product size and weight, contents list, sales channel, target countries, battery, quantity, budget per box.
2. **Structure**
   - Folding carton (300 to 400 gsm board): light, cheap, good for retail; ship inside an outer box
   - Corrugated mailer (E-flute): ships by itself; best default for direct sales
   - Rigid box: premium, costly, bulky freight
   - Insert: moulded pulp or folded card before foam, for cost and recycling
3. **Dieline**: for a folding carton make a first version with
   `python3 <skill>/scripts/dieline.py --length 90 --width 40 --height 120 --out <folder>/06-packaging/dieline.svg`
   It prints the text-safe box of every panel, including the base, for placing artwork. Dimensions are the internal space needed, including the insert. Print at 100%, cut, fold and test with the real product. The carton supplier's own dieline replaces it for production because board and machine allowances differ.
4. **Artwork** on a layer above the dieline
   - Front: brand, product name, one-line benefit, honest product image
   - Back or side: 3 features, what's in the box, requirements ("needs 2.4 GHz Wi-Fi", "charger not included"), app QR code
   - Base: legal block, barcode, serial/batch label area
   - 3 mm bleed, text at least 3 mm inside creases and cuts, CMYK or named spot colours, text converted to outlines, images 300 dpi. Keep cut/crease lines on a non-printing spot layer
   - Barcode: dark bars on a light background with quiet zone. Numbers come from GS1; never invent one
5. **Legal block**: build it from the market list. Common items: maker/importer name and address, model, origin, electrical rating, required marks, recycling and battery symbols, warnings, support contact. For Indian retail also check quantity, MRP inclusive of taxes, month/year and consumer-care details. Leave a labelled placeholder for any mark not yet earned.
6. **Inside**: quick-start card with 3 to 5 pictured steps, safety sheet, warranty/support route. Put what users need first on top.
7. **Test**: drop the packed box (corners, edges, faces) following the carrier's or ISTA procedure, shake, then check the product works. Record in test-plan.csv.
8. **Print handoff**: PDF/X from the supplier's dieline, colour targets, board and finish, quantity, and a physical proof signed off by the user before the run.

Every sentence on the box counts as a claim: add it to claims.csv first. Environmental wording such as "eco-friendly" needs specific proof; prefer facts like "carton made from 90% recycled board" with supplier evidence.

Record choices in `06-packaging/packaging-spec.md`.
