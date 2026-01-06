# Visual Learning Pattern Analysis + AI Video Synthesis System

An AI-powered video generator that creates educational explainer videos from any topic using:
- **Gemini 2.5 Flash** for script generation
- **edge-tts** for professional voice narration
- **Manim** for animated visualizations

## Features

- 🎬 **Automatic Script Generation**: AI creates structured educational scripts with 8-10 scenes
- 🎤 **Text-to-Speech**: Professional voice narration with Microsoft Edge TTS
- 📊 **Dynamic Visualizations**: 6 animation types (Flowchart, Comparison, Diagram, BulletList, CodeBlock, Highlight)
- ⏱️ **Audio-Synced Timing**: Video scenes match TTS audio duration exactly
- 📝 **Narration Subtitles**: Full text displayed during each scene

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up API key:**
   Create a `.env` file with your Gemini API key:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

3. **Ensure FFmpeg is available:**
   Manim includes FFmpeg via `imageio_ffmpeg`, but for best results install FFmpeg system-wide.

## Usage

```bash
python src/main.py --topic "Your Topic Here" --quality m
```

### Quality Options
| Flag | Resolution | Use Case |
|------|------------|----------|
| `-l` | 480p15 | Quick preview |
| `-m` | 720p30 | Standard quality |
| `-h` | 1080p60 | High quality |

### Example
```bash
python src/main.py --topic "How DNS Works" --quality m
```

Output will be saved to `output/Your_Topic_final.mp4`

## Project Structure

```
├── src/
│   ├── main.py              # CLI entry point
│   ├── script_generator.py  # Gemini API integration
│   ├── tts_engine.py        # Text-to-speech with edge-tts
│   ├── blueprint_generator.py # Script → animation mapping
│   ├── video_engine.py      # Manim scene generation
│   └── audio_combiner.py    # FFmpeg audio-video merge
├── reports/
│   └── visualization_style_report.md  # Style analysis
├── requirements.txt
├── .gitignore
└── README.md
```

## How It Works

1. **Script Generation**: Gemini creates a structured script with scenes, narrations, and visual concepts
2. **TTS Audio**: edge-tts generates MP3 audio for each scene and measures duration
3. **Blueprint Creation**: Script is converted to animation instructions with timing
4. **Video Rendering**: Manim generates animations timed to match audio
5. **Audio Merge**: FFmpeg combines video and narration into final MP4

## Requirements

- Python 3.8+
- Gemini API key
- Internet connection (for TTS and Gemini API)

## License

MIT License
