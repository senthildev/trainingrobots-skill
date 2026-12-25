# Live connections

First look at the tools this session really has. A service named here is not connected until its tools appear.

| Need | Options (directory checked 26 Dec 2026, so check again) |
|---|---|
| Online store | Shopify connector for Claude: products, orders, inventory |
| Payments in India | Razorpay connector: read payments, orders, links |
| Email to suppliers | Gmail connector: draft first, send after approval |
| Artwork and decks | Canva, Gamma, Google Slides connectors |
| Product images | Blender connector or Blender's command line |
| Part prices and stock | No connector found. Distributors such as DigiKey, Mouser and Nexar offer developer APIs; until one is set up, use web search and record link and date |
| Boards and assembly | No connector found. Prepare the files; the user uploads them |
| Couriers in India | No connector found. The user books, or a developer builds one from the courier's official API |

## Building a missing one
Start with read-only (prices, stock, tracking): most of the value, little risk. Before allowing any write action, put the control in the connection's own code, because instructions alone can be got around:
- keys in a secret store, narrowest permission, sandbox account first
- the server refuses a purchase or publish without a valid approval ID, amount and file hash
- a spending cap per order and per day
- one request key per order, so a retry can't buy twice
- a log of every request and response

Never fall back to driving a website with the user's login to get round a missing API.
