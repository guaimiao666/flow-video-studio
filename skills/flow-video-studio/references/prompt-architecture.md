# Prompt Architecture & Audio Engineering Guide

This guide standardizes prompt writing for **Google Flow** (**Gemini Omni Flash 1.2**, **Veo 3.1 Lite**, and **Nano Banana 3**) so every generation maximizes visual fidelity, character continuity, and synchronized audio on the first render.

---

## 1. The 7-Block Prompt Formula (Google 5-Part Expansion)

Google's official Veo/Omni order puts cinematography first. Split Context and Style into 7 explicit blocks so no visual lever is accidentally omitted:

| Order | Block | Google Formula Slot | Purpose & Rule |
| :--- | :--- | :--- | :--- |
| **1** | **Camera** | Cinematography | **1 composition + 1 movement + 1 lens/focus** (e.g., `Medium close-up, slow dolly in, 35mm shallow depth of field`). Never stack 5 modifiers. |
| **2** | **Subject** | Subject | Copy verbatim anchor tokens from `bible.json` (age, hair, clothing, prop, expression). |
| **3** | **Action** | Action | Precise physical verbs (`sprinting`, `glancing back`, `pouring slowly`) — avoid vague "moving" or "doing". |
| **4** | **Scene** | Context | Specific location, weather, time of day, background depth cues. |
| **5** | **Lighting** | Style & ambiance | Light source + direction + color temperature (`warm tungsten practicals mixing with cool blue rain reflections`). |
| **6** | **Style** | Style & ambiance | Medium & grade (`35mm film grain, anamorphic bokeh, muted teal-and-amber grade`). |
| **7** | **Audio** | Audio Layer | Mandatory 4-layer soundscape block (`Dialogue`, `SFX:`, `Ambient noise:`, `Score:`). |

### Hard Token & Word Budget
- **Sweet Spot**: **80–220 words** per single-shot prompt.
- **Warning Threshold**: **>300 words** (models start dropping trailing constraints).
- **Hard Ceiling**: **1,024 tokens** (anything past 1,024 tokens is truncated/rejected).

---

## 2. Four-Layer Native Audio Specification

On **Omni Flash 1.2** and **Veo 3.1**, audio is **always on and always generated**. Leaving audio blank does *not* produce silence—it produces random, unwanted background noise or stock music.

**Never submit a prompt without at least an `Ambient noise:` cue.**

| Audio Layer | Syntax Convention | When to Use | Example |
| :--- | :--- | :--- | :--- |
| **1. Dialogue** | `Speaker (delivery note): "Line."` | Character speaks on camera (keep lines short, ≤12 words per 8s clip for clean lip sync). | `Chef (low raspy whisper): "Last bowl on the house."` |
| **2. SFX** | `SFX: <timed discrete sound>` | Any physical contact, impact, door, pour, thunder, footsteps. | `SFX: crisp sizzle of broth hitting a hot ceramic bowl, rain pattering on tin awning.` |
| **3. Ambient noise** | `Ambient noise: <room/world bed>` | **Almost every shot** to ground acoustic space. | `Ambient noise: distant neon hum, soft rain hiss, muffled city traffic.` |
| **4. Score** | `Score: <instrument, mood, tempo>` | Montages, product hero shots, emotional reveals. **Omit** during tight dialogue. | `Score: sparse melancholic solo cello, slow tempo, subtle swell.` |

---

## 3. Multi-Shot Timestamp Directing (Inside One Clip)

When directing a multi-beat micro-sequence inside a single 8s–10s generation, use bracketed timestamps (`2s` minimum per beat; shorter beats flicker):

```text
[00:00-00:02] Medium wide shot, a street chef in a stained apron flipping noodles over roaring wok flames inside a cramped Tokyo alley stall at night. SFX: fierce wok sear and metallic spatula scrape.
[00:02-00:04] Close-up tracking shot as steaming broth is ladled into a matte black ceramic bowl. SFX: rich liquid pour.
[00:04-00:06] Reverse medium close-up of a weary office worker sitting at the counter, steam rising across his glasses. Ambient noise: steady rain outside.
[00:06-00:08] Eye-level close-up as he takes the first sip and closes his eyes in relief. Score: warm gentle acoustic guitar chord.
```

