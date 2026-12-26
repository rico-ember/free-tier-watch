import contextlib
from datetime import date, datetime, timezone
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check


class CheckerTests(unittest.TestCase):
    def test_classification(self):
        for status, expected in [(200, "reachable"), (403, "access_restricted"),
                                 (429, "rate_limited"), (503, "http_error"),
                                 ("timeout", "network_error")]:
            with self.subTest(status=status):
                self.assertEqual(check.classify(status), expected)

    def test_age_and_redirect(self):
        p = {"name": "Example", "url": "https://example.com",
             "status": "alive", "last_verified": "2026-12-01"}
        with patch.object(check, "ping", return_value=(200, "https://example.com/new")):
            result = check.inspect_provider(p, date(2026, 12, 9), 7)
            self.assertTrue(result["stale"])
            self.assertTrue(result["redirected"])
            self.assertTrue(result["needs_review"])
            self.assertTrue(result["ok"])
            self.assertFalse(check.inspect_provider(p, date(2026, 12, 8), 7)["stale"])
            self.assertTrue(check.inspect_provider(p, date(2026, 11, 30), 7)["future_date"])

    def test_expected_redirect_is_not_flagged(self):
        p = {"name": "Example", "url": "https://example.com",
             "expected_final_url": "https://example.com/home",
             "status": "alive", "last_verified": "2026-12-26"}
        with patch.object(check, "ping", return_value=(200, "https://example.com/home")):
            result = check.inspect_provider(p, date(2026, 12, 26), 7)
            self.assertTrue(result["redirected"])
            self.assertFalse(result["unexpected_redirect"])
            self.assertFalse(result["needs_review"])
        with patch.object(check, "ping", return_value=(200, "https://example.com/elsewhere")):
            self.assertTrue(check.inspect_provider(p, date(2026, 12, 26), 7)["needs_review"])

    def test_json_output_and_registry_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "providers.json"
            original = json.dumps({"providers": [{"name": "Example",
                "url": "https://example.com", "status": "alive",
                "last_verified": datetime.now(timezone.utc).date().isoformat()}]})
            path.write_text(original, encoding="utf-8")
            output = io.StringIO()
            with patch.object(check, "REGISTRY", path), patch.object(
                    check, "ping", return_value=(429, "https://example.com")), contextlib.redirect_stdout(output):
                self.assertEqual(check.main(["--json"]), 1)
            self.assertEqual(json.loads(output.getvalue())[0]["outcome"], "rate_limited")
            self.assertEqual(path.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
