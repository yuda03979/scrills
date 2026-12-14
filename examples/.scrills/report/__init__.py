"""Use pick_list() with any iterable of orders, or main() with two file paths."""

import argparse
import sys
from collections import Counter

from scrills import jsonl, tables


def pick_list(orders, catalog):
    """Sum quantities by product and order the resulting rows by bin, then SKU."""
    counts = Counter()
    for order in orders:
        sku, quantity = order["sku"], order["quantity"]
        if type(quantity) is not int or quantity < 1:
            raise ValueError(f"{sku}: expected a positive integer quantity")
        if sku not in catalog:
            raise ValueError(f"unknown product: {sku}")
        counts[sku] += quantity
    return [
        {"bin": catalog[sku]["bin"], "sku": sku, "item": catalog[sku]["item"], "quantity": counts[sku]}
        for sku in sorted(counts, key=lambda sku: (catalog[sku]["bin"], sku))
    ]


def main():
    """Print a CSV picking list for a JSON Lines order file and a CSV catalog."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("orders")
    parser.add_argument("catalog")
    args = parser.parse_args()
    rows = pick_list(jsonl.records(args.orders), tables.index(args.catalog, "sku"))
    tables.write(rows, ["bin", "sku", "item", "quantity"], sys.stdout)
