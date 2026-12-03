"""Contract tests based on the pinned published meter records, not generated traces."""
import json
import unittest
from pathlib import Path

from build_public_demo import PRESETS, SHAPE, parse_rows, reference, trigger_map
from fetch_data import SHA256, verify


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
        self.assertEqual(self.result["presets"]["1/15"], {"tp": 8509, "fp": 24634, "tn": 6110, "fn": 1175})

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
