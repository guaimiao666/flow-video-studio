#!/usr/bin/env python3
"""FFmpeg post-production helper for Google Flow clips: probe, last-frame extract, assemble, and contact-sheet."""

from __future__ import annotations

import argparse
import json
import math
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def require_binary(name: str) -> str:
    path = shutil.which(name)
    if path:
        return path
    print(
        f"Error: '{name}' was not found on PATH.\n"
        "Install FFmpeg first:\n"
        "  - Ubuntu/Debian: sudo apt-get update && sudo apt-get install -y ffmpeg\n"
        "  - macOS:         brew install ffmpeg",
        file=sys.stderr,
    )
    sys.exit(1)


def format_cmd(cmd: list[str]) -> str:
    return " ".join(shlex.quote(c) for c in cmd)


def ffprobe_clip(file_path: Path) -> dict[str, Any]:
    ffprobe_bin = require_binary("ffprobe")
    cmd = [
        ffprobe_bin,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed on {file_path}: {res.stderr.strip()}")
    raw = json.loads(res.stdout)
    streams = raw.get("streams", [])
    fmt = raw.get("format", {})
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    fps_str = v_stream.get("r_frame_rate", "0/1") if v_stream else "0/1"
    try:
        num, den = fps_str.split("/")
        fps = round(float(num) / float(den), 3) if float(den) else 0.0
    except Exception:
        fps = 0.0

    duration = float(fmt.get("duration") or (v_stream.get("duration") if v_stream else 0.0) or 0.0)
    return {
        "file": str(file_path),
        "duration_sec": round(duration, 3),
        "width": int(v_stream.get("width", 0)) if v_stream else 0,
        "height": int(v_stream.get("height", 0)) if v_stream else 0,
        "fps": fps,
        "video_codec": v_stream.get("codec_name") if v_stream else None,
        "has_audio": a_stream is not None,
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
    }


def collect_videos(paths: list[str]) -> list[Path]:
    collected: list[Path] = []
    for p_str in paths:
        p = Path(p_str)
        if p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in VIDEO_EXTS:
                    collected.append(child)
        else:
            collected.append(p)
    return collected


def cmd_probe(args: argparse.Namespace) -> int:
    files = collect_videos(args.targets)
    if not files:
        print("Error: no video files found to probe.", file=sys.stderr)
        return 1

    results: list[dict[str, Any]] = []
    for f in files:
        if not f.is_file():
            print(f"Error: file not found: {f}", file=sys.stderr)
            return 1
        results.append(ffprobe_clip(f))

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(f"{'File':<35} {'Res':<11} {'FPS':<7} {'Dur(s)':<8} {'Video':<8} {'Audio'}")
        print("-" * 82)
        for r in results:
            res_str = f"{r['width']}x{r['height']}"
            aud_str = r["audio_codec"] if r["has_audio"] else "NONE"
            print(
                f"{Path(r['file']).name:<35} {res_str:<11} {r['fps']:<7} "
                f"{r['duration_sec']:<8} {str(r['video_codec']):<8} {aud_str}"
            )
    return 0


def cmd_extract_last_frame(args: argparse.Namespace) -> int:
    ffmpeg_bin = "ffmpeg" if args.dry_run else require_binary("ffmpeg")
    video = Path(args.video)
    out_png = Path(args.output)

    if not args.dry_run and not video.is_file():
        print(f"Error: input video not found: {video}", file=sys.stderr)
        return 1

    cmd = [
        ffmpeg_bin,
        "-y",
        "-sseof",
        f"-{abs(args.offset):.3f}",
        "-i",
        str(video),
        "-update",
        "1",
        "-frames:v",
        "1",
        str(out_png),
    ]

    if args.dry_run:
        print("[DRY-RUN] Command:")
        print(format_cmd(cmd))
        return 0

    out_png.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"Error extracting frame:\n{res.stderr}", file=sys.stderr)
        return res.returncode
    print(f"Saved last frame to: {out_png}")
    return 0


