# Stage 9: Sell

## Order of channels
For a first run, sell direct first (own store): better margin, customer contact, faster learning. Add a marketplace when stock, returns and reviews are under control. Each channel changes net price, so recalculate the margin per channel.

## Net price worksheet
Retail, minus GST/VAT, minus channel commission and fixed fees, minus payment fee = net price. Delivery, returns and warranty are costs: they already have rows in costs.csv, so don't deduct them here as well. Look fees up on the channel's current fee page and note the date.

## Shopify listing
`add <project> shopify-listing`. Fill it from claims.csv and requirements.md, never from memory. If a figure such as accuracy isn't proven, leave the line out or give the component maker's figure and say that is what it is. Good practice:
- Title: product name plus what it is, under about 70 characters
- First two lines: the user's problem and the result. Then 3 to 5 benefits, each with its supporting spec
- Specs table, box contents, what is **not** included, compatibility (Wi-Fi band, phone versions), warranty, returns
- Images in this order: hero, in use, scale, ports, box contents, size drawing. Alt text describes the image
- Shipping weight and size come from the packed box, not the product

If a Shopify connector is available, create the product as a **draft** after approval, then show the user the preview. Publishing, price changes and preorders each need their own approval and the launch gate. Never enter stock that hasn't been received and released.

## Marketplaces (Amazon, Flipkart and others)
`add <project> marketplace-listing`. Check the current category rules, required certificates, image rules and barcode requirement on the seller site first. Typical needs in India: GST registration, BIS details where the category requires them, and the Legal Metrology declarations shown online, including country of origin.

## Before taking money
Launch gate passed; delivery date you can defend; refund and warranty terms published; support contact working; customer data handled under the applicable privacy law. Preorders are a debt to customers: say what happens if you are late.
