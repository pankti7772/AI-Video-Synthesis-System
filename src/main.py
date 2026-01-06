import argparse
import sys
import os
import glob
from script_generator import generate_script
from blueprint_generator import generate_blueprint
from video_engine import SceneGenerator
from tts_engine import generate_all_audio
from audio_combiner import combine_audio_files, merge_audio_video

def find_video_file(media_dir):
    """Find the generated video file."""
    pattern = os.path.join(media_dir, "**", "*.mp4")
    files = glob.glob(pattern, recursive=True)
    files = [f for f in files if "partial" not in f.lower()]
    if files:
        return max(files, key=os.path.getctime)
    return None

def main():
    parser = argparse.ArgumentParser(description="AI Video Generator with TTS")
    parser.add_argument("--topic", type=str, required=True, help="Topic for the video")
    parser.add_argument("--quality", type=str, default="m", choices=["l", "m", "h"], 
                        help="Video quality: l=480p, m=720p, h=1080p")
    args = parser.parse_args()

    output_dir = "output"
    audio_dir = os.path.join(output_dir, "audio")
    
    print("=" * 60)
    print(f"🎬 AI Video Generator - Topic: {args.topic}")
    print("=" * 60)

    # Step 1: Generate Script
    print("\n📝 Step 1: Generating Script with Gemini...")
    try:
        script_data = generate_script(args.topic)
        print(f"   Title: {script_data.get('title')}")
        print(f"   Scenes: {len(script_data.get('scenes', []))}")
    except Exception as e:
        print(f"   ❌ Script generation failed: {e}")
        sys.exit(1)

    # Step 2: Generate TTS Audio FIRST (to get durations)
    print("\n🎤 Step 2: Generating TTS Audio...")
    scenes = script_data.get("scenes", [])
    audio_info = []
    combined_audio = None
    
    try:
        audio_info = generate_all_audio(scenes, audio_dir)
        print(f"   Generated {len(audio_info)} audio files")
        
        # Calculate total duration
        total_duration = sum(info["duration"] for info in audio_info)
        print(f"   Total audio duration: {total_duration:.1f}s")
        
        # Combine all audio
        audio_paths = [info["audio_path"] for info in audio_info]
        combined_audio = os.path.join(audio_dir, "combined_narration.mp3")
        combine_audio_files(audio_paths, combined_audio)
        print(f"   Combined audio: {combined_audio}")
    except Exception as e:
        print(f"   ⚠️ TTS generation failed: {e}")
        audio_info = []

    # Step 3: Generate Blueprint WITH audio durations
    print("\n📐 Step 3: Generating Animation Blueprint...")
    blueprint = generate_blueprint(script_data, audio_info)
    print(f"   Blueprint steps: {len(blueprint)}")
    
    # Show timing breakdown
    for item in blueprint:
        print(f"     Scene {item.get('scene_index', 'T')}: {item.get('duration', 3):.1f}s - {item.get('type')}")

    # Step 4: Render Video with synchronized timing
    print(f"\n🎥 Step 4: Rendering Video (Quality: {args.quality})...")
    engine = SceneGenerator(blueprint, output_dir)
    try:
        video_dir = engine.render(quality=args.quality)
        video_file = find_video_file(output_dir)
        print(f"   Video rendered: {video_file}")
    except Exception as e:
        print(f"   ❌ Rendering failed: {e}")
        sys.exit(1)

    # Step 5: Merge Audio with Video
    if combined_audio and video_file and os.path.exists(combined_audio):
        print("\n🔊 Step 5: Merging Audio with Video...")
        try:
            final_name = args.topic.replace(' ', '_').replace(':', '').replace('?', '')
            final_output = os.path.join(output_dir, f"{final_name}_final.mp4")
            merge_audio_video(video_file, combined_audio, final_output)
            print(f"   ✅ Final video: {final_output}")
        except Exception as e:
            print(f"   ⚠️ Audio merge failed: {e}")
            print(f"   Video without audio: {video_file}")
    else:
        print(f"\n   📹 Video (no audio): {video_file}")

    print("\n" + "=" * 60)
    print("🎉 Video Generation Complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
