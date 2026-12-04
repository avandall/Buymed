import json
import subprocess
import sys
import unittest
from pathlib import Path

B03_DIR = Path(__file__).resolve().parent
B02_DIR = B03_DIR.parent / "B02"
ROOT_DIR = B03_DIR.parents[2]

sys.path.insert(0, str(B02_DIR))
sys.path.insert(0, str(B03_DIR))

import solution_v1  # noqa: E402
import solution_v2  # noqa: E402

SCRIPT_PATH = B03_DIR / "solution_v2.py"
SAMPLE_V2_PATH = ROOT_DIR / "sample_v2.json"


class TestSolutionV2(unittest.TestCase):
    def test_sample_v2_file_and_stdin(self):
        expected = [
            {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
            {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
            {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
        ]

        res_file = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), str(SAMPLE_V2_PATH)],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(res_file.stdout), expected)

        res_stdin = subprocess.run(
            [sys.executable, str(SCRIPT_PATH)],
            input=SAMPLE_V2_PATH.read_text(encoding="utf-8"),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(res_stdin.stdout), expected)

    def test_eligible_partial_and_free_shipping_on_full_subtotal(self):
        # Free shipping depends on full subtotal (>= 960,000), discounts depend on eligible (0)
        r1 = solution_v2.calculate_order(
            {"id": "P1", "subtotal": 1_000_000, "shipping": 35000, "voucher": True, "eligible": 0}
        )
        self.assertEqual(
            r1,
            {"id": "P1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 0, "total": 1_000_000},
        )

        # Discounts & 17% cap use eligible=680,000; free shipping uses subtotal=1,000,000
        r2 = solution_v2.calculate_order(
            {"id": "P2", "subtotal": 1_000_000, "shipping": 35000, "voucher": True, "eligible": 680_000}
        )
        self.assertEqual(
            r2,
            {"id": "P2", "automatic_discount": 68000, "voucher_discount": 47600, "shipping": 0, "total": 884400},
        )

        # eligible=440,000 -> no auto discount; eligible < 680,000 -> no voucher; subtotal < 960,000 -> shipping kept
        r3 = solution_v2.calculate_order(
            {"id": "P3", "subtotal": 800_000, "shipping": 30000, "voucher": True, "eligible": 440_000}
        )
        self.assertEqual(
            r3,
            {"id": "P3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 830000},
        )

        # eligible=440,001 -> auto=44,000; subtotal=960,000 -> free shipping
        r4 = solution_v2.calculate_order(
            {"id": "P4", "subtotal": 960_000, "shipping": 30000, "voucher": False, "eligible": 440_001}
        )
        self.assertEqual(
            r4,
            {"id": "P4", "automatic_discount": 44000, "voucher_discount": 0, "shipping": 0, "total": 916000},
        )

    def test_invalid_eligible_inputs(self):
        bad_cases = [
            {"id": "E1", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": -1},
            {"id": "E2", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": 500_001},
            {"id": "E3", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": True},
            {"id": "E4", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": False},
            {"id": "E5", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": "500000"},
            {"id": "E6", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": 100.5},
            {"id": "E7", "subtotal": 500_000, "shipping": 20000, "voucher": False, "eligible": None},
            {"id": "E8", "subtotal": 500_000, "shipping": 20000, "voucher": False},
        ]
        results = solution_v2.process_orders(bad_cases)
        for case, res in zip(bad_cases, results):
            self.assertEqual(res, {"id": case["id"], "error": "INVALID_INPUT"})

    def test_backward_compatibility_when_eligible_equals_subtotal(self):
        v1_cases = [
            {"id": "C1", "subtotal": 0, "shipping": 30000, "voucher": False},
            {"id": "C2", "subtotal": 440000, "shipping": 25000, "voucher": True},
            {"id": "C3", "subtotal": 440001, "shipping": 25000, "voucher": True},
            {"id": "C4", "subtotal": 679999, "shipping": 20000, "voucher": True},
            {"id": "C5", "subtotal": 680000, "shipping": 20000, "voucher": True},
            {"id": "C6", "subtotal": 750000, "shipping": 20000, "voucher": True},
            {"id": "C7", "subtotal": 959999, "shipping": 35000, "voucher": True},
            {"id": "C8", "subtotal": 960000, "shipping": 35000, "voucher": True},
            {"id": "C9", "subtotal": 1000000, "shipping": 30000, "voucher": False},
            {"id": "C10", "subtotal": 1_000_000_000, "shipping": 50000, "voucher": True},
        ]
        for case in v1_cases:
            v1_res = solution_v1.calculate_order(case)
            v2_res = solution_v2.calculate_order({**case, "eligible": case["subtotal"]})
            self.assertEqual(v2_res, v1_res, msg=f"Mismatch for {case['id']}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
