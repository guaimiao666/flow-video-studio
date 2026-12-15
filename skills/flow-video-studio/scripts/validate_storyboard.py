#!/usr/bin/env python3
"""Pre-flight validator and credit budget estimator for Google Flow storyboards."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

VALID_ASPECT_RATIOS = {"16:9", "9:16"}
VALID_MODELS = {"omni-flash-1.2", "veo-3.1-lite"}
VALID_MODES = {"t2v", "ingredients", "frames", "extend"}
VALID_PLANS = {"free", "plus", "pro", "ultra"}

PLAN_QUOTAS = {
    "free": {"daily": 50, "monthly_bonus": 0, "max_omni_sec": 10, "free_1080p": False, "4k": False},
    "plus": {"daily": 50, "monthly_bonus": 200, "max_omni_sec": 15, "free_1080p": True, "4k": False},
    "pro": {"daily": 50, "monthly_bonus": 1000, "max_omni_sec": 15, "free_1080p": True, "4k": False},
    "ultra": {"daily": 50, "monthly_bonus": 10000, "max_omni_sec": 15, "free_1080p": True, "4k": True},
}

AUDIO_CUE_PATTERNS = [
    re.compile(r"\b(?:SFX|Ambient(?:\s+noise)?|Score|Audio)\s*:", re.IGNORECASE),
    re.compile(r'["\u201c][^"\u201d]{2,}["\u201d]'),
]

FPS_ANTI_PATTERNS = re.compile(r"\b(?:60|120|240)\s*fps\b", re.IGNORECASE)
SQUARE_ANTI_PATTERNS = re.compile(r"\b(?:1:1|square\s+(?:video|frame|aspect))\b", re.IGNORECASE)
NEGATIVE_PHRASING_RE = re.compile(
    r"\bno\s+(?!(?:text|titles?|watermarks?|captions?|signatures?|logos?|overlays?|dialogue|music|score)\b)([a-z]{3,})\b",
    re.IGNORECASE,
)

TIMESTAMP_RE = re.compile(r"\[\d{2}:\d{2}\s*-\s*\d{2}:\d{2}\]")


def estimate_tokens(text: str) -> tuple[int, int]:
    words = len(re.findall(r"\S+", text))
    return words, math.ceil(words * 1.35)


def check_contradictory_camera(text: str) -> list[str]:
    issues: list[str] = []
    if TIMESTAMP_RE.search(text):
        segments = TIMESTAMP_RE.split(text)
    else:
        segments = [text]

    for seg in segments:
        low = seg.lower()
        has_wide = bool(re.search(r"\b(?:wide\s+shot|establishing\s+shot|aerial\s+view)\b", low))
        has_ecu = bool(re.search(r"\b(?:extreme\s+close-up|macro\s+close-up)\b", low))
        if has_wide and has_ecu:
            issues.append("Contradictory framing in same beat: combines wide/aerial shot with extreme close-up/macro.")

        has_static = bool(re.search(r"\bstatic(?:\s+locked-off)?\b", low))
        has_motion = bool(
            re.search(r"\b(?:handheld|tracking\s+shot|dolly\s+(?:in|out|shot)|crane\s+(?:up|down|shot)|orbiting)\b", low)
        )
        if has_static and has_motion:
            issues.append("Contradictory camera motion in same beat: combines 'static' with active movement ('handheld/tracking/dolly/crane').")
    return issues


def calc_omni_credits(duration_sec: int, resolution: str) -> int:
    base_sec = min(duration_sec, 10)
    extra_sec = max(0, duration_sec - 10)
    if resolution == "360p":
        return base_sec * 1 + extra_sec * 2
    return base_sec * 3 + extra_sec * 6


def calc_veo_lite_credits(plan: str) -> int:
    return 5 if plan == "ultra" else 10


def validate_storyboard(data: dict[str, Any], cli_plan: str | None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    hints: list[str] = []

    project_title = data.get("project_title")
    if not isinstance(project_title, str) or not project_title.strip():
        errors.append("[Project] Missing or empty 'project_title'.")

    aspect_ratio = data.get("aspect_ratio")
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        errors.append(
            f"[Project] Invalid 'aspect_ratio': {aspect_ratio!r}. Must be '16:9' or '9:16' (1:1 is unsupported natively in Veo/Omni)."
        )

    plan = (cli_plan or data.get("plan_tier") or "pro").lower()
    if plan not in VALID_PLANS:
        errors.append(f"[Project] Invalid 'plan_tier': {plan!r}. Must be one of {sorted(VALID_PLANS)}.")
        plan = "pro"

    target_upscale = str(data.get("target_upscale", "1080p" if plan != "free" else "720p")).lower()
    if target_upscale not in {"none", "720p", "1080p", "4k"}:
        warnings.append(f"[Project] Unrecognized 'target_upscale': {target_upscale!r}. Expected 'none', '720p', '1080p', or '4k'.")

    if target_upscale == "1080p" and not PLAN_QUOTAS[plan]["free_1080p"]:
        warnings.append("[Project] '1080p' upscaling is not available on the 'free' plan; final clips remain 720p.")
    if target_upscale == "4k" and not PLAN_QUOTAS[plan]["4k"]:
        errors.append(f"[Project] '4K' upscaling (50 cr/clip) requires the 'ultra' plan (current plan: '{plan}').")

    shots = data.get("shots")
    if not isinstance(shots, list) or len(shots) == 0:
        errors.append("[Project] 'shots' must be a non-empty list.")
        shots = []

    draft_total = 0
    final_total = 0
    upscale_total = 0
    potential_savings = 0
    total_runtime_sec = 0
    shot_summaries: list[dict[str, Any]] = []

    seen_ids: set[str] = set()
    for idx, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            errors.append(f"[Shot #{idx}] Shot entry must be a JSON object.")
            continue

        sid = str(shot.get("shot_id") or f"Shot#{idx}")
        if sid in seen_ids:
            warnings.append(f"[{sid}] Duplicate shot_id detected.")
        seen_ids.add(sid)

        model = str(shot.get("model", "")).lower()
        if model not in VALID_MODELS:
            errors.append(f"[{sid}] Invalid model {model!r}. Must be 'omni-flash-1.2' or 'veo-3.1-lite'.")

        mode = str(shot.get("mode", "t2v")).lower()
        if mode not in VALID_MODES:
            errors.append(f"[{sid}] Invalid mode {mode!r}. Must be one of {sorted(VALID_MODES)}.")

        dur = shot.get("duration_sec")
        if not isinstance(dur, int) or dur <= 0:
            errors.append(f"[{sid}] 'duration_sec' must be a positive integer (got {dur!r}).")
            dur = 8
        total_runtime_sec += dur

        if model == "omni-flash-1.2":
            max_sec = PLAN_QUOTAS[plan]["max_omni_sec"]
            if dur < 3 or dur > 15:
                errors.append(f"[{sid}] Omni Flash 1.2 duration must be 3–15s (got {dur}s).")
            elif dur > max_sec:
                errors.append(
                    f"[{sid}] Omni Flash 1.2 duration {dur}s exceeds '{plan}' plan limit of {max_sec}s."
                )
            elif dur > 10:
                warnings.append(
                    f"[{sid}] Duration {dur}s (>10s) triggers 2x per-second surcharge on seconds 11–15 and loses free 1080p upscaling."
                )
        elif model == "veo-3.1-lite":
            if dur not in {4, 6, 8}:
                errors.append(f"[{sid}] Veo 3.1 Lite only supports 4, 6, or 8 seconds (got {dur}s).")
            if mode in {"ingredients", "extend"}:
                warnings.append(
                    f"[{sid}] Mode '{mode}' is best handled by 'omni-flash-1.2'; Veo 3.1 Lite lacks full reference/extension support."
                )

        if mode in {"ingredients", "frames"}:
            refs = shot.get("references", [])
            if not isinstance(refs, list) or len(refs) == 0:
                warnings.append(f"[{sid}] Mode is '{mode}' but 'references' list is empty.")

        draft_mult = shot.get("draft_output_count", shot.get("output_count", 1))
        if not isinstance(draft_mult, int) or draft_mult < 1:
            errors.append(f"[{sid}] 'draft_output_count' must be >= 1.")
            draft_mult = 1
        elif draft_mult > 1:
            warnings.append(f"[{sid}] Draft multiplier is x{draft_mult}; set x1 during Stage 3 drafts to avoid burning credits.")

        prompt_text = str(shot.get("prompt", "")).strip()
        camera_text = str(shot.get("camera", "")).strip()
        audio_text = str(shot.get("audio", "")).strip()

        if not prompt_text:
            errors.append(f"[{sid}] Missing or empty 'prompt'.")

        combined_for_audio = f"{prompt_text}\n{audio_text}".strip()
        has_audio_cue = any(p.search(combined_for_audio) for p in AUDIO_CUE_PATTERNS) or bool(audio_text)
        if not has_audio_cue:
            errors.append(
                f"[{sid}] Missing audio cues (native audio is always on). Add 'Ambient noise:', 'SFX:', 'Score:', or quoted dialogue."
            )

        words, est_tokens = estimate_tokens(prompt_text)
        if est_tokens > 1024:
            errors.append(f"[{sid}] Prompt estimated at ~{est_tokens} tokens ({words} words), exceeding 1,024-token ceiling.")
        elif words > 300:
            warnings.append(f"[{sid}] Prompt has {words} words (>300); models may drop trailing constraints.")

        cam_issues = check_contradictory_camera(f"{camera_text}. {prompt_text}" if camera_text else prompt_text)
        for ci in cam_issues:
            warnings.append(f"[{sid}] {ci}")

        if FPS_ANTI_PATTERNS.search(prompt_text):
            warnings.append(
                f"[{sid}] Found '60fps/120fps' in prompt; Flow always outputs 24fps. Use 'slow motion' or 'high-speed camera look' instead."
            )

        if SQUARE_ANTI_PATTERNS.search(prompt_text):
            warnings.append(
                f"[{sid}] Found '1:1' or 'square' in prompt prose; set aspect_ratio ('16:9' or '9:16') in Flow UI instead."
            )

        neg_matches = NEGATIVE_PHRASING_RE.findall(prompt_text)
        if neg_matches:
            warnings.append(
                f"[{sid}] Bare negative phrasing detected ('no {', no '.join(neg_matches[:3])}'); reframe positively to avoid unwanted artifacts."
            )

        # Credit math
        if model == "omni-flash-1.2":
            draft_cr = calc_omni_credits(dur, "360p") * draft_mult
            final_cr = calc_omni_credits(dur, "720p")
            if dur == 8 and mode == "t2v" and not shot.get("multi_turn_edit", False):
                veo_cost = calc_veo_lite_credits(plan)
                saving = final_cr - veo_cost
                if saving > 0:
                    potential_savings += saving
                    hints.append(
                        f"[{sid}] 8s T2V shot on Omni Flash 1.2 costs {final_cr} cr at 720p; switching final render to 'veo-3.1-lite' costs {veo_cost} cr (saves {saving} cr)."
                    )
        elif model == "veo-3.1-lite":
            draft_cr = calc_veo_lite_credits(plan) * draft_mult
            final_cr = calc_veo_lite_credits(plan)
        else:
            draft_cr = 0
            final_cr = 0

        up_cr = 50 if (target_upscale == "4k" and plan == "ultra" and dur <= 10) else 0
        draft_total += draft_cr
        final_total += final_cr
        upscale_total += up_cr

        shot_summaries.append(
            {
                "shot_id": sid,
                "model": model,
                "mode": mode,
                "duration_sec": dur,
                "words": words,
                "est_tokens": est_tokens,
                "draft_credits": draft_cr,
                "final_credits": final_cr,
                "upscale_credits": up_cr,
            }
        )

    if len(shots) > 4:
        pilot_count = sum(1 for s in shots if isinstance(s, dict) and s.get("pilot_priority"))
        if pilot_count == 0:
            hints.append(
                f"[Project] Storyboard has {len(shots)} shots (>4). Mark 3 key shots with 'pilot_priority': true for Stage 3 Rule-of-3 QA."
            )

    grand_total = draft_total + final_total + upscale_total
    quota = PLAN_QUOTAS[plan]
    monthly_est = quota["daily"] * 30 + quota["monthly_bonus"]
    if plan == "free" and grand_total > quota["daily"]:
        warnings.append(
            f"[Budget] Total {grand_total} credits exceeds Free plan's {quota['daily']} daily credits; split drafts/finals across days or upgrade."
        )

    return {
        "valid": len(errors) == 0,
        "project_title": project_title,
        "aspect_ratio": aspect_ratio,
        "plan_tier": plan,
        "target_upscale": target_upscale,
        "shot_count": len(shot_summaries),
        "total_runtime_sec": total_runtime_sec,
        "credits": {
            "draft_360p_pass": draft_total,
            "final_720p_pass": final_total,
            "upscale": upscale_total,
            "grand_total": grand_total,
            "potential_veo_lite_savings": potential_savings,
            "plan_daily_credits": quota["daily"],
            "plan_monthly_estimate": monthly_est,
        },
        "shots": shot_summaries,
        "errors": errors,
        "warnings": warnings,
        "optimization_hints": hints,
    }


def print_human_report(report: dict[str, Any]) -> None:
    status = "PASS" if report["valid"] else "FAIL"
    print(f"=== Flow Storyboard Validation: {status} ===")
    print(
        f"Project: {report['project_title']} | Aspect: {report['aspect_ratio']} | "
        f"Plan: {report['plan_tier']} | Upscale: {report['target_upscale']} | "
        f"Shots: {report['shot_count']} ({report['total_runtime_sec']}s total)"
    )
    cr = report["credits"]
    print(
        f"Credits: Draft(360p)={cr['draft_360p_pass']} + Final(720p)={cr['final_720p_pass']} "
        f"+ Upscale={cr['upscale']} => TOTAL={cr['grand_total']} cr "
        f"(Daily allowance: {cr['plan_daily_credits']}, Monthly est: ~{cr['plan_monthly_estimate']})"
    )
    if cr["potential_veo_lite_savings"] > 0:
        print(f"Potential Veo 3.1 Lite savings: -{cr['potential_veo_lite_savings']} cr")

    if report["shots"]:
        print("\nShots:")
        for s in report["shots"]:
            print(
                f"  - {s['shot_id']}: {s['model']} ({s['mode']}, {s['duration_sec']}s) | "
                f"{s['words']}w (~{s['est_tokens']} tok) | Draft={s['draft_credits']} cr, "
                f"Final={s['final_credits']} cr, Upscale={s['upscale_credits']} cr"
            )

    if report["errors"]:
        print("\n[ERRORS]:")
        for e in report["errors"]:
            print(f"  ✗ {e}")

    if report["warnings"]:
        print("\n[WARNINGS]:")
        for w in report["warnings"]:
            print(f"  ! {w}")

    if report["optimization_hints"]:
        print("\n[OPTIMIZATION HINTS]:")
        for h in report["optimization_hints"]:
            print(f"  * {h}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Google Flow storyboard.json and estimate credit cost.")
    parser.add_argument("storyboard", help="Path to storyboard.json")
    parser.add_argument("--plan", choices=sorted(VALID_PLANS), help="Override plan tier (free|plus|pro|ultra)")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures (exit code 1)")
    args = parser.parse_args()

    path = Path(args.storyboard)
    if not path.is_file():
        print(f"Error: storyboard file not found: {path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON in {path}: {exc}", file=sys.stderr)
        return 1

    if not isinstance(data, dict):
        print("Error: storyboard root must be a JSON object.", file=sys.stderr)
        return 1

    report = validate_storyboard(data, args.plan)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print_human_report(report)

    if not report["valid"]:
        return 1
    if args.strict and report["warnings"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
