import unittest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from coolaudit import audit, make_year, Params

class Audit(unittest.TestCase):
    def setUp(self): self.always_on = make_year(120)
    def test_finds_off_hours_waste(self):
        m = {x["measure"]: x for x in audit(self.always_on)["measures"]}
        self.assertGreater(m["Switch the chiller off when the building is empty"]["kwh"], 0)
    def test_savings_never_exceed_consumption(self):
        r = audit(self.always_on); self.assertLess(r["saving_kwh"], r["total_kwh"])
    def test_scheduled_building_has_no_off_hours_saving(self):
        rows = make_year(120, schedule_chiller=True)
        m = {x["measure"]: x for x in audit(rows)["measures"]}
        self.assertEqual(m["Switch the chiller off when the building is empty"]["kwh"], 0)
    def test_schedule_fix_matches_predicted_saving(self):
        """Apply the first recommendation in the simulator and compare with the audit's prediction."""
        before = audit(self.always_on); after = audit(make_year(120, schedule_chiller=True))
        real = before["total_kwh"] - after["total_kwh"]
        predicted = {x["measure"]: x for x in before["measures"]}["Switch the chiller off when the building is empty"]["kwh"]
        self.assertAlmostEqual(real, predicted, delta=0.15 * real)    # prediction within 15% of what scheduling really saved
    def test_cost_uses_tariff(self):
        a = audit(self.always_on, Params(tariff_per_kwh=0.5)); b = audit(self.always_on, Params(tariff_per_kwh=0.25))
        self.assertAlmostEqual(a["total_cost"] / b["total_cost"], 2.0, places=1)
    def test_measures_sorted(self):
        k = [m["kwh"] for m in audit(self.always_on)["measures"]]; self.assertEqual(k, sorted(k, reverse=True))
if __name__ == "__main__": unittest.main()