def escape_filter_path(path: Path) -> str:
    return str(path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def cmd_assemble(args: argparse.Namespace) -> int:
    ffmpeg_bin = "ffmpeg" if args.dry_run else require_binary("ffmpeg")
    clips = [Path(c) for c in args.clips]
    if not clips:
        print("Error: --clips requires at least one clip.", file=sys.stderr)
        return 1

    width, height = (1920, 1080) if args.aspect == "16:9" else (1080, 1920)
    fps = args.fps
    crossfade = max(0.0, float(args.crossfade))

    clip_meta: list[dict[str, Any]] = []
    dry_run_estimated_dur = False
    for c in clips:
        if c.is_file() and shutil.which("ffprobe"):
            clip_meta.append(ffprobe_clip(c))
        elif not args.dry_run:
            if not c.is_file():
                print(f"Error: clip not found: {c}", file=sys.stderr)
                return 1
            clip_meta.append(ffprobe_clip(c))
        else:
            dry_run_estimated_dur = True
            clip_meta.append({"file": str(c), "duration_sec": 8.0, "has_audio": True})

    if crossfade > 0:
        for meta in clip_meta:
            if meta["duration_sec"] <= crossfade:
                print(
                    f"Error: clip {meta['file']} duration ({meta['duration_sec']}s) must be greater than --crossfade ({crossfade}s).",
                    file=sys.stderr,
                )
                return 1

    cmd: list[str] = [ffmpeg_bin, "-y"]
    for c in clips:
        cmd.extend(["-i", str(c)])

    bgm_index: int | None = None
    if args.bgm:
        bgm_path = Path(args.bgm)
        if not args.dry_run and not bgm_path.is_file():
            print(f"Error: BGM audio file not found: {bgm_path}", file=sys.stderr)
            return 1
        bgm_index = len(clips)
        cmd.extend(["-stream_loop", "-1", "-i", str(bgm_path)])

    filter_parts: list[str] = []
    norm_filter = ",loudnorm=I=-14:TP=-1.5:LRA=11" if args.normalize_audio else ""

    for idx, meta in enumerate(clip_meta):
        filter_parts.append(
            f"[{idx}:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={fps},format=yuv420p[v{idx}]"
        )
        if meta["has_audio"]:
            filter_parts.append(
                f"[{idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo{norm_filter}[a{idx}]"
            )
        else:
            dur = max(0.1, float(meta["duration_sec"]))
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=48000,atrim=0:{dur:.3f}[a{idx}]"
            )

    n = len(clips)
    if n == 1:
        v_joined = "[v0]"
        a_joined = "[a0]"
    elif crossfade <= 0.0:
        concat_inputs = "".join(f"[v{i}][a{i}]" for i in range(n))
        filter_parts.append(f"{concat_inputs}concat=n={n}:v=1:a=1[v_joined][a_joined]")
        v_joined = "[v_joined]"
        a_joined = "[a_joined]"
    else:
        curr_v = "[v0]"
        curr_a = "[a0]"
        acc_dur = float(clip_meta[0]["duration_sec"])
        for idx in range(1, n):
            offset = max(0.0, acc_dur - crossfade)
            next_v = "[v_joined]" if idx == n - 1 else f"[vx{idx}]"
            next_a = "[a_joined]" if idx == n - 1 else f"[ax{idx}]"
            filter_parts.append(
                f"{curr_v}[v{idx}]xfade=transition=fade:duration={crossfade:.3f}:offset={offset:.3f}{next_v}"
            )
            filter_parts.append(
                f"{curr_a}[a{idx}]acrossfade=d={crossfade:.3f}:c1=tri:c2=tri{next_a}"
            )
            curr_v = next_v
            curr_a = next_a
            acc_dur = offset + float(clip_meta[idx]["duration_sec"])
        v_joined = curr_v
        a_joined = curr_a

    if args.subtitles:
        sub_path = Path(args.subtitles)
        if not args.dry_run and not sub_path.is_file():
            print(f"Error: subtitle file not found: {sub_path}", file=sys.stderr)
            return 1
        escaped = escape_filter_path(sub_path)
        filter_parts.append(f"{v_joined}subtitles='{escaped}'[v_out]")
        v_out = "[v_out]"
    else:
        v_out = v_joined

    if bgm_index is not None:
        vol = max(0.0, min(1.0, float(args.bgm_volume)))
        filter_parts.append(
            f"[{bgm_index}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={vol:.3f}[bgm]"
        )
        filter_parts.append(
            f"{a_joined}[bgm]amix=inputs=2:duration=first:dropout_transition=2[a_out]"
        )
        a_out = "[a_out]"
    else:
        a_out = a_joined

    filter_complex = ";".join(filter_parts)
    out_path = Path(args.output)

    cmd.extend(
        [
            "-filter_complex",
            filter_complex,
            "-map",
            v_out,
            "-map",
            a_out,
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
    )

    if args.dry_run:
        if dry_run_estimated_dur and crossfade > 0:
            print("[DRY-RUN NOTE] Clips not found on disk; crossfade offsets assumed 8.0s per clip.")
        print("[DRY-RUN] Command:")
        print(format_cmd(cmd))
        return 0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"Error assembling video:\n{res.stderr}", file=sys.stderr)
        return res.returncode
    print(f"Assembled final video: {out_path}")
    return 0


