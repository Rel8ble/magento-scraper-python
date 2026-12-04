# Magento Scraper in Python: products, prices, stock, SKUs and variants from any Magento 2 store as JSON / CSV

Scrape product data from **Magento 2 / Adobe Commerce** stores with Python: give a store domain, a category URL, product URLs, search keywords or a list of SKUs, and get one clean row per product (name, SKU, final and regular price, discount, stock status, options, variants, images, categories). This repo shows how to call the [Magento Scraper & API](https://apify.com/rel8ble/magento-store-products-scraper) on Apify with the official `apify-client`, plus a small **sale and stock monitor** (`example.py`) that turns a store into a price spread, a discount list, an out-of-stock list and a CSV.

> Disclosure: I built this actor; it's a paid tool on Apify ($0.70 per 1,000 products, no start fee). Unofficial: not affiliated with or endorsed by Adobe or Magento.

## Why use it

- **Competitor price monitoring**: schedule a daily run on a rival store and diff `price`, `regularPrice` and `onSale`.
- **Stock checks for a known product list**: pass up to 500 SKUs and read `inStock` / `stockStatus` per product.
- **Sale tracking**: `onSaleOnly` returns only products selling below their regular price, with `discountPercent` and `discountAmount`.
- **Catalog exports**: every product of a store or category, with configurable options and (optionally) each variant's SKU, price and stock.
- No login and no headless browser. Rows removed by your filters are not charged.

## Quick start (Python)

```bash
pip install apify-client
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

run = client.actor("rel8ble/magento-store-products-scraper").call(run_input={
    "storeUrls": ["www.vitamix.com"],
    "searchKeywords": ["blender"],
    "onSaleOnly": True,
    "maxProductsPerStore": 100,
})

for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(row["sku"], row["price"], row["regularPrice"], row["inStock"], row["name"])
```

Get your token in the Apify console under Settings > API & Integrations.

## Quick start (Node.js)

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/magento-store-products-scraper').call({
    storeUrls: ['www.vitamix.com'],
    skus: ['075917', '075958'],
    includeVariants: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'products', items[0]);
```

## Input

| Field | Type | What it does |
|---|---|---|
| `storeUrls` | array | Store domains or homepages (every product), category URLs or product URLs. One per entry. |
| `searchKeywords` | array | One store search per keyword in every store. |
| `skus` | array | Exact SKUs to look up in every store (up to 500). |
| `storeCode` | string | Magento store view code for multi-language or multi-currency stores. |
| `onSaleOnly` | boolean | Only products whose final price is below the regular price. |
| `inStockOnly` | boolean | Only products with stock status `IN_STOCK`. |
| `minPrice`, `maxPrice` | string | Price range in the store currency. |
| `nameKeywords`, `excludeKeywords` | array | Keep or drop products by words in the name. |
| `sortBy`, `sortOrder` | string | `relevance`, `price`, `name` or `position`; `asc` or `desc`. |
| `maxProductsPerStore` | integer | Products to save per store, counted after filters. `0` = every product. |
| `includeVariants` | boolean | Add each child product's SKU, attributes, price and stock for configurable products. |
| `includeDescription` | boolean | Also return the full description as plain text. |

## The sale and stock monitor (`example.py`)

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>        # PowerShell: $env:APIFY_TOKEN="..."

python example.py www.vitamix.com
python example.py www.vitamix.com --keywords blender --on-sale
python example.py www.vitamix.com --skus 067991 075917
python example.py --from-json sample.json   # offline, no token, uses the real sample below
```

It writes `magento_products.csv` and prints, per store: the price spread, how many products are in stock, how many are on sale and the average discount, the products discounted by at least `--min-discount` percent (default 20), and the out-of-stock list.

Real output on `sample.json` (6 rows from a real run of 19 Nov 2026 on two stores):

```
Saved 6 products to magento_products.csv

== lampsplus.com: 3 products ==
price      low 120.00 USD | median 158.00 USD | high 176.00 USD
in stock   0 of 3
on sale    3 of 3, average 18% off

Discounts of 20% or more:
  -21%    223.90 USD ->   176.00 USD  Millennium Lighting Ellmira 1 Light Pendant light

Out of stock:
  028J9  Millennium Lighting Decco 6 Light Pendant light
  029J9  Millennium Lighting Ellmira 1 Light Pendant light
  036J9  Millennium Lighting Olena 1 Light Pendant light

== vitamix.com: 3 products ==
price      low 215.98 USD | median 299.95 USD | high 704.07 USD
in stock   3 of 3
on sale    3 of 3, average 21% off

Discounts of 20% or more:
  -45%    549.95 USD ->   299.95 USD  Certified Reconditioned Alta™ Pro
```

Six rows is a demo, not a market read; run a full store or category for real numbers. Prices and stock above are from 19 Nov 2026 and will have changed.

## Sample output (one row, trimmed)

```json
{
  "storeDomain": "vitamix.com",
  "sku": "Certified Reconditioned Alta Pro",
  "name": "Certified Reconditioned Alta™ Pro",
  "type": "configurable",
  "url": "https://www.vitamix.com/default/certified-reconditioned-alta-pro",
  "price": 299.95,
  "regularPrice": 549.95,
  "onSale": true,
  "discountPercent": 45.46,
  "discountAmount": 250,
  "currency": "USD",
  "inStock": true,
  "stockStatus": "IN_STOCK",
  "categories": ["All Blenders", "Blenders", "Certified Reconditioned Series", "Shop"],
  "configurableOptions": [{ "name": "Swatch Color", "code": "color", "values": ["Black", "White"] }],
  "variantCount": 2,
  "variants": [
    { "sku": "075917", "attributes": "color: Black", "price": 299.95, "regularPrice": 549.95, "inStock": true },
    { "sku": "075958", "attributes": "color: White", "price": 299.95, "regularPrice": 549.95, "inStock": true }
  ],
  "scrapedAt": "2026-11-19T02:46:05.930Z"
}
```

The full rows are in `sample.json`.

## Price and limits

- $0.70 per 1,000 products saved, no start fee. Products removed by your filters and failed requests are not charged.
- Works on stores running Magento 2 / Adobe Commerce with the storefront GraphQL API at `/graphql` (on by default in Magento 2.3+); stores that switched it off, sit behind bot protection or bar `/graphql` in robots.txt return no rows and are not charged.
- The actor follows each store's robots.txt Crawl-delay.

## Links

- Actor on Apify Store: https://apify.com/rel8ble/magento-store-products-scraper
- All my scrapers as MCP tools: https://github.com/Rel8ble/rel8ble-scrapers-mcp

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble

## License

MIT (this example code). The actor itself is a paid tool on Apify.
