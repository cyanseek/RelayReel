"""Unit tests for RelayReel Contributor & Agent CLI (tools/relay_cli.py)."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "tools" / "relay_cli.py"
sys.path.insert(0, str(CLI.parent))
import relay_cli


class RelayCliTests(unittest.TestCase):
    def test_list_and_brief_cli(self):
        out = subprocess.run([sys.executable, "-B", str(CLI), "list", "--json"], capture_output=True, text=True, check=True)
        data = json.loads(out.stdout)
        self.assertEqual(len(data["shots"]), 3)
        self.assertEqual([s["id"] for s in data["shots"]], ["S01", "S02", "S03"])

        for role in ("board", "review", "clip"):
            b = relay_cli.render_brief("S02", role)
            self.assertIn("S02", b)
            self.assertIn("issues/2", b)

    def test_prepare_submission_and_validation(self):
        with tempfile.TemporaryDirectory() as td:
            clip = Path(td) / "S02.mp4"
            clip.write_bytes(b"synthetic-mp4-bytes")
            expected_sha = hashlib.sha256(b"synthetic-mp4-bytes").hexdigest()
            res = relay_cli.prepare_submission(
                "S02", clip, "https://example.com/S02.mp4", "original", "Blender 4.2 + Python", skip_ffmpeg=True
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["sha256"], expected_sha)
            self.assertIn(f"/submit https://example.com/S02.mp4 {expected_sha} original", res["comment"])
            self.assertIn("Source: Blender 4.2 + Python", res["comment"])

            with self.assertRaises(ValueError):
                relay_cli.prepare_submission("S02", clip, "http://insecure.example/s.mp4", "original", "x", skip_ffmpeg=True)
            with self.assertRaises(ValueError):
                relay_cli.prepare_submission("S99", clip, "https://example.com/s.mp4", "original", "x", skip_ffmpeg=True)

    def test_summarize_stage(self):
        events = [
            {"id": 1, "created_at": "2026-12-19T00:00:00Z", "updated_at": "2026-12-19T00:00:00Z", "user": {"id": 10, "login": "alice", "type": "User"}, "body": "/claim"},
            {"id": 2, "created_at": "2026-12-19T01:00:00Z", "updated_at": "2026-12-19T01:00:00Z", "user": {"id": 10, "login": "alice", "type": "User"}, "body": "/submit https://example.com/a.mp4 " + ("a" * 64) + " original\nSource: local"},
        ]
        self.assertEqual(relay_cli.summarize_stage(events), {"stage": "review", "holder": "alice"})


if __name__ == "__main__":
    unittest.main()
