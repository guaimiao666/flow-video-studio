# Visual Bible & Storyboard Templates

Use these canonical schemas for `bible.json`, `storyboard.json`, and `storyboard.md`. Keeping field names exact ensures `scripts/validate_storyboard.py` can audit every shot and credit budget automatically before spending Flow credits.

---

## 1. Visual Bible Schema (`bible.json`)

Lock recurring characters, props, locations, and stylistic rules once, then copy `verbatim_anchor` strings directly into every shot prompt.

```json
{
  "project_title": "Midnight Ramen",
  "aspect_ratio": "9:16",
  "palette_hex": ["#121622", "#FF6B35", "#2EC4B6", "#F7E7CE"],
  "global_style": "Cinematic 35mm film aesthetic, fine organic grain, moody neon-and-tungsten contrast, shallow depth of field, clean borderless frame without text overlays or watermarks",
  "characters": [
    {
      "id": "char_kenji",
      "name": "Kenji",
      "verbatim_anchor": "a 58-year-old Japanese ramen chef with silver-streaked short hair, warm laugh lines, wearing a faded indigo cotton work shirt (#1D3557) under a charcoal canvas apron (#2B2D42)",
      "reference_asset": "01_Characters/kenji_turnaround_nb3.png"
    }
  ],
  "locations": [
    {
      "id": "loc_stall",
      "name": "Rainy Alley Ramen Stall",
      "verbatim_anchor": "a cramped wooden ramen stall tucked inside a rain-slicked Tokyo back alley at midnight, glowing paper lanterns overhead, steam curling off a simmering broth pot"
    }
  ],
  "audio_signature": {
    "ambience": "steady light rain pattering on corrugated tin awning, distant low neon hum",
    "score_motif": "sparse warm acoustic guitar with gentle low cello swell"
  }
}
```

---

## 2. Storyboard JSON Schema (`storyboard.json`)

Directly validated by `python3 scripts/validate_storyboard.py storyboard.json --plan <tier>`.

```json
{
  "project_title": "Midnight Ramen",
  "aspect_ratio": "9:16",
  "plan_tier": "pro",
  "target_upscale": "1080p",
  "bible_ref": "bible.json",
  "shots": [
    {
      "shot_id": "S01",
      "title": "Rainy Alley Establishing Hook",
      "model": "veo-3.1-lite",
      "mode": "t2v",
      "duration_sec": 8,
      "draft_output_count": 1,
      "pilot_priority": true,
      "multi_turn_edit": false,
      "references": [],
      "camera": "Low-angle slow dolly in, 24mm wide-angle lens, deep focus",
      "subject": "Rainy wooden ramen stall entrance framed by swaying warm paper lanterns and curling white steam",
      "action": "Warm amber steam drifts across glowing kanji-free lantern light as rain falls diagonally past the wooden eaves",
      "scene": "A rain-slicked Tokyo back alley at midnight, glistening wet cobblestones reflecting orange and teal neon",
      "lighting": "Warm tungsten lantern glow contrasting with cool cyan alley reflections",
      "style": "Cinematic 35mm film, fine grain, rich shadows, clean borderless frame without text overlays or watermarks",
      "audio": "SFX: steady rain pattering on tin awning. Ambient noise: quiet midnight street hum, faint simmering pot. Score: gentle warm acoustic guitar chord.",
      "prompt": "Low-angle slow dolly in, 24mm wide-angle lens, deep focus. Rainy wooden ramen stall entrance framed by swaying warm paper lanterns and curling white steam, warm amber steam drifting across glowing lantern light as rain falls past wooden eaves, in a rain-slicked Tokyo back alley at midnight with glistening wet cobblestones reflecting orange and teal neon. Warm tungsten lantern glow contrasting with cool cyan alley reflections. Cinematic 35mm film, fine grain, rich shadows, clean borderless frame without text overlays or watermarks. SFX: steady rain pattering on tin awning. Ambient noise: quiet midnight street hum, faint simmering pot. Score: gentle warm acoustic guitar chord."
    },
    {
      "shot_id": "S02",
      "title": "Kenji Ladles Rich Broth",
      "model": "omni-flash-1.2",
      "mode": "ingredients",
      "duration_sec": 8,
      "draft_output_count": 1,
      "pilot_priority": true,
      "multi_turn_edit": false,
      "references": ["01_Characters/kenji_turnaround_nb3.png"],
      "camera": "Medium close-up, slow tracking arc from right, 50mm shallow depth of field",
      "subject": "Kenji, a 58-year-old Japanese ramen chef with silver-streaked short hair, warm laugh lines, wearing a faded indigo cotton work shirt under a charcoal canvas apron",
      "action": "Focused and unhurried, he lifts a stainless steel ladle and pours steaming amber tonkotsu broth into a matte black ceramic bowl",
      "scene": "Inside the cramped wooden ramen stall at midnight, stainless steel prep counter behind him, rising steam filling the frame",
      "lighting": "Warm overhead practical bulb backlighting the rising steam, soft rim light on his face",
      "style": "Cinematic 35mm film, organic grain, natural skin texture, clean borderless frame without text overlays",
      "audio": "SFX: rich hot broth ladled into ceramic bowl, soft ceramic clink. Ambient noise: steady rain on tin awning outside, bubbling stockpot.",
      "prompt": "Medium close-up, slow tracking arc from right, 50mm shallow depth of field. Kenji, a 58-year-old Japanese ramen chef with silver-streaked short hair, warm laugh lines, wearing a faded indigo cotton work shirt under a charcoal canvas apron, lifts a stainless steel ladle and pours steaming amber tonkotsu broth into a matte black ceramic bowl inside the cramped wooden ramen stall at midnight. Warm overhead practical bulb backlighting the rising steam with soft rim light on his face. Cinematic 35mm film, organic grain, natural skin texture, clean borderless frame without text overlays. SFX: rich hot broth ladled into ceramic bowl, soft ceramic clink. Ambient noise: steady rain on tin awning outside, bubbling stockpot."
    },
    {
      "shot_id": "S03",
      "title": "Serving the Bowl + Spoken Line",
      "model": "omni-flash-1.2",
      "mode": "frames",
      "duration_sec": 6,
      "draft_output_count": 1,
      "pilot_priority": true,
      "multi_turn_edit": false,
      "references": ["S02_last_frame.png", "01_Characters/kenji_turnaround_nb3.png"],
      "camera": "Eye-level close-up, gentle push-in, 50mm shallow depth of field",
      "subject": "Kenji, a 58-year-old Japanese ramen chef with silver-streaked short hair, warm laugh lines, wearing a faded indigo cotton work shirt under a charcoal canvas apron",
      "action": "Continuing seamlessly from the pour, he slides the steaming bowl forward across the worn hinoki wood counter with both hands and offers a quiet knowing smile",
      "scene": "Inside the cozy midnight ramen stall, rain droplets visible on the plastic curtain behind him",
      "lighting": "Warm amber key light from counter lamp, gentle teal alley bokeh behind",
      "style": "Cinematic 35mm film, fine grain, intimate warm grade, clean borderless frame without text",
      "audio": "Kenji (warm gravelly voice): \"Eat while it is still hot.\" SFX: wooden bowl sliding softly across counter. Ambient noise: gentle rain outside. Score: warm sparse acoustic guitar resolving softly.",
      "prompt": "Eye-level close-up, gentle push-in, 50mm shallow depth of field. Continuing seamlessly from the pour, Kenji, a 58-year-old Japanese ramen chef with silver-streaked short hair, warm laugh lines, wearing a faded indigo cotton work shirt under a charcoal canvas apron, slides the steaming bowl forward across the worn hinoki wood counter with both hands and offers a quiet knowing smile inside the cozy midnight ramen stall. Warm amber key light from counter lamp with gentle teal alley bokeh behind. Cinematic 35mm film, fine grain, intimate warm grade, clean borderless frame without text. Kenji (warm gravelly voice): \"Eat while it is still hot.\" SFX: wooden bowl sliding softly across counter. Ambient noise: gentle rain outside. Score: warm sparse acoustic guitar resolving softly."
    }
  ]
}
```

