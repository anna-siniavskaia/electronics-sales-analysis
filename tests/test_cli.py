import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.fixtures import sample_orders


class CliTests(unittest.TestCase):
    def run_cli(self, root, source):
        return subprocess.run(
            [sys.executable, "-m", "electronics_sales.cli",
             "--input", str(source), "--output-root", str(root)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_success_writes_summary_as_json(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "orders.csv"
            sample_orders().to_csv(source, index=False)

            result = self.run_cli(root, source)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["total_revenue"], 260.0)
            self.assertEqual(result.stderr, "")

    def test_missing_source_has_one_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_cli(root, root / "missing.csv")

            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("Source CSV not found", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse((root / "reports").exists())
