"""Contract tests based on the pinned published meter records, not generated traces."""
import json
import unittest
from pathlib import Path

from build_public_demo import PRESETS, SHAPE, parse_rows, reference, trigger_map
from fetch_data import SHA256, verify
from evaluate_diagnostics import simulate


class PublishedDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = json.loads(Path("dist/benchmark.json").read_text())

    def test_snapshot_integrity(self):
        self.assertEqual(self.result["source_sha256"], SHA256)
        self.assertEqual(tuple(self.result["counts"]), SHAPE)
        self.assertEqual(sum(self.result["counts"]), 40_428)
        with self.assertRaises(ValueError):
            verify(b"")

    def test_source_day_totals_and_monotonicity(self):
        for preset, score in self.result["presets"].items():
            self.assertEqual(score["tp"] + score["fn"], 9_684, preset)
            self.assertEqual(score["fp"] + score["tn"], 30_744, preset)
            baseline = self.result["presets"][preset.split("/")[0] + "/0"]
            self.assertLessEqual(score["tp"], baseline["tp"], preset)
            self.assertLessEqual(score["fp"], baseline["fp"], preset)

    def test_frozen_counts(self):
        frozen = {
            "1/0": {"tp": 9663, "fp": 28043, "tn": 2701, "fn": 21},
            "1/15": {"tp": 8509, "fp": 24634, "tn": 6110, "fn": 1175},
            "1/60": {"tp": 3348, "fp": 2723, "tn": 28021, "fn": 6336},
            "5/0": {"tp": 9337, "fp": 27628, "tn": 3116, "fn": 347},
            "5/15": {"tp": 5799, "fp": 16461, "tn": 14283, "fn": 3885},
            "5/60": {"tp": 362, "fp": 554, "tn": 30190, "fn": 9322},
        }
        for preset, score in frozen.items():
            self.assertEqual(self.result["presets"][preset], score, preset)

    def test_empirical_monte_carlo_cross_check(self):
        score = self.result["presets"]["1/15"]
        check = simulate(score["fp"], score["fp"] + score["tn"])
        self.assertAlmostEqual(check["closed_form"], 24_634/30_744)
        first, _, last = check["convergence"]
        lower, upper = last["wilson_95"]
        self.assertLess(lower, check["closed_form"])
        self.assertGreater(upper, check["closed_form"])
        self.assertLess(upper - lower, first["wilson_95"][1] - first["wilson_95"][0])

    def test_source_extract_and_reference_detector(self):
        rows = {e["row"]: e for e in self.result["examples"]}
        self.assertEqual(len(rows), 24)
        for row, volumes, label in parse_rows(Path("out/data_cum.zip").read_bytes()):
            if row not in rows:
                continue
            example = rows.pop(row)
            self.assertEqual(tuple(example["volumes"]), volumes)
            self.assertEqual(example["label"], label)
            for t, p in PRESETS:
                expected = reference(volumes, t, p)
                self.assertEqual(example["alarms"][f"{t}/{p}"], expected)
                self.assertEqual(trigger_map(volumes)[t, p], bool(expected))
        self.assertFalse(rows)
