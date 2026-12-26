import csv, sys
from .audit import audit, report
from .sim import make_year
if len(sys.argv) > 1:
    rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))]
else:
    rows = make_year()
    print("(simulated building, 365 days; pass a CSV with hour,outdoor_c,occupied,load_kw,chiller_kw,chw_setpoint_c to use your own)\n")
print(report(audit(rows)))
