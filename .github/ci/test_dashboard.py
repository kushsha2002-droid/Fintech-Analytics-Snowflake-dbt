"""Offline regression checks on the actual public Streamlit application."""
import csv
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]


class PortfolioTests(unittest.TestCase):
    def test_seed_integrity(self):
        def read(name):
            with (ROOT / "seeds" / name).open(newline="", encoding="utf-8") as f:
                return list(csv.DictReader(f))
        customers = read("raw_customers.csv")
        raw = read("raw_transactions.csv")
        unique = [dict(items) for items in {tuple(row.items()) for row in raw}]
        ids = {r["customer_id"] for r in customers}
        self.assertEqual(len(customers), 500)
        self.assertEqual(len(ids), 500)
        self.assertEqual(len(raw), 5025)
        self.assertEqual(len(unique), 5000)
        self.assertEqual(len({r["transaction_id"] for r in unique}), 5000)
        self.assertTrue(all(r["customer_id"] in ids for r in unique))
        self.assertTrue(all(int(r["amount_usd_cents"]) >= 0 and
                            int(r["fee_usd_cents"]) >= 0 for r in unique))
        completed = [r for r in unique if r["status"].lower() == "completed"]
        self.assertEqual(len(completed), 4359)
        self.assertEqual(sum(r["status"].lower() == "failed" for r in unique), 442)
        self.assertEqual(sum(r["status"].lower() == "pending" for r in unique), 199)
        self.assertEqual(sum(int(r["amount_usd_cents"]) for r in completed), 440159404)
        self.assertEqual(sum(int(r["fee_usd_cents"]) for r in completed), 6602417)

    def assert_kpis(self, app, expected):
        self.assertFalse(app.exception, str(app.exception))
        cards = [m.value for m in app.markdown if 'class="kpi-card ' in m.value]
        for label, value in expected.items():
            matches = [c for c in cards if f'>{label}</div>' in c]
            self.assertEqual(len(matches), 1, label)
            self.assertIn(f'class="kpi-value">{value}</div>', matches[0])

    def test_dashboard_filters_and_reset(self):
        app = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=60).run()
        baseline = {
            "Completed volume": "$4.40M", "Simulated fee revenue": "$66.02K",
            "Transaction attempts": "5,000", "Success rate": "87.18%",
            "Transacting customers": "500", "Failed transactions": "442",
        }
        self.assert_kpis(app, baseline)
        app.multiselect(key="countries_0").set_value(["COLOMBIA"])
        app.select_slider(key="months_0").set_value(("2025-10", "2025-10"))
        app.multiselect(key="types_0").set_value(["card"])
        app.run()
        self.assert_kpis(app, {
            "Completed volume": "$26.52K", "Simulated fee revenue": "$397.78",
            "Transaction attempts": "23", "Success rate": "86.96%",
            "Transacting customers": "22", "Failed transactions": "3",
        })
        next(b for b in app.button if b.label == "Reset all filters").click().run()
        self.assert_kpis(app, baseline)
        app.multiselect(key="countries_1").set_value([]).run()
        self.assertFalse(app.exception, str(app.exception))
        self.assertTrue(any("No transactions match" in w.value for w in app.warning))


if __name__ == "__main__":
    unittest.main(verbosity=2)
