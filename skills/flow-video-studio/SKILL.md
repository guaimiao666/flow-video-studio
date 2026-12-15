---
name: flow-video-studio
description: >-
  Use this skill when the user wants to plan, script, storyboard, prompt,
  automate, or assemble AI videos, short films, commercials, animations, or
  YouTube Shorts/Reels using Google Antigravity paired with Google Flow
  (flow.google.com, Gemini Omni Flash 1.2, Veo 3.1 Lite, Nano Banana 3,
  SceneBuilder, Flow Tools, Lyria 3 Pro) and local FFmpeg post-production.
  Triggers on requests in Chinese or English involving Google Flow video
  workflows, Antigravity + Flow automation, Veo/Omni prompting, character
  consistency pipelines, or end-to-end AI filmmaking.
---

# Antigravity + Google Flow Video Studio (`flow-video-studio`)

An industrialized, high-efficiency and high-quality video production workflow combining **Google Antigravity** (Director, Visual Bible Architect, Prompt Engineer, Credit Auditor, Browser Driver, FFmpeg Assembler) with **Google Flow** (`https://flow.google.com/`).

## 1. Core Division of Labor (高效高质分工原则)

- **Antigravity owns**: Brief intake, Visual Bible (`bible.json`), structured storyboard (`storyboard.json` & `storyboard.md`), 7-block + 4-layer audio prompt engineering, automated credit/constraint linting, browser orchestration, visual QA, and FFmpeg post-assembly.
- **Google Flow owns**: Character & Keyframe asset generation (**Nano Banana 3** / **2 Lite**), video & native audio generation (**Omni Flash 1.2** & **Veo 3.1 Lite**), multi-turn clip editing, SceneBuilder sequencing, **Flow Tools** (`CaptionCast`, `ThumbnailForge`, `Mondo Sónico`, `Pocket Studio`, `Character Arc`), and **Flow Music** (`Lyria 3 Pro`).
- **Manual Mode Rule (效率关键)**: Keep Flow's built-in **Flow Agent OFF (Manual Mode)** during batch generation for fast, deterministic execution—avoiding Flow Agent's ~2 min reply latency and daily chat caps. Use Flow's **Agent Instructions** only when doing optional interactive brainstorming inside Flow.

## 2. Three Execution Modes (执行模式路由)

Detect the active environment and user intent at Stage 0:

1. **Mode A — Checkpoint Browser Automation (默认模式)**:
   - Delegate Flow UI operations to Antigravity's `browser` subagent (`Model: "flash"`), reusing the same conversation tab via `send_message`.
   - Always check live `Generating will use <N> credits` before clicking **Start generation** or paid `4K` upscaling (`50 credits`), and ask user confirmation before spending credits on a batch or final render.
2. **Mode B — Full-Auto Browser Pipeline (全自动模式)**:
   - Activated **only** when the user explicitly requests `"全自动"`, `"auto mode"`, `"full-auto"`, or `"run unattended"`.
   - Executes Character/Ingredient setup, Pilot-3 QA, full batching, `1080p` upscaling, and downloads end-to-end.
   - **Hard Safety Pauses**: Even in Full-Auto Mode, immediately pause and hand back to the user on Google Sign-In, 2FA/SSO, CAPTCHA, or credit/payment walls. Never attempt to bypass auth or bot gates.
3. **Mode C — Prompt-Pack + Asset-Prep + Local Post-Assembly (云端沙盒/未登录降级模式)**:
   - Used when running in a headless/remote sandbox without interactive Flow login, or when the user prefers manual execution inside Flow.
   - Outputs the complete Visual Bible, validated `storyboard.json`/`storyboard.md`, generated reference/start-frame stills (`generate_image`), copy-ready Flow prompt sheets, credit breakdown, and FFmpeg assembly scripts.

## 3. Six-Stage Production Pipeline (六阶段工业化流程)

### Stage 0: Brief Intake & Spec Lock
Before writing prompts, lock these parameters (ask briefly only if missing):
- **Aspect Ratio**: `16:9` (YouTube/横屏电影) or `9:16` (Shorts/Reels/竖屏). *Never prompt native `1:1` (unsupported by Veo/Omni).*
- **Target Runtime & Beat Count**: Map to 4s–15s clips (recommended sweet spot: **6–10s per shot**; 11–15s incurs 2x per-second billing on Omni Flash 1.2 and loses free `1080p` upscaling).
- **Visual Style, Audio Language & Plan Tier**: `free` (50 cr/day, ≤10s, peak-hour throttling 14:00–17:00 UTC), `plus`, `pro`, or `ultra`.
- **Execution Mode**: Mode A (Checkpoint), Mode B (Full-Auto), or Mode C (Prompt-Pack).

### Stage 1: Visual Bible, Storyboard & Automated Lint
1. Read `./references/storyboard-template.md` and `./references/prompt-architecture.md`.
2. Lock recurring subjects, props, palette (HEX), lighting, lens aesthetic, and voice profiles in `bible.json`.
3. Build `storyboard.json` and human-readable `storyboard.md` using the 7-block order (`Camera → Subject → Action → Scene → Lighting → Style → Audio`) and verbatim Bible anchors.
4. Run the automated pre-flight validator before touching credits:
   ```bash
   python3 scripts/validate_storyboard.py <path/to/storyboard.json> --plan <free|plus|pro|ultra>
   ```
   Fix all `[ERROR]` items (missing audio cues, token overflow >1024, invalid duration/aspect ratio) and review `[WARN]` credit optimizations.

