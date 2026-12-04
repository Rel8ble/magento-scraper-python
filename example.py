"""Magento sale and stock monitor: which products in a Magento 2 / Adobe Commerce store are on sale or out of stock?

Runs the rel8ble/magento-store-products-scraper actor on Apify (or reads a saved JSON file),
writes every product to magento_products.csv and prints, per store:
  - product count, price spread (low / median / high) and how many are in stock
  - how many are on sale and the average discount
  - the deepest discounts (regular price -> final price)

Examples:
  python example.py www.vitamix.com
  python example.py www.vitamix.com --keywords blender --on-sale
  python example.py www.vitamix.com --skus 067991 075917
  python example.py --from-json sample.json        # offline, no token needed
"""

import argparse
import csv
import json
import os
import statistics
import sys
from collections import defaultdict

ACTOR_ID = "rel8ble/magento-store-products-scraper"
CSV_FIELDS = [
    "storeDomain", "sku", "name", "type", "price", "regularPrice", "onSale",
    "discountPercent", "currency", "inStock", "stockStatus", "variantCount",
    "rating", "reviewCount", "url",
]


def run_actor(args):
    from apify_client import ApifyClient  # pip install apify-client

    token = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>")
    if token.startswith("<"):
        sys.exit("Set APIFY_TOKEN (Apify console > Settings > API & Integrations).")
    run_input = {"storeUrls": args.stores, "maxProductsPerStore": args.max_products}
    if args.keywords:
        run_input["searchKeywords"] = args.keywords
    if args.skus:
        run_input["skus"] = args.skus
    if args.on_sale:
        run_input["onSaleOnly"] = True
    if args.in_stock:
        run_input["inStockOnly"] = True

    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def money(v, cur):
    return "-" if v is None else f"{v:,.2f} {cur or ''}".strip()


def report(rows, min_discount):
    by_store = defaultdict(list)
    for r in rows:
        by_store[r.get("storeDomain") or "?"].append(r)
    for store, items in sorted(by_store.items()):
        cur = next((r.get("currency") for r in items if r.get("currency")), "")
        prices = [r["price"] for r in items if isinstance(r.get("price"), (int, float))]
        in_stock = sum(1 for r in items if r.get("inStock"))
        sale = [r for r in items if r.get("onSale") and r.get("discountPercent")]
        print(f"\n== {store}: {len(items)} products ==")
        if prices:
            print(f"price      low {money(min(prices), cur)} | median {money(statistics.median(prices), cur)} | high {money(max(prices), cur)}")
        print(f"in stock   {in_stock} of {len(items)}")
        if sale:
            avg = sum(r["discountPercent"] for r in sale) / len(sale)
            print(f"on sale    {len(sale)} of {len(items)}, average {avg:.0f}% off")
        else:
            print(f"on sale    0 of {len(items)}")
        deep = sorted((r for r in sale if r["discountPercent"] >= min_discount), key=lambda r: -r["discountPercent"])
        if deep:
            print(f"\nDiscounts of {min_discount}% or more:")
            for r in deep[:20]:
                print(f"  -{r['discountPercent']:.0f}%  {money(r.get('regularPrice'), cur):>12} -> {money(r.get('price'), cur):>12}  {(r.get('name') or '')[:60]}")
        out = [r for r in items if r.get("inStock") is False]
        if out:
            print("\nOut of stock:")
            for r in out[:20]:
                print(f"  {r.get('sku')}  {(r.get('name') or '')[:60]}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("stores", nargs="*", help="store domains, category URLs or product URLs")
    p.add_argument("--keywords", nargs="*", help="store search keywords")
    p.add_argument("--skus", nargs="*", help="exact SKUs to look up")
    p.add_argument("--on-sale", action="store_true", help="only products below their regular price")
    p.add_argument("--in-stock", action="store_true", help="only products in stock")
    p.add_argument("--max-products", type=int, default=100, help="products per store (default 100)")
    p.add_argument("--min-discount", type=float, default=20, help="list discounts of at least this percent (default 20)")
    p.add_argument("--from-json", help="read products from a JSON file instead of running the actor")
    p.add_argument("--csv", default="magento_products.csv")
    args = p.parse_args()

    if args.from_json:
        with open(args.from_json, encoding="utf-8") as f:
            rows = json.load(f)
    elif args.stores:
        rows = run_actor(args)
    else:
        p.error("give at least one store, or --from-json FILE")

    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} products to {args.csv}")
    report(rows, args.min_discount)


if __name__ == "__main__":
    main()