def cmd_contact_sheet(args: argparse.Namespace) -> int:
    ffmpeg_bin = "ffmpeg" if args.dry_run else require_binary("ffmpeg")
    video = Path(args.video)
    out_png = Path(args.output)

    if not args.dry_run and not video.is_file():
        print(f"Error: input video not found: {video}", file=sys.stderr)
        return 1

    interval = args.interval
    if interval is None:
        if video.is_file() and shutil.which("ffprobe"):
            dur = ffprobe_clip(video)["duration_sec"]
            slots = max(1, args.cols * args.rows)
            interval = max(0.5, round(dur / slots, 2))
        else:
            interval = 2.0

    vf = f"fps=1/{interval},scale=480:-1,tile={args.cols}x{args.rows}"
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(video),
        "-vf",
        vf,
        "-frames:v",
        "1",
        str(out_png),
    ]

    if args.dry_run:
        print("[DRY-RUN] Command:")
        print(format_cmd(cmd))
        return 0

    out_png.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"Error generating contact sheet:\n{res.stderr}", file=sys.stderr)
        return res.returncode
    print(f"Saved visual QA contact sheet to: {out_png}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="FFmpeg post-production pipeline for Google Flow videos.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_probe = sub.add_parser("probe", help="Inspect resolution, fps, duration, and audio streams of clips.")
    p_probe.add_argument("targets", nargs="+", help="Video files or directories")
    p_probe.add_argument("--json", action="store_true", help="Output JSON instead of table")
    p_probe.set_defaults(func=cmd_probe)

    p_last = sub.add_parser("extract-last-frame", help="Extract the final clean frame of a clip for Flow Start-Frame chaining.")
    p_last.add_argument("video", help="Input video file")
    p_last.add_argument("output", help="Output PNG path")
    p_last.add_argument("--offset", type=float, default=0.1, help="Seconds before end of video (default: 0.1)")
    p_last.add_argument("--dry-run", action="store_true", help="Print FFmpeg command without running")
    p_last.set_defaults(func=cmd_extract_last_frame)

    p_asm = sub.add_parser("assemble", help="Normalize, splice, mix BGM/subtitles, and master final MP4.")
    p_asm.add_argument("--clips", nargs="+", required=True, help="Ordered list of clip paths")
    p_asm.add_argument("--output", required=True, help="Output MP4 file")
    p_asm.add_argument("--aspect", choices=["16:9", "9:16"], default="16:9", help="Output aspect ratio")
    p_asm.add_argument("--fps", type=int, default=24, help="Target frame rate (default: 24)")
    p_asm.add_argument("--crossfade", type=float, default=0.0, help="Crossfade duration in seconds (default: 0.0)")
    p_asm.add_argument("--bgm", help="Optional background music audio file (e.g., Lyria 3 Pro stem)")
    p_asm.add_argument("--bgm-volume", type=float, default=0.18, help="BGM mix volume 0.0-1.0 (default: 0.18)")
    p_asm.add_argument("--subtitles", help="Optional .srt subtitle file to burn in")
    p_asm.add_argument("--normalize-audio", action="store_true", help="Apply EBU R128 -14 LUFS loudnorm per clip")
    p_asm.add_argument("--dry-run", action="store_true", help="Print FFmpeg command without running")
    p_asm.set_defaults(func=cmd_assemble)

    p_qa = sub.add_parser("contact-sheet", help="Render a tiled contact sheet PNG for visual QA inspection.")
    p_qa.add_argument("--video", required=True, help="Input assembled video")
    p_qa.add_argument("--output", required=True, help="Output PNG grid path")
    p_qa.add_argument("--cols", type=int, default=4, help="Grid columns (default: 4)")
    p_qa.add_argument("--rows", type=int, default=3, help="Grid rows (default: 3)")
    p_qa.add_argument("--interval", type=float, default=None, help="Sampling interval in seconds (auto if omitted)")
    p_qa.add_argument("--dry-run", action="store_true", help="Print FFmpeg command without running")
    p_qa.set_defaults(func=cmd_contact_sheet)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
