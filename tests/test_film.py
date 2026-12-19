"""End-to-end tests with local synthetic MP4s. No network or model required."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "tools" / "film.py"


def ffmpeg(folder, *args):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", *args],
                          cwd=folder, check=True, capture_output=True).stdout


def make(folder, filename, color="red", frames=96, audio=False):
    sound = ["-f", "lavfi", "-i", "anullsrc", "-t", "4", "-c:a", "aac"] if audio else []
    ffmpeg(folder, "-f", "lavfi", "-i", f"color=c={color}:s=1280x720:r=24",
           *sound, "-frames:v", str(frames), "-pix_fmt", "yuv420p", "-c:v", "libx264",
           "-preset", "ultrafast", "-threads", "2", filename)
    return hashlib.sha256((folder / filename).read_bytes()).hexdigest()


class Film(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", str(CLI), *args], cwd=self.folder,
                                capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["ok"], ok)
        if not ok:
            self.assertIn("error", data)
        return data

    def test_local_only(self):
        for name in ("https://example.invalid/s.mp4", "//host/share/s.mp4", "pipe:0",
                     "../s.mp4", "concat:s.mp4", "s.py", "NUL.mp4"):
            self.cli("check", name, ok=False)
        (self.folder / "bad.mp4").write_bytes(b"not a movie")
        self.cli("check", "bad.mp4", ok=False)

    def test_manifest(self):
        for body in ('{"S01":"a", "S01":"a"}', '{}', '{"S01":"x","S02":"y","S03":"z"}'):
            (self.folder / "bad.json").write_text(body)
            self.cli("assemble", "bad.json", "reel.mp4", ok=False)
            self.assertFalse((self.folder / "reel.mp4").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_good_and_preview(self):
        sha = make(self.folder, "S01.mp4")
        report = self.cli("check", "S01.mp4")
        self.assertEqual(report["sha256"], sha)
        self.assertEqual(report["frames"], 96)
        preview = self.cli("preview", "S01.mp4", "p.mp4")["preview"]
        self.assertEqual((preview["width"], preview["height"]), (640, 360))
        self.cli("preview", "S01.mp4", "p.mp4", ok=False)
        self.assertEqual(hashlib.sha256((self.folder / "p.mp4").read_bytes()).hexdigest(),
                         preview["sha256"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_bad_media(self):
        for frames in (95, 97):
            filename = f"{frames}.mp4"
            sha = make(self.folder, filename, frames=frames)
            result = self.cli("check", filename, ok=False)
            self.assertEqual(result["sha256"], sha)
            self.assertIn("96 decoded frames", result["error"])
        make(self.folder, "audio.mp4", audio=True)
        self.assertIn("one video stream", self.cli("check", "audio.mp4", ok=False)["error"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_assembly_and_tamper(self):
        manifest = {}
        for i, color in [(3, "blue"), (1, "red"), (2, "lime")]:
            manifest[f"S0{i}"] = make(self.folder, f"S0{i}.mp4", color)
        (self.folder / "approved.json").write_text(json.dumps(manifest))
        result = self.cli("assemble", "approved.json", "out.mp4")
        self.assertEqual(result["frames"], 288)
        for i in range(3):
            pixel = ffmpeg(self.folder, "-ss", str(i * 4 + 1), "-i", "out.mp4", "-frames:v", "1",
                           "-vf", "scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1")
            self.assertEqual(pixel.index(max(pixel)), i)
        shutil.copyfile(self.folder / "S03.mp4", self.folder / "S01.mp4")
        report = self.cli("assemble", "approved.json", "changed.mp4", ok=False)
        self.assertIn("SHA-256", report["error"])
        self.assertFalse((self.folder / "changed.mp4").exists())
