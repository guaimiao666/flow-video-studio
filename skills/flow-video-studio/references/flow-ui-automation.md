# Google Flow UI Automation, Models & Credit Matrix

Operational runbook for driving **Google Flow** (`https://flow.google.com/`) efficiently via Antigravity's `browser` subagent, managing credits, and enforcing safety guardrails.

---

## 1. Entry Point & Browser Subagent Contract

- **Canonical URL**: Navigate directly to `https://flow.google.com/` (avoids legacy `labs.google` redirect hops).
- **Subagent Model & Session Reuse**:
  - Launch with `invoke_subagent(TypeName="browser", Model="flash", Role="Google Flow Browser Operator", ...)`.
  - **Reuse the same browser subagent** via `send_message` across Stage 2–4 so the open Flow project tab, authenticated session, and uploaded ingredients remain intact. Do not kill the browser subagent between shots.
- **File Staging Paths** (sandbox isolation rules):
  - **Uploads** (character sheets, keyframes, logos for `Upload media`): copy single-segment filenames into `<Artifact Directory Path>/browser_sandbox/uploads/<filename>` and pass the bare `<filename>` to file pickers.
  - **Visual Reference / QA Inspection**: copy expected reference frames into `<Artifact Directory Path>/browser_sandbox/references/<filename>` and pass the full path `<Artifact Directory Path>/browser_sandbox/references/<filename>` if asking the browser subagent to inspect via `read_file`.
- **Fast-Path Auth Check**: On landing at `https://flow.google.com/`, verify logged-in DOM/visual state (`+ New project`, `/project/<id>`, account avatar, or active project workspace). If redirected to `accounts.google.com` or shown a sign-in button, **pause immediately**.

---

## 2. Verified Google Flow Model & Credit Reference (Dec 2026)

> [!NOTE]
> Verify exact live UI labels in Flow's model picker if Google rolls out updates (`Veo 3.1 Fast`, `Veo 3.1 Quality`, `Omni Flash 1.1`, and `Veo Extend` were retired Nov–Dec 2026).

### Video & Image Models

| Model | Role in Workflow | Duration / Specs | Credit Cost (x1) | Best Used For |
| :--- | :--- | :--- | :--- | :--- |
| **Omni Flash 1.2** *(Default)* | Primary video + synced audio model; supports multi-turn clip editing & `Omni Extend` | **3–15s** (Free capped at **10s**); `360p` / `720p` (`1080p` / `4K` via upscale) | **`360p`**: `1 cr/sec` (s1–10), `2 cr/sec` (s11–15)<br>**`720p`**: `3 cr/sec` (s1–10), `6 cr/sec` (s11–15)<br>*(Edit/Extend = same rate per sec)* | Hero shots, dialogue, `Frames to Video`, `Ingredients to Video`, conversational clip edits |
| **Veo 3.1 Lite** | Cost-efficient video + native audio model | **4s, 6s, or 8s** fixed steps; `16:9` or `9:16` | **Flat `10 credits/clip`** (`Ultra` plan: **`5 credits/clip`**) | Budget **8s `720p`** B-roll, establishing shots, landscapes (saves 14 cr vs Omni 8s `720p`) |
| **Nano Banana 3** | Precision image generation & object-level editing | Up to **14 reference images**, HEX color lock, transparent PNG, layered SVG, 1K/2K→8K | Standard image credit rate *(check live UI badge)* | Final Character Sheets, Start/End Keyframes, Product Inserts |
| **Nano Banana 2 Lite** | Lightweight concept image model | Fast stills for look-dev | **`0 credits` (Free)** | Rapid composition tests & mood exploration before locking Nano Banana 3 |

### Upscaling Tiers & Download Submenu
Flow's 4-tier Download menu exposes:
1. **`270p Animated GIF`**: Quick preview sharing.
2. **`720p Original size`**: Native render output.
3. **`1080p Upscaled`**: **`0 credits` (Free)** for paid subscribers (`Plus` / `Pro` / `Ultra`) on clips **≤10s**; unavailable on Free plan.
4. **`4K Upscaled`**: **`50 credits`** per clip (≤10s, **`Ultra` plan only**). Always confirm in Checkpoint Mode before triggering!

### Plan Quotas & Peak-Hour Limits

| Plan | Daily Credits | Monthly Credits | Monthly Capacity Estimate | Restrictions |
| :--- | :--- | :--- | :--- | :--- |
| **Free** | `50 / day` | — | ~1× 10s `720p` OR 5× 10s `360p` Omni Flash 1.2/day | Max **10s**; no `1080p` upscale; no `Omni Extend`; no creating Flow Tools; **peak-hour video pauses (~14:00–17:00 UTC)** |
| **Google AI Plus** | `50 / day` | `+200 / mo` | ~56× 10s `720p` clips/mo | Up to 15s Omni; free `1080p` upscale (≤10s) |
| **Google AI Pro** | `50 / day` | `+1,000 / mo` | ~83× 10s `720p` or ~250× 10s `360p` clips/mo | Up to 15s Omni; free `1080p` upscale; custom Flow Tools creation |
| **Google AI Ultra** | `50 / day` | `+10,000` or `+25,000 / mo` | High-volume production | Half-price Veo 3.1 Lite (`5 cr/clip`); `4K` upscaling (`50 cr/clip`) |