---

## 4. Verified Camera & Lighting Vocabulary

### Camera Modifiers (Pick 1 Composition + 1 Movement + 1 Lens)
- **Composition**: `wide shot`, `establishing aerial view`, `medium shot`, `medium close-up`, `close-up`, `extreme close-up`, `two-shot`, `over-the-shoulder`, `low angle`, `high angle`, `top-down flat lay`, `Dutch tilt`, `eye-level`.
- **Movement**: `static locked-off`, `slow dolly in`, `dolly out`, `tracking shot`, `crane up`, `slow pan left/right`, `gimbal-smooth follow`, `handheld subtle shake`, `POV shot`, `orbiting arc`.
- **Lens & Focus**: `35mm lens`, `50mm natural`, `85mm portrait compression`, `wide-angle 24mm`, `macro lens`, `shallow depth of field`, `deep focus`, `rack focus from foreground to background`.

> [!IMPORTANT]
> **24fps Fixed Output Rule**: Flow video models render strictly at **24fps**. Writing `"60fps"` or `"120fps"` in a prompt does **not** change frame rate. To achieve slow-motion physics, write `"slow motion"`, `"high-speed camera look"`, or `"time-stretched fluid motion"`.

### Lighting Modifiers (Source + Direction + Mood)
- **Source**: `golden hour sunlight`, `blue hour twilight`, `overcast diffused daylight`, `neon practical signs`, `tungsten overhead bulb`, `studio softbox`, `candlelight`, `firelight`.
- **Direction**: `backlit rim light`, `side-lit chiaroscuro`, `soft front key`, `underlit dramatic glow`, `top-down spotlight`.
- **Mood**: `warm nostalgic`, `cool high-contrast`, `moody noir`, `dreamy ethereal`, `gritty documentary`.

---

## 5. Positive Reframing & Anti-Drift Rules

1. **No Bare Negative Phrases**: Video models often render words mentioned after `"no"` or `"don't"`. Describe what *is* present positively:
   - Bad: `"no modern buildings, no cars, no text"`
   - Good: `"an untouched misty valley of ancient pine trees and mossy stones, clean borderless frame without text overlays or watermarks"`
2. **No Aspect Ratio in Prose**: Set `16:9` or `9:16` in Flow's aspect selector (`aspectRatio`), not by typing `"1:1 square"` in text.
3. **Verbatim Bible Injection**: Paste the exact character/world description from `bible.json` at the start of `[Subject]` and `[Scene]` for every shot where text continuity matters.

---

## 6. Nano Banana 3 Prompting (Characters & Keyframes)

Use **Nano Banana 3** (or **2 Lite** at 0 credits for rough concepts) to build reference sheets and Start/End Keyframes before spending video credits:
- **Character Sheet Prompt Pattern**:
  `"Clean neutral light-gray studio background, full-body character turnaround sheet showing front view, three-quarter view, and side profile of [Verbatim Character Description + exact HEX palette], consistent facial features and proportions, soft even studio lighting, ultra-crisp detail, clean borderless sheet without text labels, titles, or artist signatures."`
- **Object-Level & Brand Color Control**: Specify exact `#RRGGBB` HEX codes for outfits/products and use Nano Banana 3's object selection / follow-up edit turns to tweak one prop or color without regenerating the whole frame.
- **Transparent Overlays / Graphics**: When designing lower-thirds or logo plates outside video, request `"isolated on true transparent PNG background"` or `"layered SVG with editable live text"`.

---

## 7. Six Copy-Ready Cinematic Templates

