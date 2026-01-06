import subprocess
import os

def get_ffmpeg_path():
    """Get ffmpeg path from imageio_ffmpeg package."""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return "ffmpeg"  # Fallback to system ffmpeg

def combine_audio_files(audio_paths: list, output_path: str) -> str:
    """
    Combines multiple audio files into a single audio file using ffmpeg.
    """
    if not audio_paths:
        return None
    
    ffmpeg = get_ffmpeg_path()
    
    # Create a temporary file list for ffmpeg concat
    list_file = output_path + ".list"
    with open(list_file, "w") as f:
        for path in audio_paths:
            if os.path.exists(path):
                # Convert to absolute path and escape for ffmpeg
                abs_path = os.path.abspath(path).replace("\\", "/")
                f.write(f"file '{abs_path}'\n")
    
    # Use ffmpeg concat demuxer
    cmd = [
        ffmpeg, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path
    ]
    
    print(f"Combining audio files: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # Cleanup list file
    if os.path.exists(list_file):
        os.remove(list_file)
    
    if result.returncode != 0:
        print(f"FFmpeg concat error: {result.stderr}")
        raise RuntimeError("Failed to combine audio files")
    
    return output_path

def merge_audio_video(video_path: str, audio_path: str, output_path: str) -> str:
    """
    Merges audio with video using ffmpeg.
    Uses a temp file to avoid in-place editing issues.
    """
    ffmpeg = get_ffmpeg_path()
    
    # Use a temp output file to avoid "cannot edit in-place" errors
    import tempfile
    temp_output = tempfile.mktemp(suffix=".mp4")
    
    cmd = [
        ffmpeg, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        temp_output
    ]
    
    print(f"Merging audio and video: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"FFmpeg merge error: {result.stderr}")
        if os.path.exists(temp_output):
            os.remove(temp_output)
        raise RuntimeError("Failed to merge audio and video")
    
    # Remove existing output if it exists, then move temp to final
    import shutil
    if os.path.exists(output_path):
        os.remove(output_path)
    shutil.move(temp_output, output_path)
    
    return output_path

if __name__ == "__main__":
    print(f"FFmpeg path: {get_ffmpeg_path()}")
