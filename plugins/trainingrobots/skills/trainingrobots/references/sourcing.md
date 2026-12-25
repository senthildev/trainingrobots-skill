# Stage 5: Source

Covers parts, boards, enclosures and printed boxes.

## Pick the right kind of request
| | Budgetary RFQ | Firm RFQ |
|---|---|---|
| When | Concept stage, no drawings yet | Design released for this revision |
| Purpose | Is this affordable, and by whom? | A price you can order against |
| Attach | Block diagram, size, part count, key parts | Gerbers, BOM, positions, drawings, test spec |
| Template | `add <project> rfq-budgetary --as rfq-budgetary-S1` | `add <project> rfq-firm --as rfq-firm-S1` |

Send every supplier the same facts, so answers can be compared. Default to 3 suppliers; if the user names a number, use theirs. Share confidential files only after a non-disclosure agreement if the user wants one. You draft; the user approves sending.

## Suppliers
`add <project> suppliers`. Status is `found`, `checked` or `approved`. A directory listing or the supplier's own website makes it `found`, no more. `checked` needs evidence: legal name and registration (GST number in India), factory address, relevant certificates seen, a reference or sample.

## Parts
- Buy from authorised distributors. Marketplace chips are a counterfeit risk; if there is no other source, plan incoming tests.
- Record maker's exact part number including package suffix, stock, minimum order, price break at the real quantity, lead time, date.
- Order spares for assembly loss: a few percent on small cheap parts, a few pieces on expensive ones. Ask the assembler for its own figure.
- Long-lead or single-source parts decide the schedule. List them first.
- Substitutions need an engineering decision in decisions.md, even when the assembler suggests one.

## Comparing quotes
`add <project> quotes`. Compare **landed** cost per good unit: price, setup, stencil, tooling, parts, testing, freight, insurance, customs duty, non-recoverable tax, expected rejects. Then lead time, payment terms, defect terms, who owns tooling, quote expiry. When importing into India, get the HS code and duty rate confirmed by a customs broker.

## Before an order
Same revision on every file, gate passed, approval recorded (approvals.md), quote not expired, delivery address and payment terms confirmed by the user. Start with samples. Pay for a production run only after approving a first article in writing.

## On arrival
Count, inspect a sample against the drawing, photograph defects, test before paying the balance if terms allow. Record in orders.csv as `received`.
