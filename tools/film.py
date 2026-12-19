"""Offline technical review and assembly for RelayReel. Python 3.10+."""
import argparse
import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile

# Maintainer-owned delivery contract. No encoder options come from submissions.
SHOTS = ("S01", "S02", "S03")
WIDTH, HEIGHT, FPS, FRAMES = 1280, 720, 24, 96
MAX_BYTES = 128 * 1024**2
INPUT = ["-protocol_whitelist", "file", "-f", "mov", "-enable_drefs", "0",
         "-use_absolute_path", "0", "-threads", "2"]


class Reject(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Reject("usage: check SHOT | preview SHOT OUT | assemble APPROVALS OUT")


def local(name, suffix=".mp4", output=False):
    """Only access plain files under the working directory."""
    path = Path(name)
    if (path.anchor or PureWindowsPath(name).anchor or ":" in name or ".." in path.parts
            or path.suffix.lower() != suffix or (os.name != "nt" and "\\" in name)):
        raise Reject("use a relative local " + suffix + " file")
    current = Path(".")
    for part in path.parts:
        if (part.endswith((" ", ".")) or
                re.fullmatch(r"(?i)(con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³])", part.split(".")[0].rstrip())):
            raise Reject("invalid filename")
        current /= part
        if output and current == path and not os.path.lexists(path):
            return path
        info = current.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise Reject("links are not supported")
        if current == path and not stat.S_ISREG(info.st_mode):
            raise Reject("expected a regular file")
    if output:
        raise Reject("output already exists")
    return path


def run(name, *args):
    # Avoid legacy Windows executable searches that prepend the working directory.
    binary = name + (".exe" if os.name == "nt" else "")
    folders = (Path(p) for p in os.get_exec_path() if p and Path(p).is_absolute())
    exe = next((p / binary for p in folders if p != Path.cwd() and
                (p / binary).is_file() and os.access(p / binary, os.X_OK)), None)
    if exe is None:
        raise Reject(f"install {name} on PATH")
    result = subprocess.run([exe, "-v", "error", *args], shell=False,
                            stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    if result.returncode or result.stderr.strip():
        raise Reject(f"{name} failed: check media integrity and tool support")
    return result.stdout


def inspect(path, frames=FRAMES, width=WIDTH, height=HEIGHT):
    metadata = json.loads(run(
        "ffprobe", *INPUT, "-show_entries",
        "stream=codec_name,codec_type,width,height,pix_fmt,time_base,duration_ts,"
        "sample_aspect_ratio,avg_frame_rate:stream_side_data_list:format=duration",
        "-of", "json", "-i", path))
    streams = metadata["streams"]
    if len(streams) != 1 or streams[0]["codec_type"] != "video":
        raise Reject("expected one video stream and no other tracks")
    s = streams[0]
    if (s["codec_name"], s["width"], s["height"], s["pix_fmt"]) != ("h264", width, height, "yuv420p"):
        raise Reject(f"expected H.264 {width}x{height} yuv420p")
    if s.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A") or any(
            d.get("rotation", 0) != 0 for d in s.get("side_data_list", [])):
        raise Reject("use square pixels and remove rotation")
    if Fraction(s["avg_frame_rate"]) != FPS:
        raise Reject(f"expected {FPS} fps")

    # Bound the probe even if a clip lies about its duration.
    decoded = json.loads(run(
        "ffprobe", *INPUT, "-read_intervals", f"%+#{frames + 1}",
        "-show_entries", "frame=best_effort_timestamp", "-of", "json", "-i", path))["frames"]
    if len(decoded) != frames:
        raise Reject(f"expected {frames} decoded frames, observed {len(decoded)} in bounded probe")
    tick = Fraction(s["time_base"])
    if any(f["best_effort_timestamp"] * tick * FPS != i for i, f in enumerate(decoded)):
        raise Reject("missing or irregular frame timestamps")
    if (s["duration_ts"] * tick * FPS != frames or
            abs(Fraction(metadata["format"]["duration"]) - Fraction(frames, FPS)) > Fraction(1, 1000)):
        raise Reject("unexpected duration")

    # A second strict pass detects decoder errors and any extra frames.
    stats = run("ffmpeg", "-nostdin", "-xerror", *INPUT, "-i", path, "-map", "0:v:0",
                "-vsync", "0", "-frames:v", str(frames + 1), "-progress", "pipe:1", "-f", "null", "-")
    counts = re.findall(rb"(?m)^frame=(\d+)", stats)
    if not counts or int(counts[-1]) != frames:
        raise Reject("full decode frame count mismatch")
    return {"frames": frames, "fps": FPS, "width": width, "height": height}


def digest(path, copy=None):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as src:
        while block := src.read(1024**2):
            size += len(block)
            if size > MAX_BYTES * (1 if copy else len(SHOTS)):
                raise Reject("media exceeds size limit")
            h.update(block)
            if copy:
                copy.write(block)
    return h.hexdigest()


def review(source, snapshot, receipt, expected=None):
    # The bytes being reviewed, decoded and assembled are the same private copy.
    with snapshot.open("xb") as dst:
        receipt["sha256"] = digest(source, dst)
    if expected and receipt["sha256"] != expected:
        raise Reject("SHA-256 differs from approval")
    with snapshot.open("rb") as media:
        if media.read(8)[4:8] != b"ftyp" or media.read(4) not in (
                b"isom", b"iso2", b"iso5", b"iso6", b"mp41", b"mp42", b"avc1"):
            raise Reject("expected a standalone MP4")
    receipt.update(inspect(snapshot))


def approvals(name):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise Reject("duplicate approval")
        return dict(pairs)
    manifest = local(name, ".json")
    if manifest.stat().st_size > 16384:
        raise Reject("approval file too large")
    data = json.loads(manifest.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if (not isinstance(data, dict) or set(data) != set(SHOTS) or
            not all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h) for h in data.values())):
        raise Reject("expected exactly one lowercase SHA-256 for every shot")
    return manifest.parent, data


