import json

def generate_blueprint(script_data: dict, audio_info: list = None) -> list:
    """
    Converts a script dictionary into a list of visual blueprint instructions.
    Now includes audio duration for scene timing synchronization.
    
    Args:
        script_data: The script from Gemini
        audio_info: List of dicts with {scene_index, duration, narration}
    """
    blueprint = []
    
    # Create duration lookup
    duration_map = {}
    if audio_info:
        for info in audio_info:
            duration_map[info["scene_index"]] = info["duration"]
    
    # Title Scene (3 seconds default)
    blueprint.append({
        "type": "TitleScene",
        "text": script_data.get("title", "Untitled Video"),
        "duration": 3.0
    })
    
    # Process Scenes
    for i, scene in enumerate(script_data.get("scenes", [])):
        heading = scene.get("heading", f"Scene {i+1}")
        narration = scene.get("narration", "")
        visual_type = scene.get("visual_type", "highlight").lower()
        visual_elements = scene.get("visual_elements", [])
        
        # Get duration from audio (or default to 5 seconds)
        duration = duration_map.get(i, 5.0)
        # Add 0.5s buffer for transitions
        duration = max(duration + 0.5, 3.0)
        
        # Map visual_type to animation types
        if visual_type == "flowchart":
            anim_type = "Flowchart"
        elif visual_type == "comparison":
            anim_type = "Comparison"
        elif visual_type == "diagram":
            anim_type = "Diagram"
        elif visual_type == "list":
            anim_type = "BulletList"
        elif visual_type == "code":
            anim_type = "CodeBlock"
        else:
            anim_type = "Highlight"
            
        blueprint.append({
            "type": anim_type,
            "heading": heading,
            "narration": narration,
            "elements": visual_elements if visual_elements else [heading],
            "scene_index": i,
            "duration": duration  # Audio-synced duration
        })
        
    return blueprint

if __name__ == "__main__":
    sample = {
        "title": "Test",
        "scenes": [
            {"heading": "Intro", "visual_type": "flowchart", "visual_elements": ["A", "B", "C"]}
        ]
    }
    audio = [{"scene_index": 0, "duration": 8.5}]
    print(json.dumps(generate_blueprint(sample, audio), indent=2))
