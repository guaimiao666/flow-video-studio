# Character Consistency, Chaining & Post-Production Guide

High-quality AI video feels directed rather than stitched from unrelated clips. Use this playbook to lock visual identity, chain seamless cuts, leverage **Flow Tools**, and master final output in **FFmpeg**.

---

## 1. The 3-Tier Consistency Hierarchy (强弱优先级)

Always pick the highest feasible tier for your shot:

| Tier | Mechanism | Reliability | Cost / Setup | When to Use |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1 (Strongest)** | **Nano Banana 3 Character/Asset Sheets + `Ingredients to Video` or `Frames to Video`** | Holds face, wardrobe, & product details across 10+ shots | Medium setup; works cleanly on Omni Flash 1.2 (up to 14 Nano Banana 3 refs; 3+ Flow ingredients) | Recurring protagonists, branded products, consistent interiors |
| **Tier 2 (Seamless Continuity)** | **Last-Frame Chaining** (`Save frame` / `extract-last-frame` → `Frames to Video`) | Exact pose, lighting, and spatial match at cut points | Low setup (uses prior clip's final frame) | Continuous action, camera push-ins extending >10s, morphing transitions |
| **Tier 3 (Baseline)** | **Verbatim JSON Bible Anchors** (`bible.json` pasted word-for-word) | Prevents major drift across 3–5 shots; minor facial variance remains | Zero extra assets; works on `Veo 3.1 Lite` too | Rapid 360p prototyping, secondary background extras, budget B-roll |

---

## 2. Generation Mode Decision Matrix

Choose the exact Flow mode per shot in `storyboard.json`:

| Mode | Input | Use When... | Avoid When... |
| :--- | :--- | :--- | :--- |
| **`Text to Video` (`t2v`)** | Prompt only | Establishing shots, B-roll, abstract visuals, or `Veo 3.1 Lite` budget scenes | Shot features a recurring protagonist or exact branded product |
| **`Ingredients to Video` (`ingredients`)** | 1–3+ reference images (Character + Prop + Environment/Style) + Prompt | Combining locked character + specific object + new camera angle/location | You only need an exact motion bridge between two fixed frames |
| **`Frames to Video` (`frames`)** | Start Frame image (+ optional End Frame image) + Prompt | Locking opening composition, **Last-Frame Chaining**, or controlled A→B visual transitions | Character needs to turn 180° to reveal unseen back details not shown in frames |
| **`Omni Extend`** | Existing Flow clip + continuation prompt | Extending a great shot past 10s (paid subscribers only; billed per added second) | Transition requires a hard angle cut (better to generate a fresh shot via Ingredients) |
| **Multi-Turn Clip Edit** | Existing Omni Flash 1.2 clip + targeted edit prompt | Keeping motion/blocking intact while fixing weather, lighting, time of day, or background props | Camera angle or core blocking is broken (regenerate at `360p` instead) |

---

## 3. Seamless Last-Frame Chaining Protocol

To bridge Shot $N$ into Shot $N+1$ without jarring pop-cuts:

1. Generate and approve Shot $N$ (preferably once `720p` or clean `360p` draft blocking is locked).
2. Extract the cleanest frame near the end of Shot $N$:
   - **Inside Flow**: Open Shot $N$ in Flow's Clip/Scene Editor (`/project/<id>/edit/<clipId>`) and click **`Save frame`** on the desired end frame so it saves straight into your project asset library.
   - **Locally (FFmpeg)**:
     ```bash
     python3 scripts/assemble_video.py extract-last-frame clips/shot_01.mp4 keyframes/shot_01_last.png
     ```
     *Tip*: Visually inspect `shot_01_last.png` with `view_file`—if the absolute last frame has motion blur, step back `0.2s–0.4s` cleanly or let Flow pick the sharpest pause frame.
3. Start Shot $N+1$ in **`Frames to Video`** mode with `shot_01_last.png` as the **Start Frame** (and optionally a Nano Banana 3 target frame as **End Frame**).
4. Keep overlapping action verbs smooth (`"continuing forward from a slight turn, the camera glides closer..."`) and avoid contradicting the Start Frame's lighting or wardrobe.

---

## 4. SceneBuilder vs Local FFmpeg Post-Production

| Workflow Need | **Google Flow SceneBuilder** | **Local FFmpeg (`assemble_video.py`)** |
| :--- | :--- | :--- |
| Rough timeline pacing & clip order check | Ideal (zero export wait) | Overkill for roughs |
| Quick `Omni Extend` or `Save frame` | Native inside Flow Editor | Not possible |
| Exact `24fps` frame-accurate cuts & `xfade` transitions | Limited precision | **Required** |
| Consistent EBU R128 `-14 LUFS` loudness across mixed clips | Not available | **Required** |
| External voiceover / **Lyria 3 Pro** BGM ducking + `.srt` captions | Basic | **Required** |
| Aspect re-framing / high-bitrate H.264 delivery (`1080p` / `9:16`) | Fixed tiers | **Required** |

**Best Practice**: Use **SceneBuilder** inside Flow for rough pacing, frame extraction, and `Omni Extend`, download all individual `1080p` (or `720p`) clips locally, and run **`assemble_video.py`** for final mastering.

---

## 5. Flow Tools & Audio Ecosystem Quick Guide

Leverage Flow's zero-credit / built-in creative utilities (`/project/<id>/tools`) in Stage 4 instead of building side tools from scratch:

- **`CaptionCast`**: Generates animated multilingual captions directly for Shorts/Reels (`9:16`).
- **`ThumbnailForge`**: Creates high-CTR social thumbnails matched to your project's visual style.
- **`Mondo Sónico`**: Dedicated sound design pass when a clip's native foley needs extra punch.
- **`Flow Music (Lyria 3 Pro)`**: Generates custom instrumental score stems inside the same Flow project (export stem and mix at `-18dB` to `-22dB` / `--bgm-volume 0.18` in `assemble_video.py`).
- **`Pocket Studio`**: Generates extra coverage/camera angles from a single reference video clip.
- **`Character Arc` & `Character Poster`**: Age progression variations and stylized character key art.
- **`SwissFlow Studio` & `CollageMotion Pro`**: Clean motion-graphics title cards and animated collage inserts.

*(Custom tool creation/remixing in `Create tool` requires a paid Google AI subscription; using prebuilt Flow Tools works on all plans.)*

---

## 6. Six-Point Visual QA Rubric (Stage 3 & Stage 5 Gate)

Before promoting any `360p` draft to `720p`/`1080p`—or before delivering `final.mp4`—score every clip against these 6 checks:

1. **Identity Lock**: Face, hair, clothing, and product logo match `bible.json` / Nano Banana 3 reference sheet without morphing.
2. **Motion & Physics**: Natural limb articulation, gravity, liquid/cloth flow, and no extra fingers or floating objects.
3. **Framing & Composition**: Follows requested shot size and camera movement (`16:9` / `9:16` safe margins respected; no heads cropped).
4. **Audio Sync & Clarity**: Dialogue lip-sync aligns cleanly; ambient bed is natural; no robotic hiss or sudden audio clipping.
5. **Clean Frame**: Zero stray watermarks, gibberish text overlays, or unintended artist signatures.
6. **Cut Continuity**: Lighting direction, color temperature, and screen direction match adjacent shots (`qa_sheet.png` check).

### Local Mastering Spec (`assemble_video.py`)
- **Video Codec**: H.264 High Profile (`libx264`), `yuv420p`, CRF `18`, constant **`24fps`**.
- **Resolution**: `1920x1080` (`16:9`) or `1080x1920` (`9:16`), letterboxed/pillarboxed cleanly only if mixed aspect inputs occur.
- **Audio Codec**: AAC `192 kbps`, `48 kHz` stereo, loudness normalized to **`-14 LUFS`** (`loudnorm=I=-14:TP=-1.5:LRA=11`).
- **Final Verification**: Always generate `qa_sheet.png` via `assemble_video.py contact-sheet` and inspect it with `view_file` before final handoff.