def render(paths, output, temp, preview):
    inputs = []
    for path in paths:
        inputs.extend([*INPUT, "-i", path])
    if preview:
        filters = ["-vf", f"scale={WIDTH // 2}:{HEIGHT // 2}"]
    else:
        sources = "".join(f"[{i}:v]" for i in range(len(paths)))
        filters = ["-filter_complex", sources + f"concat=n={len(paths)}:v=1:a=0[out]", "-map", "[out]"]
    product = temp / "render.mp4"
    run("ffmpeg", "-nostdin", "-xerror", *inputs, *filters, "-an", "-sn", "-map_metadata", "-1",
        "-map_chapters", "-1", "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "veryfast", "-threads", "2", "-crf", "26" if preview else "16",
        "-movflags", "+faststart", product)
    scale = 2 if preview else 1
    detail = inspect(product, FRAMES * len(paths), WIDTH // scale, HEIGHT // scale)
    detail["sha256"] = digest(product)
    with product.open("rb") as src, output.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    return detail


def main():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "preview", "assemble"):
        command = commands.add_parser(name)
        command.add_argument("approvals" if name == "assemble" else "shot")
        if name != "check":
            command.add_argument("output")
    receipt = {"ok": False}
    try:
        args = parser.parse_args()
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            if args.command != "check":
                target = local(args.output, output=True)
            if args.command == "assemble":
                base, approved = approvals(args.approvals)
                receipt["shots"] = {}
                paths = []
                for shot in SHOTS:
                    paths.append(temp / (shot + ".mp4"))
                    detail = receipt["shots"][shot] = {}
                    review(local(str(base / (shot + ".mp4"))), paths[-1], detail, approved[shot])
                receipt.update(render(paths, target, temp, False))
            else:
                clip = temp / "clip.mp4"
                review(local(args.shot), clip, receipt)
                if args.command == "preview":
                    receipt["preview"] = render([clip], target, temp, True)
        receipt["ok"] = True
    except Reject as exc:
        receipt["error"] = str(exc)
    except subprocess.TimeoutExpired:
        receipt["error"] = "media tool timed out"
    except (OSError, ValueError, KeyError, ZeroDivisionError, TypeError, RecursionError):
        receipt["error"] = "check local files, manifest and media metadata"
    print(json.dumps(receipt))
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
