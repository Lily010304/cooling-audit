"""Simulated hourly data for one office building and one 500 kW chiller (clearly synthetic)."""
import math, random
CAPACITY = 500.0
def cop(load_fraction):
    """Part-load efficiency curve: best near 70% load, poor at very low load."""
    return max(2.0, 5.5 - 6.0 * (load_fraction - 0.7) ** 2)
def make_year(days=365, seed=3, setpoint=6.0, schedule_chiller=False):
    rnd = random.Random(seed)
    rows = []
    for d in range(days):
        season = 33 + 9 * math.sin((d - 110) / 365 * 2 * math.pi)       # daily mean outdoor, Gulf-like
        weekday = d % 7 < 5
        for h in range(24):
            outdoor = season + 6 * math.sin((h - 9) / 24 * 2 * math.pi) + rnd.gauss(0, 0.8)
            occupied = int(weekday and 8 <= h < 18)
            load = 40 + rnd.gauss(0, 3)                                   # servers, lobby, residual
            if occupied: load += 160 + max(0, outdoor - 20) * 9 + rnd.gauss(0, 8)
            load = max(10.0, min(load, CAPACITY))
            on = 1 if (occupied or not schedule_chiller) else 0
            kw = load / cop(load / CAPACITY) if on else 0.0
            rows.append({"hour": d * 24 + h, "outdoor_c": round(outdoor, 1), "occupied": occupied,
                         "load_kw": round(load, 1), "chiller_kw": round(kw, 2), "chw_setpoint_c": setpoint})
    return rows
