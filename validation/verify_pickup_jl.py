#!/usr/bin/env python3
"""Check LaDe-P Jilin analytical evidence against the ORIGINAL pickup_jl.csv.

Usage: python validation/verify_pickup_jl.py /path/to/pickup_jl.csv
Python 3.9+ standard library; no data download or project writes.
"""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median
import argparse
import csv
import hashlib
import json
import re


def parse_source_time(value):
    # The source omits the year. 2000 is a technical anchor, not an observed year.
    return datetime.strptime("2000-" + value.strip(), "%Y-%m-%d %H:%M:%S")


def rate(counts):
    n, late = counts
    return (100.0 * late / n) if n else float("nan")


def main(csv_path):
    manifest = json.loads((Path(__file__).parent/'release_manifest.json').read_text())
    digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if digest != manifest['source_csv_sha256']:
        raise AssertionError('Source SHA-256 differs from the published snapshot: ' + digest)
    print('PASS | Original CSV SHA-256: ' + digest)
    total = [0, 0]
    region = defaultdict(lambda: [0, 0])
    regional_late_days = defaultdict(set)
    regional_observed_days = defaultdict(set)
    monthly = defaultdict(lambda: [0, 0])
    delays = []
    unique_ids = set()
    audit = Counter()
    aoi_regions = defaultdict(set)
    groups = defaultdict(lambda: [0, 0])
    severity = Counter()
    # Keep AOI-specific and courier-day groupings restricted to the selected case.
    cluster = [0, 0]
    r122_jul5 = [0, 0]
    courier_day = [0, 0]
    courier_aoi22630 = [0, 0]
    courier_other_aois = [0, 0]
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"order_id", "region_id", "courier_id", "aoi_id", "pickup_time", "time_window_end"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Source CSV missing required fields: " + str(required - set(reader.fieldnames or [])))
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'Malformed row at line {reader.line_num}')
            oid = row["order_id"]
            unique_ids.add(oid)
            r = int(row["region_id"])
            courier = int(row["courier_id"])
            aoi = int(row["aoi_id"])
            pickup = parse_source_time(row["pickup_time"])
            deadline = parse_source_time(row["time_window_end"])
            start = parse_source_time(row['time_window_start'])
            accept = parse_source_time(row['accept_time'])
            audit['equal_deadline'] += pickup == deadline
            audit['early'] += pickup < start
            audit['accept_after_end'] += accept > deadline
            for prefix in ('accept', 'pickup'):
                values = [row[prefix+'_gps_'+x].strip().lower() for x in ('time','lng','lat')]
                audit[prefix+'_gps_missing'] += all(v in ('', 'nan') for v in values)
            aoi_regions[aoi].add(r)
            delta = (pickup - deadline).total_seconds() / 60
            islate = int(delta > 0)
            day = pickup.strftime("%m-%d")
            month = pickup.month
            groups[(courier, day)][0] += 1
            groups[(courier, day)][1] += islate
            total[0] += 1
            total[1] += islate
            region[r][0] += 1
            region[r][1] += islate
            monthly[(None, month)][0] += 1
            monthly[(None, month)][1] += islate
            monthly[(r, month)][0] += 1
            monthly[(r, month)][1] += islate
            regional_observed_days[r].add(day)
            if islate:
                if delta != int(delta):
                    raise AssertionError("Unexpected partial-minute delay")
                delays.append(int(delta))
                severity[next((i for i, limit in enumerate((60,120,300,720,1440)) if delta < limit), 5)] += 1
                regional_late_days[r].add(day)
            if r == 122 and day in {"07-04", "07-05", "07-06"}:
                cluster[0] += 1
                cluster[1] += islate
            if r == 122 and day == "07-05":
                r122_jul5[0] += 1
                r122_jul5[1] += islate
                if courier == 13636:
                    courier_day[0] += 1
                    courier_day[1] += islate
                    grp = courier_aoi22630 if aoi == 22630 else courier_other_aois
                    grp[0] += 1
                    grp[1] += islate

    checks = {
        "record count": (total[0], 261801),
        "unique order_id": (len(unique_ids), 261801),
        "late pickup count": (total[1], 514),
        "median late delay (min)": (median(delays), 63),
        "total late delay (min)": (sum(delays), 71025),
        'pickup at deadline': (audit['equal_deadline'], 38),
        'pickup before window start': (audit['early'], 75841),
        'acceptance after deadline': (audit['accept_after_end'], 2),
        'missing acceptance GPS triplet': (audit['accept_gps_missing'], 81832),
        'missing pickup GPS triplet': (audit['pickup_gps_missing'], 42053),
        'AOI identifiers reused across regions': (sum(len(v)>1 for v in aoi_regions.values()), 16),
        'severity counts': (tuple(severity[i] for i in range(6)), (248,98,106,45,15,2)),
        'retained courier-day pickups': (sum(n for n,l in groups.values() if l), 6827),
        'July Jilin (N, late)': (tuple(monthly[(None,7)]), (48305,176)),
        'Region 122 July late': (monthly[(122,7)][1],72),
        'regions': (len(region),15),
        'months': (sorted(m for r,m in monthly if r is None),list(range(5,11))),
        "Region 74 (N, late)": (tuple(region[74]), (11752, 130)),
        "Region 131 (N, late)": (tuple(region[131]), (18939, 99)),
        "Region 131 (observed days, late days)":
            ((len(regional_observed_days[131]), len(regional_late_days[131])), (169, 67)),
        "Region 122 (N, late)": (tuple(region[122]), (16804, 75)),
        "Region 122 (observed days, late days)":
            ((len(regional_observed_days[122]), len(regional_late_days[122])), (168, 7)),
        "Region 122 July 4–6 (N, late)": (tuple(cluster), (284, 71)),
        "Region 122 July 5 (N, late)": (tuple(r122_jul5), (101, 45)),
        "Region 122 July 5 Courier 13636 (N, late)": (tuple(courier_day), (62, 31)),
        "... AOI 22630 (N, late)": (tuple(courier_aoi22630), (14, 8)),
        "... Other AOIs (N, late)": (tuple(courier_other_aois), (48, 23)),
    }
    for label, (actual, expected) in checks.items():
        ok = actual == expected
        print(("PASS" if ok else "FAIL") + f" | {label}: {actual} (expected {expected})")
        if not ok:
            raise AssertionError(f"{label}: expected {expected}, got {actual}")

    if not all(rate(monthly[(131, m)]) > rate(monthly[(None, m)]) for m in range(5, 11)):
        raise AssertionError('Region 131 is not above Jilin in all six months')
    print("PASS | Region 131 exceeds Jilin benchmark in all 6 months")
    if not all(rate(monthly[(74, m)]) > rate(monthly[(None, m)]) for m in range(5, 11)):
        raise AssertionError('Region 74 is not above Jilin in all six months')
    print("PASS | Region 74 exceeds Jilin benchmark in all 6 months")
    top_regions = (74, 131, 122)
    top_volume = sum(region[r][0] for r in top_regions)
    top_late = sum(region[r][1] for r in top_regions)
    if (top_volume, top_late) != (47495, 304):
        raise AssertionError('Featured region totals differ')
    ranked = sorted(region, key=lambda r:region[r][1]/total[1]-region[r][0]/total[0], reverse=True)
    if ranked[:3] != list(top_regions):
        raise AssertionError('Featured regions are not the three largest share gaps')
    positive = [r for r in ranked if region[r][1]/total[1]>region[r][0]/total[0]]
    if positive != [74,131,122,91]:
        raise AssertionError('Positive share-gap regions differ')
    print('PASS | Ranked share gaps and four positive-gap regions')
    print(f"PASS | Top-3 regions: {top_late}/{total[1]} late ({top_late/total[1]:.2%}), "
          f"{top_volume}/{total[0]} pickups ({top_volume/total[0]:.2%})")
    for r in (None, 131, 122):
        label = "Jilin" if r is None else f"Region {r}"
        print(label + " monthly rate (%): " + ", ".join(
            f"{m}:{rate(monthly[(r, m)]):.4f}" for m in range(5, 11)
        ))
    for r in (74, 131, 122):
        late_share = 100 * region[r][1] / total[1]
        vol_share = 100 * region[r][0] / total[0]
        print(f"Region {r}: late rate={rate(region[r]):.4f}%, "
              f"late share={late_share:.2f}%, volume share={vol_share:.2f}%, "
              f"share gap={late_share-vol_share:+.2f} pp")
    html=(Path(__file__).resolve().parents[1]/'dashboard/index.html').read_text(encoding='utf-8')
    displayed=re.findall(r'<th scope="row">([^<]+)</th><td>([\d.]+)%</td><td>([\d.]+)%</td><td>([\d.]+)%</td>',html)
    expected=[(name,*(f'{rate(monthly[(r,m)]):.4f}' for r in (None,131,122)))
              for m,name in enumerate(('May','June','July','August','September','October'),5)]
    if displayed != expected:
        raise AssertionError('Website monthly table differs from source calculations')
    print('PASS | All 18 website monthly table values match source calculations')
    print("ALL VALIDATION CHECKS PASSED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, help="Path to original pickup_jl.csv")
    args = parser.parse_args()
    main(args.csv_path)
