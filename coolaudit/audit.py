"""Finds avoidable chiller energy and prices it. Every measure lists its assumption so it can be challenged."""
from dataclasses import dataclass

@dataclass
class Params:
    capacity_kw: float = 500.0
    tariff_per_kwh: float = 0.30          # AED per kWh, assumption: replace with the real tariff
    off_hours_load_limit: float = 0.15    # unoccupied and below this load fraction: chiller can be off
    essential_share: float = 0.10         # share of off-hours energy that must stay (critical rooms)
    setpoint_raise_c: float = 2.0         # chilled-water supply setpoint raise on mild occupied hours
    saving_per_degree: float = 0.02       # about 2% chiller energy per degree raised (rule of thumb)
    mild_outdoor_c: float = 32.0
    low_load_fraction: float = 0.30       # occupied but below this: one small chiller would be better
    staged_cop: float = 4.0               # COP of a smaller machine run near its sweet spot

def audit(rows, p: Params = Params()):
    total = sum(r["chiller_kw"] for r in rows)
    measures = []
    off = [r for r in rows if not r["occupied"] and r["chiller_kw"] > 0 and r["load_kw"] / p.capacity_kw < p.off_hours_load_limit]
    kwh = sum(r["chiller_kw"] for r in off) * (1 - p.essential_share)
    measures.append(("Switch the chiller off when the building is empty", kwh,
                     f"{len(off)} empty hours with the chiller running below {p.off_hours_load_limit:.0%} load; {p.essential_share:.0%} kept for critical rooms"))
    mild = [r for r in rows if r["occupied"] and r["outdoor_c"] < p.mild_outdoor_c and r["chiller_kw"] > 0]
    kwh = sum(r["chiller_kw"] for r in mild) * p.saving_per_degree * p.setpoint_raise_c
    measures.append((f"Raise the chilled-water setpoint {p.setpoint_raise_c:g} C on mild occupied hours", kwh,
                     f"{len(mild)} occupied hours under {p.mild_outdoor_c:g} C outdoors, {p.saving_per_degree:.0%} per degree (rule of thumb)"))
    low = [r for r in rows if r["occupied"] and r["chiller_kw"] > 0 and r["load_kw"] / p.capacity_kw < p.low_load_fraction]
    kwh = sum(max(0.0, r["chiller_kw"] - r["load_kw"] / p.staged_cop) for r in low)
    measures.append(("Run a smaller machine when occupied load is low", kwh,
                     f"{len(low)} occupied hours below {p.low_load_fraction:.0%} load; staged COP {p.staged_cop:g}"))
    out = [{"measure": m, "kwh": round(k), "cost": round(k * p.tariff_per_kwh), "basis": b} for m, k, b in measures]
    out.sort(key=lambda x: -x["kwh"])
    return {"total_kwh": round(total), "total_cost": round(total * p.tariff_per_kwh), "measures": out,
            "saving_kwh": sum(m["kwh"] for m in out), "saving_pct": round(100 * sum(m["kwh"] for m in out) / total, 1) if total else 0.0}

def report(res, currency="AED"):
    lines = [f"Chiller used {res['total_kwh']:,} kWh = {res['total_cost']:,} {currency}", "Avoidable energy, largest first:"]
    for m in res["measures"]:
        lines += [f"  {m['kwh']:>8,} kWh  {m['cost']:>7,} {currency}  {m['measure']}", f"                           basis: {m['basis']}"]
    lines.append(f"Total avoidable: {res['saving_kwh']:,} kWh ({res['saving_pct']}% of chiller use)")
    return "\n".join(lines)
