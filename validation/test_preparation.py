"""Boundary tests for preparation; no source dataset required."""
import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location('prepare',Path(__file__).resolve().parents[1]/'scripts/prepare_pickup_jl.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

class Preparation(unittest.TestCase):
    def test_invalid_inputs_preserve_existing_output(self):
        base={k:'' for k in mod.SOURCE}
        base.update(order_id='1',region_id='74',aoi_id='18980',accept_time='07-01 07:00:00',
            time_window_start='07-01 09:00:00',time_window_end='07-01 10:00:00',pickup_time='07-01 10:00:30')
        cases=[[],[base,base],[dict(base,pickup_time='bad')],
               [dict(base,time_window_end='07-01 08:00:00')]]
        for rows in cases:
            with self.subTest(rows=rows), tempfile.TemporaryDirectory() as temp:
                src=Path(temp)/'source.csv';out=Path(temp)/'prepared.csv'
                with src.open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=mod.SOURCE);w.writeheader();w.writerows(rows)
                out.write_text('existing output')
                with self.assertRaises(ValueError): mod.prepare(src,out)
                self.assertEqual(out.read_text(),'existing output')
                self.assertEqual(list(Path(temp).glob('*.tmp')),[])
                with self.assertRaises(ValueError): mod.prepare(src,src)

    def test_deadline_early_and_cross_date(self):
        rows=[]
        for i,pickup in enumerate(['07-01 10:00:00','07-01 08:00:00','07-02 00:10:00','07-01 10:00:30'],1):
            row={k:'' for k in mod.SOURCE}
            row.update(order_id=str(i),region_id='74',aoi_id='18980',accept_time='07-01 07:00:00',
                time_window_start='07-01 09:00:00',time_window_end='07-01 10:00:00',pickup_time=pickup)
            rows.append(row)
        with tempfile.TemporaryDirectory() as temp:
            src=Path(temp)/'source.csv';out=Path(temp)/'prepared.csv'
            with src.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=mod.SOURCE);w.writeheader();w.writerows(rows)
            mod.prepare(src,out)
            with out.open(newline='') as f: result=list(csv.DictReader(f))
        self.assertEqual([r['LatePickupFlag'] for r in result],['0','0','1','1'])
        self.assertEqual([r['LateDelayMinutes'] for r in result],['','','850','0.5'])
        self.assertEqual(result[2]['PickupDate_Analysis'],'2000-07-02')
        self.assertEqual(result[0]['accept_gps_lat'],'')
        self.assertEqual(result[0]['RegionAOIKey'],'74|18980')
        self.assertEqual(len(result[0]),29)

if __name__=='__main__': unittest.main()
