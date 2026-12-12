#!/usr/bin/env python3
"""Parses USDA AMS 'South Dakota Daily Grain Bids' report (AMS_3186) into JSON.

Usage: parse_grain_bids.py <path-to-pdftotext--layout-output.txt> <output.json>
"""
import json
import re
import sys
import datetime


def split_cols(line):
    return re.split(r"\s{2,}", line.strip())


def merge_wrapped_lines(lines):
    """A data row's basis range can wrap mid-value to a bare continuation
    line with no 'Bid' token, e.g. '...-140.00H to -' / '100.00H' on the
    next line -- splice it back into the dangling 'to -' rather than
    tacking it onto the end of the row (which would land after Delivery)."""
    merged = []
    for line in lines:
        if line.strip() and "Bid" not in line and merged:
            prev = merged[-1]
            m = re.search(r"to\s+-\s{2,}", prev)
            if m:
                # splice the wrapped tail into the dangling "to -" gap so the
                # basis range reads whole, e.g. "-140.00H to -100.00H"
                merged[-1] = prev[:m.end()].rstrip() + line.strip() + "  " + prev[m.end():]
            else:
                merged[-1] = prev.rstrip() + " " + line.strip()
        else:
            merged.append(line)
    return merged


def parse_price_range(s):
    """'5.5950-5.6950' -> (5.595, 6.695)-ish; a single value -> (x, x)."""
    parts = [p for p in re.split(r"-(?!$)", s) if p]
    # price values are always positive decimals here; split on the single
    # internal hyphen that separates low/high (not a leading minus sign)
    m = re.findall(r"\d+\.\d+", s)
    nums = [float(x) for x in m]
    if not nums:
        return None, None
    if len(nums) == 1:
        return nums[0], nums[0]
    return nums[0], nums[-1]


def parse_wheat_section(text, heading):
    """Extracts region rows from a 'US #1 Hard Red ... Wheat (Bulk)' block."""
    idx = text.find(heading)
    if idx == -1:
        return []
    block = text[idx:]
    lines = block.split("\n")
    # drop the heading + 'Country Elevators...' + column-header lines
    data_lines = []
    started = False
    for line in lines[1:]:
        if not started:
            if line.strip().startswith("Region/Location"):
                started = True
            continue
        if not line.strip():
            break
        data_lines.append(line)

    rows = []
    for line in merge_wrapped_lines(data_lines):
        # pdftotext sometimes glues a single-word grade (e.g. "Ordinary")
        # to the basis column with just one space when the basis value is
        # wide, breaking the 2+-space column split -- force a gap there.
        line = re.sub(r"(Ordinary)(\s)(-?\d)", r"\1  \3", line)
        cols = split_cols(line)
        if len(cols) < 8:
            continue
        region = cols[0]
        sale_type = cols[1]
        grade_or_protein = cols[2]
        basis = cols[3]
        basis_change = cols[4]
        price = cols[5]
        price_change = cols[6]
        avg_yearago = cols[7]
        price_low, price_high = parse_price_range(price)
        avg_nums = re.findall(r"\d+\.\d+", avg_yearago)
        rows.append({
            "region": region,
            "sale_type": sale_type,
            "grade_or_protein": grade_or_protein,
            "basis": basis,
            "basis_change": basis_change,
            "price_low": price_low,
            "price_high": price_high,
            "price_change": price_change,
            "average": float(avg_nums[0]) if len(avg_nums) > 0 else None,
            "year_ago": float(avg_nums[1]) if len(avg_nums) > 1 else None,
        })
    return rows


def parse_futures(text):
    idx = text.find("Futures Settlements")
    if idx == -1:
        return []
    end = text.find("Coarse", idx)
    block = text[idx:end if end != -1 else idx + 2000]
    out = []
    for line in block.split("\n"):
        line = line.strip()
        if not line or line.startswith("Exchange") or line.startswith("Futures"):
            continue
        tokens = line.split()
        if len(tokens) < 3:
            continue
        exchange, commodity = tokens[0], tokens[1]
        # handle two-word commodities like "White Oats"
        rest = line[len(exchange):].strip()
        rest = rest[len(commodity):].strip() if rest.startswith(commodity) else rest
        if tokens[1] == "White" and len(tokens) > 2 and tokens[2] == "Oats":
            commodity = "White Oats"
            rest = line.split(commodity, 1)[1].strip()
        contracts = re.findall(r"([\d.]+)\s*\(([^)]+)\)", rest)
        out.append({
            "exchange": exchange,
            "commodity": commodity,
            "contracts": [{"month": m, "price_cents_per_bu": float(p)} for p, m in contracts],
        })
    return out


def report_date(text):
    m = re.search(r"Grain Report for (\d{2}/\d{2}/\d{4})", text)
    if m:
        d = datetime.datetime.strptime(m.group(1), "%m/%d/%Y").date()
        return d.isoformat()
    return None


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    with open(in_path, encoding="utf-8") as f:
        text = f.read()

    data = {
        "report_date": report_date(text),
        "fetched_at_utc": datetime.datetime.utcnow().isoformat() + "Z",
        "source": "USDA AMS / SD Dept. of Ag Market News - South Dakota Daily Grain Bids (report 3186)",
        "source_url": "https://www.ams.usda.gov/mnreports/AMS_3186.pdf",
        "futures_settlements": parse_futures(text),
        "hrw_wheat_bids": parse_wheat_section(text, "US #1 Hard Red Winter Wheat (Bulk)"),
        "hrs_wheat_bids": parse_wheat_section(text, "US #1 Hard Red Spring Wheat (Bulk)"),
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"report_date={data['report_date']}")
    print(f"futures rows={len(data['futures_settlements'])}")
    print(f"HRW regions={len(data['hrw_wheat_bids'])}")
    print(f"HRS regions={len(data['hrs_wheat_bids'])}")


if __name__ == "__main__":
    main()
