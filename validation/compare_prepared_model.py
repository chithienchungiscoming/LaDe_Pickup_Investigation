#!/usr/bin/env python3
"""Optional saved-model reconciliation: requires pbixray and pandas, not Power BI Desktop."""
import argparse
import pandas as pd
from pbixray import PBIXRay

def main(pbix, prepared):
    model=PBIXRay(pbix).get_table('FactPickup')
    model['order_id']=model['order_id'].astype('int64')
    model=model.set_index('order_id').sort_index()
    source=pd.read_csv(prepared).set_index('order_id').sort_index()
    if not model.index.is_unique or not source.index.is_unique:
        raise AssertionError('Order IDs must be unique on both sides')
    if not model.index.equals(source.index): raise AssertionError('Order IDs differ')
    columns=['AcceptDateTime_Analysis','WindowStartDateTime_Analysis','WindowEndDateTime_Analysis','PickupDateTime_Analysis','PickupDate_Analysis','PickupMonthNumber','LatePickupFlag','LateDelayMinutes','WindowDurationMinutes','RegionAOIKey']
    for column in columns:
        a,b=model[column],source[column]
        # Whole-second source precision; decoding can introduce sub-microsecond artifacts.
        if 'Date' in column:
            a,b=pd.to_datetime(a).dt.round('s'),pd.to_datetime(b).dt.round('s')
        same=a.eq(b).fillna(False)|(a.isna()&b.isna())
        mismatches=int((~same).sum())
        if mismatches: raise AssertionError(f'{column}: {mismatches} mismatches')
        print(f'PASS | {column}: {len(source):,} rows match')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pbix');p.add_argument('prepared')
    a=p.parse_args();main(a.pbix,a.prepared)
