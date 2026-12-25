# Stage 10: Operate

Add records when they are needed: `add <project> stock`, `shipments`, `tickets`, `changes`.

## Stock
Every movement is a row: received, released (passed inspection), reserved, shipped, returned, scrapped. Only `released` stock can be sold. Track serial or batch numbers from the first unit, otherwise a fault means recalling everything. Reorder point = daily sales x supplier lead time in days + safety stock; hardware lead times are months, so check weekly.

## Shipping
Weigh and measure the packed box. Couriers charge the larger of actual and volumetric weight (ask for the divisor). Lithium batteries need the right mark, packing and paperwork, and some services refuse them. Ship only paid orders, once each: check the order isn't already shipped before booking. "Shipped" means the courier has scanned it.

## Support
Ask for serial, firmware version, what happened, photo. Safety first: heat, smoke, swelling, shock or injury means stop using it, tell the user at once, and consider pausing sales. Don't walk a customer through opening a battery or mains product. Refunds and replacements need approval unless the user has set a written policy with limits. Keep only the personal data you need.

## Learn and improve
Each month: return rate, top 3 complaints, cost per unit actual against plan, stock cover. Group tickets by cause, not symptom. Fix by a numbered change: reason, affected files, test, new revision, which serial numbers have it. Never change a shipped design silently, and check whether the change affects a certificate.

In the EU, connected products also carry duties to report exploited vulnerabilities and to provide security updates. Check test-comply-manufacture.md.
