# Roblox Town Video Maker

An AI-ready Python pipeline & workflow for creating **viral "In This Town" Roblox-style 9:16 short videos**.

Designed to be used with AI assistants like **Claude**, **Antigravity**, **Cursor**, and **Gemini** via [WORKFLOW.md](WORKFLOW.md), [CLAUDE.md](CLAUDE.md), and [AGENTS.md](AGENTS.md).

## The 5-Step Creation Workflow

1. **Script**: Get the user's script or brainstorm viral *"In this town..."* ideas and write the frame-by-frame script.
2. **Voiceover**: Generate your voiceover at **inthistown.com** (3 free voiceovers/day) or any other TTS/voiceover site you prefer.
3. **Background Music & Timing**: Optionally add background music (`--bgm`) or keep it voice-only (`--no-bgm`), and sync the voiceover to the script beats.
4. **Characters & Town Cast Sheet**: Pick matching characters and a town preset, and generate a **Cast & Town Preview Sheet** (`--cast-sheet`) for approval.
5. **Storyboard Sheet & Final Render**: Generate a **Storyboard Sheet** (`--storyboard-sheet`) showing every frame in order with its script line below it — once approved, render the final **9:16 (`1080x1920`)** video!

## Reference Sheets Included

- **[Town & Character Cast Sheet](assets/town_and_character_cast_sheet.png)**
- **[Characters-Only Sheet](assets/character_sheet.png)**
- **[10 Original Blocky Characters](assets/custom_10_characters_sheet.png)**
- **[Transparent Caption Styles Sheet](assets/caption_styles_sheet.png)**

## Quick Start

```bash
git clone https://github.com/ratanbanwait4098/roblox-town-video-maker.git
cd roblox-town-video-maker
pip install -r requirements.txt
pip install -e .
```

### Example Commands

```bash
# 1. List available town presets & characters
roblox-town-video --list-presets

# 2. Generate Step 4 Cast & Town Preview Sheet
roblox-town-video "In this town, everybody plays cricket" --preset siren-town --cast-sheet cast_preview.png

# 3. Generate Step 5 Storyboard Sheet (frames + script below each frame)
roblox-town-video "In this town, everybody plays cricket" --preset siren-town --storyboard-sheet storyboard.png

# 4. Render final 9:16 vertical video with your voiceover + optional BGM
roblox-town-video "In this town, everybody plays cricket" --preset siren-town --voiceover voice.mp3 --bgm music.mp3 -o final.mp4
```

## Requirements

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/) on `PATH`
- `pillow`, `numpy` (and optional `edge-tts`)

## License

MIT License — see [LICENSE](LICENSE).
