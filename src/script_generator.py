import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def generate_script(topic: str) -> dict:
    """
    Generates a detailed video script for the given topic using Gemini.
    Requests longer narration suitable for TTS.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')

    prompt = f"""
You are an expert educational video scriptwriter specializing in technical deep-dives.
Create a DETAILED script for a technical explainer video about: "{topic}".

The video style is: "Deep Dive with Flowchart animations, step-by-step explanations".

Requirements:
1. The video should be 2-3 minutes long when narrated.
2. Each scene's narration should be 3-5 sentences (approximately 30-60 words).
3. Include 6-10 scenes for a complete explanation.
4. Visual concepts should be SPECIFIC and VARIED. Choose from:
   - "flowchart: [node1] -> [node2] -> [node3]" for process flows
   - "comparison: [itemA] vs [itemB]" for side-by-side comparisons  
   - "diagram: [description]" for technical diagrams
   - "list: [item1], [item2], [item3]" for bullet points
   - "highlight: [key concept]" for emphasizing important terms
   - "code: [brief code example]" for code snippets

Output strictly VALID JSON (no markdown code blocks):
{{
    "title": "Video Title",
    "scenes": [
        {{
            "heading": "Scene Title",
            "narration": "Detailed voice-over text. This should be conversational and educational. Explain concepts clearly.",
            "visual_type": "flowchart|comparison|diagram|list|highlight|code",
            "visual_elements": ["element1", "element2", "element3"]
        }}
    ]
}}
"""

    try:
        response = model.generate_content(prompt)
        text_content = response.text.strip()
        if text_content.startswith("```json"):
            text_content = text_content[7:]
        if text_content.startswith("```"):
            text_content = text_content[3:]
        if text_content.endswith("```"):
            text_content = text_content[:-3]
        text_content = text_content.strip()
            
        script_data = json.loads(text_content)
        return script_data
    except Exception as e:
        print(f"Error generating script: {e}")
        return {
            "title": f"Error: {topic}",
            "scenes": [
                {
                    "heading": "Error",
                    "narration": "Failed to generate script from AI.",
                    "visual_type": "highlight",
                    "visual_elements": ["Error"]
                }
            ]
        }

if __name__ == "__main__":
    print(json.dumps(generate_script("How DNS Works"), indent=2))