---

## 3. Manual Mode vs Flow Agent Strategy

| Aspect | **Manual Mode (Flow Agent OFF)** — *Default* | **Flow Agent ON** |
| :--- | :--- | :--- |
| **Speed** | Instant UI dispatch | ~2 min per chat turn + slow tool overhead |
| **Determinism** | Exact model, duration, `x1`, and prompt string | May auto-rewrite prompts or touch only partial files |
| **Daily Caps** | Zero Flow Agent chat limits | Subject to daily Flow Agent query cap |
| **Credit Safety** | Reads live `Generating will use <N> credits` directly | Must keep `Confirm before generating = Always` |

**Workflow Rule**: Antigravity already provides superior reasoning, planning, and cross-project file memory. Keep **Flow Agent OFF (Manual Mode)** during generation runs. Only use Flow Agent interactively if the human explicitly wants to brainstorm inside the Flow UI (and if enabled, set `Confirm before generating` = `Always` and `Image outputs` = `x1`).

---

## 4. Browser Execution Step Sequence (Per Shot)

1. **Open / Switch Project**: Verify active collection (`01_Characters`, `02_Keyframes`, `03_Drafts_360p`, `04_Finals`).
2. **Ensure Manual Mode**: Confirm Flow Agent panel is toggled OFF.
3. **Select Generation Mode**:
   - `Text to Video` (`t2v`)
   - `Ingredients to Video` (`ingredients` — attach uploaded/generated character & prop assets)
   - `Frames to Video` (`frames` — attach Start Frame + optional End Frame)
4. **Configure Controls**:
   - Model: `Omni Flash 1.2` or `Veo 3.1 Lite`
   - Aspect Ratio: `16:9` or `9:16`
   - Resolution: `360p` (Stage 3 Draft) or `720p` (Stage 4 Final)
   - Duration: Exact seconds from `storyboard.json`
   - Multiplier: **`x1`** (unless user explicitly requests `x2`–`x4` variations)
5. **Paste Prompt & Audit Live Cost**:
   - Read live UI badge: `Generating will use <N> credits`.
   - **Mode A (Checkpoint)**: If batch cost hasn't been pre-approved for this pass, report `<N> credits` and ask user confirmation before clicking **Start generation**.
   - **Mode B (Full-Auto)**: Proceed automatically unless `<N>` exceeds remaining visible balance or triggers a paid `4K` upscale without budget clearance.
6. **Wait, Inspect & Download**:
   - Wait for render completion (latency ~11s to 6 min during peak load).
   - Inspect preview thumbnail/playback; if approved, download immediately to local `clips/` directory (`shot_01_draft.mp4` / `shot_01_final.mp4`).

---

## 5. Hard Safety Pauses & Remote Sandbox Fallback

### Hard Safety Pauses (Never Bypass)
Stop automation and notify the user immediately whenever the browser hits:
- **`AUTH_REQUIRED`**: Google sign-in / 2FA / workspace SSO prompt.
- **`BOT_CHECK_HIT`**: CAPTCHA or anti-bot challenge.
- **`PAYMENT_REQUIRED`**: Insufficient credits, billing wall, or plan upgrade prompt.
- **Peak-Hour Free-Tier Pause**: Flow notifies free-tier generation pause (14:00–17:00 UTC) → advise waiting or upgrading, or switch to Mode C asset prep.

> [!CAUTION]
> In remote cloud sandboxes where interactive browser takeover is unavailable, **do not ask the user to sign in inside a browser pane**. Automatically switch to **Mode C (Prompt-Pack + Asset-Prep + Local Post-Assembly)** so the user receives complete validated prompts, Nano Banana / `generate_image` reference stills, and local FFmpeg assembly scripts ready to run.

---

## 6. Prompt Refusal Recovery Protocol

If Flow rejects a prompt for safety/policy phrasing (common with false-positive action words like `"shoot"`, `"explosion"`, `"blood"`, `"knife"`):
1. Do **not** blindly retry the identical text (wastes time and risks rate flags).
2. Reframe neutrally in cinematic visual terms while preserving story intent:
   - `"gunshot / shooting"` → `"bright muzzle flash silhouette in smoky alleyway"` or `"tense standoff reaction shot"`
   - `"blood"` → `"crimson theatrical paint stain"` / `"weathered dark mark"`
   - `"exploding building"` → `"dramatic billowing dust plume and warm orange flare illuminating distant skyline"`
3. Re-run `validate_storyboard.py` if editing `storyboard.json` and retry `x1` at `360p`.
