import subprocess
import os
import sys
from mutagen.mp3 import MP3

VOICE = "en-US-GuyNeural"

def get_audio_duration(audio_path: str) -> float:
    """Get duration of an MP3 file in seconds."""
    try:
        audio = MP3(audio_path)
        return audio.info.length
    except Exception as e:
        print(f"Warning: Could not get duration for {audio_path}: {e}")
        return 5.0  # Default fallback

def generate_audio(text: str, output_path: str) -> str:
    """Generates an MP3 audio file from text using edge-tts."""
    cmd = [
        sys.executable,
        "-m", "edge_tts",
        "--text", text,
        "--voice", VOICE,
        "--write-media", output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        raise RuntimeError(f"edge-tts failed: {result.stderr}")
    
    return output_path

def generate_all_audio(scenes: list, output_dir: str) -> list:
    """
    Generates audio files for all scenes.
    
    Returns:
        List of dicts: {scene_index, audio_path, narration, duration}
    """
    os.makedirs(output_dir, exist_ok=True)
    audio_info = []
    
    for i, scene in enumerate(scenes):
        narration = scene.get("narration", "")
        if not narration:
            continue
        
        audio_path = os.path.join(output_dir, f"scene_{i:02d}.mp3")
        try:
            generate_audio(narration, audio_path)
            duration = get_audio_duration(audio_path)
            audio_info.append({
                "scene_index": i,
                "audio_path": audio_path,
                "narration": narration,
                "duration": duration
            })
            print(f"  Scene {i}: {duration:.1f}s - {audio_path}")
        except Exception as e:
            print(f"  Failed scene {i}: {e}")
    
    return audio_info

if __name__ == "__main__":
    test_text = "Hello, this is a test of the text to speech system."
    generate_audio(test_text, "test_audio.mp3")
    print(f"Duration: {get_audio_duration('test_audio.mp3'):.1f}s")
