#!/usr/bin/env python3
"""RelayReel contributor & Agent CLI: inspect shots, print briefs, verify clips, and format /submit."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
FILM_TOOL = ROOT / "tools" / "film.py"

FILM = {
    "repo": "cyanseek/RelayReel",
    "owner": 289931646,
    "title": "末班星车",
    "fps": 24,
    "frames": 96,
    "width": 1280,
    "height": 720,
    "demoUrl": "https://cyanseek.github.io/RelayReel/demo/demo.mp4",
    "shots": [
        {
            "id": "S01",
            "issue": 1,
            "name": "再等我一下",
            "cue": "站台 · 远景转近景",
            "in": "蓝调夜色，站台右端有一盏暖灯。",
            "out": "女孩放手，带白星的橙色纸飞机从画面右侧飞出。",
            "beat": "先让观众看出她赶不上车。手停半拍，才放飞纸飞机。",
        },
        {
            "id": "S02",
            "issue": 2,
            "name": "让星光带路",
            "cue": "轨道 · 跟拍",
            "in": "带白星的橙色纸飞机从画面左侧入画，继续向右飞。",
            "out": "纸飞机遇见向左行驶的列车，暖光从右侧亮起。",
            "beat": "保持飞行方向，用近处飞掠的灯柱和远处星光拉开速度差。",
        },
        {
            "id": "S03",
            "issue": 3,
            "name": "车窗那一边",
            "cue": "车厢 · 特写",
            "in": "红围巾女孩站在车窗外，列车减速。",
            "out": "列车停稳，窗内有人举起第二架橙色纸飞机，机头朝左，女孩抬手笑了。",
            "beat": "灯先停，人后动。留足一秒让观众认出第二架纸飞机。",
        },
    ],
}

SHOT_BY_ID = {s["id"]: s for s in FILM["shots"]}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_issue_comments(issue_num: int):
    url = f"https://api.github.com/repos/{FILM['repo']}/issues/{issue_num}/comments?per_page=100"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "RelayReel-CLI/1.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def summarize_stage(comments):
    stage = "open"
    holder = ""
    for e in comments:
        if not isinstance(e, dict) or e.get("created_at") != e.get("updated_at"):
            continue
        user = e.get("user") or {}
        if user.get("type") != "User":
            continue
        body = (e.get("body") or "").strip()
        if not body:
            continue
        first = body.splitlines()[0].strip().split()
        cmd = first[0] if first else ""
        if stage == "accepted":
            continue
        if stage == "open" and cmd == "/claim" and len(first) == 1:
            stage, holder = "claimed", user.get("login", "")
        elif stage == "claimed" and user.get("login") == holder and cmd == "/release" and len(first) == 1:
            stage, holder = "open", ""
        elif stage == "claimed" and user.get("login") == holder and cmd == "/submit" and len(first) == 4:
            stage = "review"
        elif stage == "review" and user.get("id") == FILM["owner"] and cmd == "/accept":
            stage = "accepted"
        elif stage == "review" and user.get("id") == FILM["owner"] and cmd == "/revise":
            stage = "claimed"
    return {"stage": stage, "holder": holder}


def render_brief(shot_id: str, role: str) -> str:
    shot = SHOT_BY_ID.get(shot_id.upper())
    if not shot:
        raise ValueError(f"Unknown shot ID: {shot_id}. Expected one of {', '.join(SHOT_BY_ID)}")
    issue_url = f"https://github.com/{FILM['repo']}/issues/{shot['issue']}"
    roles = {
        "board": (
            "角色：分镜策划（¥0，无需 GPU / 付费模型）\n"
            "任务：写出 4 个关键帧的构图与动作说明，解释与前后镜头如何无痕衔接，准备 /board 评论草案（不占成片名额）。"
        ),
        "review": (
            "角色：接缝审片（¥0，无需 GPU / 付费模型）\n"
            "任务：观看公开试片或候选预览，精确到秒指出 1 个接缝/节奏问题、它对情绪的影响及最小改动，准备 /review 评论草案。"
        ),
        "clip": (
            "角色：4 秒成片制作（支持 ¥0 程序动画/Manim/Blender/本地 Wan2.1，或可选商业视频模型）\n"
            f"规格：1280×720 · 24 fps · 精确 96 帧（4.000s）· H.264 yuv420p · 无音轨 · 无字幕。\n"
            f"步骤：核对 {issue_url} 确认空闲 → 发 /claim → 制作并运行 python tools/relay_cli.py prepare {shot['id']} <file.mp4> ..."
        ),
    }
    return (
        f"《{FILM['title']}》 {shot['id']} · {shot['name']} ({shot['cue']})\n"
        f"入镜：{shot['in']}\n"
        f"出镜：{shot['out']}\n"
        f"节奏：{shot['beat']}\n"
        f"统一色调：蓝黑夜景、暖灯、带白星的橙色纸飞机（左→右飞行）。\n"
        f"参考样片：{FILM['demoUrl']}\n"
        f"镜头 Issue：{issue_url}\n\n"
        f"{roles[role]}\n"
    )


def prepare_submission(shot_id: str, clip_path: Path, url: str, rights: str, source: str, *, skip_ffmpeg=False):
    shot = SHOT_BY_ID.get(shot_id.upper())
    if not shot:
        raise ValueError(f"Unknown shot ID: {shot_id}")
    if rights not in ("original", "authorized"):
        raise ValueError("rights must be 'original' or 'authorized'")
    if not re.fullmatch(r"https://[^\s]+", url) or "@" in url.split("/", 3)[2]:
        raise ValueError("url must be a clean https:// URL without embedded credentials")
    if not source.strip():
        raise ValueError("source description is required")
    if not clip_path.is_file():
        raise ValueError(f"clip file not found: {clip_path}")

    digest = sha256_file(clip_path)
    media_check = {"checked": False, "note": "FFmpeg not installed; verified SHA-256 only"}
    if not skip_ffmpeg and shutil.which("ffmpeg") and shutil.which("ffprobe") and FILM_TOOL.is_file():
        proc = subprocess.run(
            [sys.executable, "-B", str(FILM_TOOL), "check", str(clip_path)],
            capture_output=True, text=True, timeout=90,
        )
        data = json.loads(proc.stdout) if proc.stdout.strip() else {"ok": False, "error": proc.stderr.strip()}
        if proc.returncode != 0 or not data.get("ok"):
            raise ValueError(f"Media validation failed: {data.get('error', 'unknown error')}")
        media_check = {"checked": True, "frames": data.get("frames"), "width": data.get("width"), "height": data.get("height")}

    comment = f"/submit {url} {digest} {rights}\nSource: {source.strip()}"
    return {
        "ok": True,
        "shot": shot["id"],
        "issueUrl": f"https://github.com/{FILM['repo']}/issues/{shot['issue']}",
        "sha256": digest,
        "mediaCheck": media_check,
        "comment": comment,
    }


def main():
    parser = argparse.ArgumentParser(description="RelayReel Contributor & Agent CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List shots and optional live GitHub claim status")
    p_list.add_argument("--live", action="store_true", help="Query GitHub public API for live claim status")
    p_list.add_argument("--json", action="store_true", dest="as_json")

    p_brief = sub.add_parser("brief", help="Print structured brief for a shot and role")
    p_brief.add_argument("shot", help="Shot ID (e.g. S01, S02, S03)")
    p_brief.add_argument("--role", choices=["board", "review", "clip"], default="clip")

    p_prep = sub.add_parser("prepare", help="Verify local MP4 and generate exact /submit comment")
    p_prep.add_argument("shot", help="Shot ID (e.g. S01)")
    p_prep.add_argument("file", help="Path to local MP4 clip")
    p_prep.add_argument("--url", required=True, help="Public HTTPS download URL of the clip")
    p_prep.add_argument("--rights", choices=["original", "authorized"], default="original")
    p_prep.add_argument("--source", required=True, help="Tools, assets, and attribution summary")
    p_prep.add_argument("--skip-ffmpeg", action="store_true")

    args = parser.parse_args()
    if args.cmd == "list":
        rows = []
        for s in FILM["shots"]:
            row = dict(s, issueUrl=f"https://github.com/{FILM['repo']}/issues/{s['issue']}", stage="offline")
            if args.live:
                try:
                    st = summarize_stage(fetch_issue_comments(s["issue"]))
                    row.update(st)
                except (urllib.error.URLError, ValueError, OSError) as exc:
                    row["stage"] = f"error: {exc}"
            rows.append(row)
        if args.as_json:
            print(json.dumps({"film": FILM["title"], "repo": FILM["repo"], "shots": rows}, ensure_ascii=False, indent=2))
        else:
            print(f"RelayReel · 《{FILM['title']}》 ({FILM['repo']})")
            for r in rows:
                extra = f" [{r['stage']}]" + (f" @{r['holder']}" if r.get("holder") else "")
                print(f"  {r['id']}  {r['name']} ({r['cue']}){extra}  -> {r['issueUrl']}")
    elif args.cmd == "brief":
        print(render_brief(args.shot, args.role))
    elif args.cmd == "prepare":
        res = prepare_submission(args.shot, Path(args.file), args.url, args.rights, args.source, skip_ffmpeg=args.skip_ffmpeg)
        print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
