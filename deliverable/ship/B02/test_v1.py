import json
import subprocess
import sys
import unittest
from pathlib import Path

from solution_v1 import calculate_order, process_orders

B02_DIR = Path(__file__).resolve().parent
ROOT_DIR = B02_DIR.parents[2]
SCRIPT_PATH = B02_DIR / "solution_v1.py"
SAMPLE_V1_PATH = ROOT_DIR / "sample_v1.json"


class TestSolutionV1(unittest.TestCase):
    def test_sample_v1_file_and_stdin(self):
        expected = [
            {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
            {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
            {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
        ]

        res_file = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), str(SAMPLE_V1_PATH)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(res_file.stdout), expected)

        res_stdin = subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            input=SAMPLE_V1_PATH.read_text(encoding="utf-8"),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(res_stdin.stdout), expected)

    def test_automatic_discount_boundaries(self):
        # 440,000 -> no automatic discount
        r1 = calculate_order({"id": "A1", "subtotal": 440000, "shipping": 25000, "voucher": False})
        self.assertEqual(r1, {"id": "A1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 25000, "total": 465000})

        # 440,001 -> 10% floor = 44,000
        r2 = calculate_order({"id": "A2", "subtotal": 440001, "shipping": 25000, "voucher": False})
        self.assertEqual(r2, {"id": "A2", "automatic_discount": 44000, "voucher_discount": 0, "shipping": 25000, "total": 421001})

        # 750,009 -> 10% floor = 75,000 (at cap)
        r3 = calculate_order({"id": "A3", "subtotal": 750009, "shipping": 25000, "voucher": False})
        self.assertEqual(r3["automatic_discount"], 75000)

        # 900,000 -> capped at 75,000
        r4 = calculate_order({"id": "A4", "subtotal": 900000, "shipping": 25000, "voucher": False})
        self.assertEqual(r4["automatic_discount"], 75000)

    def test_free_shipping_threshold(self):
        r1 = calculate_order({"id": "F1", "subtotal": 959999, "shipping": 35000, "voucher": False})
        self.assertEqual(r1["shipping"], 35000)
        self.assertEqual(r1["total"], 959999 - 75000 + 35000)

        r2 = calculate_order({"id": "F2", "subtotal": 960000, "shipping": 35000, "voucher": False})
        self.assertEqual(r2["shipping"], 0)
        self.assertEqual(r2["total"], 960000 - 75000)

    def test_voucher_and_combined_cap(self):
        # Below 680,000 -> voucher_discount = 0
        r1 = calculate_order({"id": "V1", "subtotal": 679999, "shipping": 20000, "voucher": True})
        self.assertEqual(r1["automatic_discount"], 67999)
        self.assertEqual(r1["voucher_discount"], 0)

        # At 680,000 -> auto=68,000; 17% cap=115,600 -> voucher trimmed to 47,600
        r2 = calculate_order({"id": "V2", "subtotal": 680000, "shipping": 20000, "voucher": True})
        self.assertEqual(r2["automatic_discount"], 68000)
        self.assertEqual(r2["voucher_discount"], 47600)
        self.assertEqual(r2["total"], 680000 - 68000 - 47600 + 20000)

        # At 750,000 -> auto=75,000; 17% cap=127,500 -> voucher trimmed to 52,500
        r3 = calculate_order({"id": "V3", "subtotal": 750000, "shipping": 20000, "voucher": True})
        self.assertEqual(r3["automatic_discount"], 75000)
        self.assertEqual(r3["voucher_discount"], 52500)

        # At 1,000,000 -> auto=75,000; 17% cap=170,000 -> full voucher 71,000, free shipping
        r4 = calculate_order({"id": "V4", "subtotal": 1000000, "shipping": 30000, "voucher": True})
        self.assertEqual(r4, {"id": "V4", "automatic_discount": 75000, "voucher_discount": 71000, "shipping": 0, "total": 854000})

        # voucher=False at 1,000,000 -> voucher_discount = 0
        r5 = calculate_order({"id": "V5", "subtotal": 1000000, "shipping": 30000, "voucher": False})
        self.assertEqual(r5["voucher_discount"], 0)

    def test_invalid_inputs_and_extra_fields(self):
        bad_cases = [
            {"id": "E1", "subtotal": -1, "shipping": 0, "voucher": False},
            {"id": "E2", "subtotal": 1_000_000_001, "shipping": 0, "voucher": False},
            {"id": "E3", "subtotal": True, "shipping": 0, "voucher": False},
            {"id": "E4", "subtotal": 100, "shipping": False, "voucher": False},
            {"id": "E5", "subtotal": "100", "shipping": 0, "voucher": False},
            {"id": "E6", "subtotal": 100.5, "shipping": 0, "voucher": False},
            {"id": "E7", "subtotal": None, "shipping": 0, "voucher": False},
            {"id": "E8", "subtotal": 100, "shipping": 0, "voucher": 1},
            {"id": "E9", "subtotal": 100, "shipping": 0, "voucher": "true"},
            {"id": "E10", "subtotal": 100, "shipping": 0},
        ]
        results = process_orders(bad_cases)
        for case, res in zip(bad_cases, results):
            self.assertEqual(res, {"id": case["id"], "error": "INVALID_INPUT"})

        # Extra fields are ignored and batch continues around invalid items
        mixed = [
            {"id": "M1", "subtotal": "bad", "shipping": 0, "voucher": False},
            {"id": "M2", "subtotal": 1_000_000_000, "shipping": 1_000_000_000, "voucher": True, "note": "extra"},
        ]
        self.assertEqual(
            process_orders(mixed),
            [
                {"id": "M1", "error": "INVALID_INPUT"},
                {"id": "M2", "automatic_discount": 75000, "voucher_discount": 71000, "shipping": 0, "total": 999854000},
            ],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
