"""Price assembled references from the dated public catalog and report shortfalls."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def estimate(assembly, count):
    catalog = {row["LCSC"]: row for row in rows(ROOT/"engineering/sourcing/jlcpcb-2026-12-06.csv")}
    totals = Counter()
    parts, service = Decimal(0), Decimal(0)
    print("Boards | placements | BOM USD per set | setup plus stencil USD per lot")
    for board in ("core_board", "extension_audio", "handset_adapter", "donor_bench"):
        usage = Counter()
        for row in rows(assembly/board/"BOM.csv"):
            usage[row["LCSC Part #"]] += len(row["Designator"].split(","))
        positions = rows(assembly/board/"CPL.csv")
        assert sum(usage.values()) == len(positions)
        subtotal = sum(q*Decimal(catalog[k]["Single-unit USD"]) for k,q in usage.items())
        sides = {p["Layer"] for p in positions}
        setup = (Decimal("51.12")+Decimal("16.42")) if len(sides)==2 else (Decimal("25.56")+Decimal("8.21"))
        print(f"{board} | {len(positions)} | {subtotal:.2f} | {setup:.2f}")
        service += setup
        parts += subtotal
        totals.update(usage)
    print(f"Components for {count} sets: USD {parts*count:.2f}; setup plus stencils: USD {service:.2f}.")
    for code, each in sorted(totals.items()):
        needed, available = each*count, int(catalog[code]["Catalog stock"])
        if needed > available:
            print(f"{code}: {catalog[code]['MPN']}, require {needed}, observed {available}, short {needed-available}.")
    print("Unit catalog prices, no attrition. Additional services, PCBs, freight and external items are in COSTING.md.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("assembly", type=Path)
    cli.add_argument("--count", type=int, default=5)
    opts = cli.parse_args()
    if opts.count < 1:
        cli.error("--count must be positive")
    estimate(opts.assembly, opts.count)
