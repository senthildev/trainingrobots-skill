# Stage 1: Define

Goal: enough clarity that a wrong product gets killed on paper.

## Steps
1. **Problem and user.** One sentence: who, in what situation, struggles with what, and what they do today. If the user has evidence (interviews, orders, returns) cite it; if not, mark it `[ASSUMPTION]` and suggest the cheapest test.
2. **Competitors.** Find 3 to 5 real products. Record price, key specs, box contents, common complaints in reviews, and links with dates. Complaints are the best source of requirements.
3. **Requirements.** Number them. Each needs a figure, a condition and a check.
   - Weak: "long battery life"
   - Strong: "R4: at least 7 days per charge, one reading every 5 min, 25 C. Verify: current profile plus full discharge on 3 units"
   Cover function, power, size and weight, environment (temperature, water, drops), interfaces, radio, safety, privacy, lifetime, repair and disposal.
4. **Cost target, backwards from price.** Start at retail excluding sales tax, subtract retailer or marketplace margin, warranty and returns, shipping, then the company's gross margin. What is left is the landed unit cost ceiling. Record it with `set <project> cost_ceiling`, and convert supplier quotes to it with the rate and date. The ceiling is compared with landed cost before one-time costs; always quote the total including them too, since on a small run they can be a third of it. If the user gives no gross margin, start with 40% marked `[ASSUMPTION]`, and look up the channel's real fees. As a rough check, retail is often 3 to 5 times landed cost for direct sales and more through retailers. Treat this as a sanity check, not a rule.
5. **Rules by country.** `init --markets` fills `05-test/compliance.md` with questions for IN, EU, UK and US. Answer each from the regulator's site (see test-comply-manufacture.md); the list is a starting point and may be incomplete. Decide whether the intended use makes it a medical device: that depends on what the maker claims it does, so marketing wording alone can change the category.
6. **Risks.** List the 3 assumptions most likely to kill the product, each with the cheapest experiment. Do those first.

## Architecture options
Offer 2 or 3 genuinely different approaches (for example certified module on a simple board, chip-down design, or an off-the-shelf board in a custom case). Compare unit cost, one-time cost, time, certification burden and risk. Recommend one. For first runs under a few thousand units, a pre-certified radio module usually beats a chip-down radio because it avoids RF design and shortens testing.

## Deliverables
requirements.md, decisions.md, compliance.md first pass, cost ceiling and net price set, a one-page `00-brief/concept-summary.md` for the user to review. Put the block diagram and power budget in `01-electronics/architecture.md`.

Check one-time costs against the first run early. Certification and tooling spread over a few hundred units can cost more than the product itself, and that is a finding to lead with.