### Budget Math for the Worked Example (`Pro` plan)
- **Stage 3 Drafts (`360p`, `x1`)**: `S01` (`Veo 3.1 Lite` = 10 cr) + `S02` (`Omni 8s` = 8 cr) + `S03` (`Omni 6s` = 6 cr) = **`24 credits`** *(Tip: you can also test S01 on Omni 360p at 8 cr during drafts, then switch to Veo 3.1 Lite at 720p!)*
- **Stage 4 Finals (`720p`, `x1`)**: `S01` (`Veo 3.1 Lite 8s` = 10 cr, saving 14 cr!) + `S02` (`Omni 8s` = 24 cr) + `S03` (`Omni 6s` = 18 cr) = **`52 credits`**
- **`1080p` Upscale (`Pro`)**: **`0 credits`** (all shots ≤10s)
- **Grand Total (1st-pass Pilot + Final)**: **`76 credits`** for a complete 22-second 1080p audio-synced short film!

---

## 3. Human-Readable Storyboard Table (`storyboard.md`)

Use this Markdown layout when presenting the plan to the user for review:

```markdown
# Project: <Title> (`<16:9 | 9:16>`)
- **Plan Tier**: `<free | plus | pro | ultra>` | **Execution Mode**: `<Mode A | B | C>`
- **Estimated Credits**: Draft `<N>` + Final `<M>` = **`<Total>` credits**

| Shot | Title | Model | Mode | Sec | Refs / Chaining | Camera & Action Summary | Audio Cues |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `S01` | ... | `veo-3.1-lite` | `t2v` | 8s | None | Low-angle dolly in... | Rain SFX + acoustic guitar |
| `S02` | ... | `omni-flash-1.2` | `ingredients` | 8s | `kenji_nb3.png` | MCU tracking arc... | Broth pour SFX + stockpot |
| `S03` | ... | `omni-flash-1.2` | `frames` | 6s | `S02_last_frame.png` | Eye-level push-in... | Dialogue + counter slide |
```