### Template A — Narrative Drama / Short Film
`Medium close-up, slow push-in, 50mm shallow depth of field. [Character Bible], [subtle emotional expression + physical micro-action], inside [Scene + time/weather]. Lit by [key light + rim light contrast]. Cinematic 35mm film, fine grain, natural skin texture, clean borderless frame. [Speaker (tone): "Short line."] SFX: [1 tactile sound]. Ambient noise: [room/environment bed].`

### Template B — Product Hero Commercial
`Macro-to-medium slow orbiting shot, 85mm studio lens, crisp focus on label texture. [Exact Product + HEX finish] centered on [textured plinth/surface], [subtle kinetic element: mist, condensation, rising dust motes]. Studio softbox key light with specular rim highlight sweeping left to right. High-end commercial photography look, clean borderless frame. SFX: [crisp tactile pour/click/whoosh]. Score: minimalist modern synth pulse, clean warm bass.`

### Template C — 2D/3D Stylized Animation
`Wide-to-medium tracking shot, smooth virtual dolly, stylized 24fps animation feel. [Character Bible + simplified silhouette + HEX colors], [expressive exaggerated motion], in [hand-painted / 3D clay / storybook watercolor environment]. Warm dappled volumetric light beams. Clean cohesive art direction without text overlays, watermarks, or artist signatures. SFX: [playful foley]. Ambient noise: [breeze/stream/birds]. Score: gentle whimsical marimba and strings.`

### Template D — Documentary / Talking Head
`Eye-level medium shot, static locked-off camera on tripod, 50mm lens with subtle rack focus to workshop background. [Real-world subject + authentic wardrobe + lived-in hands], speaking directly toward lens while paused at [craft/desk]. Soft natural window light from screen left, warm practical lamp behind. Natural documentary color grade, clean frame. Subject (warm conversational tone): "[8–10 word spoken line]." Ambient noise: quiet room tone, faint workshop hum.`

### Template E — Viral Vertical Short / Hook (`9:16`)
`Dynamic low-angle close-up, rapid gimbal push-in, 24mm wide lens. [Striking visual subject/prop] mid-action during [dramatic visual hook in first 1.5 seconds], [vivid high-contrast setting]. Strong neon/golden rim light cutting through atmospheric haze. Punchy high-saturation cinematic grade, clean frame without captions. SFX: sharp impactful riser and crisp mechanical snap. Ambient noise: energetic street/crowd buzz.`

### Template F — Budget B-Roll / Establishing (`Veo 3.1 Lite` 8s)
`High-angle slow aerial crane glide, deep focus, 24mm wide landscape view. Vast [geographic setting, architectural landmark, weather phenomenon], tiny vehicles or birds providing scale, [time of day]. Golden hour directional sunlight casting long shadows across wet surfaces. Crisp photoreal cinema look. Ambient noise: sweeping wind, distant ocean/traffic wash. Score: atmospheric warm pad slowly blooming.`

---

## 8. Common Failure Diagnosis Matrix

| Symptom in Draft | Root Cause | Fast Fix |
| :--- | :--- | :--- |
| Unwanted random music or noisy static | Audio block was omitted | Add explicit `Ambient noise:` + `SFX:` (and omit `Score:` during dialogue). |
| Generic stock-looking faces | Subject lacks concrete age/hair/wardrobe/prop | Inject locked `bible.json` descriptors + attach Nano Banana 3 reference image. |
| Warping or jittery camera | Contradictory modifiers (`static handheld tracking`) | Reduce Camera block to 1 composition + 1 movement + 1 lens. |
| Fake titles or watermarks in frame | Unconstrained storybook/poster phrasing | Add `"clean borderless frame without text, titles, or signatures"`. |
| Rushed/garbled lip-sync dialogue | Spoken line too long for 6s–8s | Trim dialogue to ≤12 words or split across 2 chained shots. |
| Constraints dropped at end of prompt | Prompt exceeded ~300 words / 1024 tokens | Prune redundant adjectives; move static appearance to reference image. |
