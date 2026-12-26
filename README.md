# cooling-audit

Reads a year of hourly building data and says **where the chiller wastes energy, how many kWh, and
what it costs**, with the assumption behind each number.

```bash
python -m coolaudit                         # simulated office building, 365 days
python -m coolaudit my_building.csv         # columns: hour,outdoor_c,occupied,load_kw,chiller_kw,chw_setpoint_c
python -m unittest discover -s tests        # 6 tests, no dependencies
```

Simulated result: chiller used 245,208 kWh (73,562 AED); 28.9% was avoidable, almost all of it from
running all night in an empty building.

## Three measures (`coolaudit/audit.py`)
| Measure | How it is found |
|---|---|
| Switch the chiller off when the building is empty | unoccupied hours with the machine running below 15% load; 10% kept for critical rooms |
| Raise the chilled-water setpoint 2 C on mild hours | occupied hours under 32 C outdoors, about 2% energy per degree (rule of thumb) |
| Run a smaller machine when occupied load is low | occupied hours under 30% load, compared with a machine running near its sweet spot |

All thresholds, the tariff (0.30 AED/kWh) and the rules of thumb are in `Params`, so they can be replaced
with the building's real values.

## Honest limits
- The data is simulated (`sim.py`, a part-load efficiency curve and a seasonal outdoor temperature).
- The test `test_schedule_fix_matches_predicted_saving` applies the scheduling fix inside the simulator and
  checks the audit predicted the real saving within 15%. That proves the arithmetic, not real-building accuracy;
  on a real building the same check would be done with a trial week.
