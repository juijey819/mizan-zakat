"""Seed active commodity benchmark prices (retrieved Dec 2026 + 7-day validity) into the live SQLite store."""

import argparse
import json

from zakat.price_store import seed_retrieved_market_prices


def main():
    parser = argparse.ArgumentParser(description="Seed Mizan market_prices table with retrieved Dec 2026 prices.")
    parser.add_argument("--if-empty", action="store_true", help="Only insert commodities missing an active row.")
    args = parser.parse_args()
    summary = seed_retrieved_market_prices(only_if_empty=args.if_empty)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
