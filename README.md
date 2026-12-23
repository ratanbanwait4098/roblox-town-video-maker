# Roblox Town Video Maker

An open-source Python CLI and pipeline for generating **Roblox-style / blocky AI videos** from a simple text prompt.

Works **out of the box** with zero paid API keys using a built-in procedural blocky-town 3D-style renderer + FFmpeg, and optionally supports AI storyboard expansion via **OpenAI** or **Gemini** API keys.

## Features

- **Prompt-to-Storyboard**: Splits your prompt into a multi-scene town story (characters, blocky buildings, weather/time of day, actions, and captions).
- **Blocky / Roblox-Style Renderer**: Draws 3D-extruded blocky houses, roads, trees, clouds, and animated blocky characters (head, torso, swinging arms/legs) with camera pan & zoom.
- **Built-in Synth Audio**: Generates a cheerful chiptune-style background track using NumPy and muxes it into the final MP4 with FFmpeg.
- **Zero-Key Offline Mode + Optional AI Mode**: Works immediately offline, or set `GEMINI_API_KEY` / `OPENAI_API_KEY` for AI-written scenes and dialogue.

## Requirements

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/) installed and available on `PATH`
- Python packages: `pillow`, `numpy`

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/ratanbanwait4098/roblox-town-video-maker.git
cd roblox-town-video-maker

# 2. Install dependencies
pip install -r requirements.txt
pip install -e .

# 3. Generate a blocky town video
roblox-town-video "A blocky hero exploring Pizza Plaza at sunset" -o demo.mp4
```

You can also run it directly as a module:

```bash
PYTHONPATH=src python -m roblox_town_video_maker "A rainy day mystery in Bloxburg" -o mystery.mp4
```

## Town & Character Cast Sheet

Includes 9 built-in town & character style presets inspired by our cast sheet:

![Town and Character Cast Sheet](assets/town_and_character_cast_sheet.png)

List available presets or render with one:

```bash
roblox-town-video --list-presets
roblox-town-video "Stay inside before the siren" --preset siren-town -o siren.mp4
roblox-town-video --tts "In this town, you forget everything when you turn twelve." --tts-out voice.mp3
```

## CLI Options

| Flag | Default | Description |
| --- | --- | --- |
| `prompt` | *(required)* | Text prompt describing your blocky town story |
| `-o, --output` | `output.mp4` | Output MP4 file path |
| `--preset` | `none` | Town & character preset (see `--list-presets`) |
| `--list-presets` | `false` | List all built-in town & character presets |
| `--scenes` | `4` | Number of scenes to generate |
| `--seconds-per-scene` | `3.0` | Duration of each scene in seconds |
| `--fps` | `24` | Frames per second |
| `--width` | `1280` | Video width in pixels |
| `--height` | `720` | Video height in pixels |
| `--seed` | `42` | Random seed for town layout & colors |
| `--no-audio` | `false` | Disable generated background audio |

## Optional AI Storyboard Mode

Set either environment variable before running to let an LLM write custom scene descriptions and dialogue:

```bash
# Gemini
export GEMINI_API_KEY="your-key"

# Or OpenAI
export OPENAI_API_KEY="your-key"
```

If no key is set, the built-in procedural storyboarder is used automatically.

## License

MIT License — see [LICENSE](LICENSE).
