#!/usr/bin/env python3
"""Create the 29-column source required by the saved PBIX. Python 3.9+, stdlib only."""
import argparse
import csv
import os
import tempfile
from datetime import datetime
from pathlib import Path

SOURCE = ['order_id','region_id','city','courier_id','accept_time','time_window_start','time_window_end','lng','lat','aoi_id','aoi_type','pickup_time','pickup_gps_time','pickup_gps_lng','pickup_gps_lat','accept_gps_time','accept_gps_lng','accept_gps_lat','ds']
DERIVED = ['AcceptDateTime_Analysis','WindowStartDateTime_Analysis','WindowEndDateTime_Analysis','PickupDateTime_Analysis','PickupDate_Analysis','PickupMonthNumber','LatePickupFlag','LateDelayMinutes','WindowDurationMinutes','RegionAOIKey']

def prepare(source, output):
    if source.resolve() == output.resolve():
        raise ValueError('Source and output must differ')
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(prefix=output.name + '.', suffix='.tmp', dir=output.parent)
    os.close(handle)
    temp = Path(name)
    count = 0
    seen = set()
    try:
        with source.open(newline='', encoding='utf-8-sig') as src, temp.open('w', newline='', encoding='utf-8') as dst:
            reader = csv.DictReader(src)
            if reader.fieldnames != SOURCE:
                raise ValueError('Expected original pickup_jl.csv with the documented 19 fields in source order')
            writer = csv.DictWriter(dst, fieldnames=SOURCE + DERIVED)
            writer.writeheader()
            for row in reader:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f'Malformed CSV row at line {reader.line_num}')
                oid = int(row['order_id'])
                if oid in seen:
                    raise ValueError(f'Duplicate order_id {oid} at line {reader.line_num}')
                seen.add(oid)
                times = [datetime.strptime('2000-' + row[c].strip(), '%Y-%m-%d %H:%M:%S') for c in ('accept_time','time_window_start','time_window_end','pickup_time')]
                accept, start, end, pickup = times
                delay = (pickup-end).total_seconds()/60
                duration = (end-start).total_seconds()/60
                if duration < 0 or duration != int(duration):
                    raise ValueError('Unexpected window duration for order ' + row['order_id'])
                for name, value in zip(DERIVED[:4], times): row[name] = value.isoformat(sep=' ')
                row.update(PickupDate_Analysis=pickup.date().isoformat(), PickupMonthNumber=pickup.month,
                    LatePickupFlag=int(delay > 0), LateDelayMinutes=format(delay, '.12g') if delay > 0 else '',
                    WindowDurationMinutes=int(duration), RegionAOIKey=str(int(row['region_id']))+'|'+str(int(row['aoi_id'])))
                writer.writerow(row)
                count += 1
            if not count:
                raise ValueError('Source contains no pickup records')
        os.replace(temp, output)
    finally:
        if temp.exists(): temp.unlink()
    print(f'Prepared {count:,} rows; 29 columns -> {output}')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--output',type=Path,default=Path('data/processed/pickup_jl_powerbi_ready.csv'))
    args=parser.parse_args()
    prepare(args.source,args.output)