### Stage 2: Asset-First Keyframes & Ingredients (一致性基石)
1. Create a named Flow Project and organize Collections: `01_Characters`, `02_Keyframes`, `03_Drafts_360p`, `04_Finals`.
2. **Anchor characters & key shots first** (never rely on text-only prompts for multi-shot characters):
   - In Flow UI: Use **Nano Banana 3** (up to 14 reference images, object-level edits, HEX color lock) or **Nano Banana 2 Lite** (0 credits for ideation) to generate Character Turnaround Sheets and Start/End Keyframes.
   - Offline / Mode C: Use `generate_image` and stage local uploads into `<Artifact Directory Path>/browser_sandbox/uploads/<filename>`.
3. Always append clean-frame guardrails (`clean borderless frame without text overlays, titles, watermarks, or signatures`) to avoid stray typography.

### Stage 3: Draft-First Video Pass & Rule-of-3 Pilot
1. Read `./references/flow-ui-automation.md` and `./references/consistency-and-editing.md`.
2. **Draft Settings**: Set resolution to **`360p`** (1 cr/sec on Omni Flash 1.2) and output multiplier to **`x1`** (never `x2`/`x4` on unverified prompts).
3. **Rule-of-3 Pilot**: For projects with >4 shots, generate only **3 core anchor shots** first (Hook + Hero Character Close-up + Key Transition).
4. **Visual QA & Iteration**:
   - Inspect clips against the 6-point QA rubric (Identity, Motion Physics, Framing, Audio Sync, Clean Frame, Continuity).
   - Prefer **Omni Flash 1.2 multi-turn conversational editing** (change lighting/weather/background on an existing clip) or **single-variable prompt tweaks** over blind full re-rolls.
   - For seamless multi-shot continuity, use **Last-Frame Chaining**: extract the clean final frame (`Save frame` in Flow Clip Editor, or `python3 scripts/assemble_video.py extract-last-frame`) and feed it as the Start Frame (`Frames to Video`) for the next shot.

### Stage 4: Final Render, Upscaling & Flow Tools Polish
1. **Smart Model Routing at `720p`**:
   - **Omni Flash 1.2**: Hero shots, spoken dialogue, `Frames to Video`, `Ingredients to Video`, `Omni Extend`, and clips needing conversational edits (`3 cr/sec` for s1–10; `6 cr/sec` for s11–15).
   - **Veo 3.1 Lite**: Text-to-video B-roll, establishing landscapes, and abstract motion (`8s` flat **`10 credits`** vs `24 credits` on Omni Flash 1.2; **`5 credits`** on Ultra).
2. **Upscaling**:
   - Paid subscribers (`Plus/Pro/Ultra`): Apply free **`1080p Upscaled`** on approved ≤10s clips.
   - **`4K Upscaled`** (`50 credits/clip`, Ultra only): Always require explicit confirmation in Checkpoint Mode.
3. **Optional Flow Tools & Music Polish**:
   - Subtitles: **CaptionCast** | Thumbnails: **ThumbnailForge** | Extra Angles: **Pocket Studio** | SFX/Score: **Mondo Sónico** or **Flow Music (Lyria 3 Pro)**.
4. **Immediate Download**: Flow stores server-side renders temporarily—download all approved clips immediately to your local project folder.

### Stage 5: Local FFmpeg Post-Assembly & Visual QA Delivery
1. Inspect local clips via `probe`, assemble cleanly with uniform 24fps, resolution (`1920x1080` or `1080x1920`), optional `xfade` transitions, EBU R128 `-14 LUFS` loudness normalization, BGM ducking, and burned-in SRT subtitles:
   ```bash
   python3 scripts/assemble_video.py probe <clips_dir>
   python3 scripts/assemble_video.py assemble --clips <c1 c2 ...> --output final.mp4 --aspect 16:9 --normalize-audio
   python3 scripts/assemble_video.py contact-sheet --video final.mp4 --output qa_sheet.png
   ```
2. View `qa_sheet.png` via `view_file` for final continuity/artifact sign-off before delivering `final.mp4` and project files to the user.

## 4. Bundled References & Scripts

Read detailed specifications on demand (or load via `get_skill_resources` for `flow-video-studio`):
- **Prompting & Audio Formulas**: [references/prompt-architecture.md](./references/prompt-architecture.md)
- **Browser Automation, Models & Credit Matrix**: [references/flow-ui-automation.md](./references/flow-ui-automation.md)
- **Character Consistency, Chaining & Post-Production**: [references/consistency-and-editing.md](./references/consistency-and-editing.md)
- **Bible & Storyboard Schemas + Worked Example**: [references/storyboard-template.md](./references/storyboard-template.md)
- **Pre-Flight Storyboard & Budget Validator**: [scripts/validate_storyboard.py](./scripts/validate_storyboard.py)
- **FFmpeg Probe, Last-Frame Extractor & Assembler**: [scripts/assemble_video.py](./scripts/assemble_video.py)
