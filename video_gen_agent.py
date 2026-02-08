import os
import sys
import json
import argparse
import google.generativeai as genai
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Import our core generator and prompts
from simple_video_generator import generate_video_from_json
from scene_definitions import get_system_prompt

# Load environment variables
load_dotenv()

def generate_script_from_prompt(topic: str, model_name: str = "gemini-1.5-flash") -> Dict[str, Any]:
    """
    Generates a video script JSON from a user topic using Gemini.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Error: GEMINI_API_KEY not found in environment variables.")
        print("Please create a .env file with GEMINI_API_KEY=your_key_here")
        sys.exit(1)

    genai.configure(api_key=api_key)
    
    # Use the requested model
    model = genai.GenerativeModel(model_name)
    
    system_prompt = get_system_prompt()
    user_message = f"Create a video tutorial about: {topic}"
    
    print(f"\n🤖 Asking Gemini ({model_name}) to write a script about: '{topic}'...")
    
    try:
        # Generate with JSON mode if supported, or just prompt engineering
        response = model.generate_content(
            f"{system_prompt}\n\nUSER PROMPT: {user_message}",
            generation_config={"response_mime_type": "application/json"}
        )
        
        response_text = response.text
        
        # Basic cleanup if markdown checks slipped through
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        script_data = json.loads(response_text)
        return script_data
        
    except Exception as e:
        print(f"❌ Gemini Error: {str(e)}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="AI Video Generator using Gemini")
    parser.add_argument("topic", help="The topic of the video tutorial")
    parser.add_argument("--model", default="gemini-1.5-flash", help="Gemini model to use (default: gemini-1.5-flash)")
    parser.add_argument("--output", default="ai_generated_video.mp4", help="Output video filename")
    
    args = parser.parse_args()
    
    # 1. Generate JSON
    script_data = generate_script_from_prompt(args.topic, args.model)
    
    # Save the JSON for inspection
    json_filename = f"{args.topic.lower().replace(' ', '_')}.json"
    with open(json_filename, "w") as f:
        json.dump(script_data, f, indent=4)
    print(f"✓ Saved script to: {json_filename}")
    
    # 2. Generate Video
    print(f"\n🎬 Generating video: {args.output}")
    try:
        # Use asyncio.run if the generator was fully async, 
        # but simple_video_generator uses an internal loop or main func.
        # Checking simple_video_generator.py, generate_video_from_json is synchronous wrapper
        # that runs the async loop internally.
        generate_video_from_json(json_filename, args.output)
        
        print(f"\n✨ Video creation complete: {args.output}")
        
    except Exception as e:
        print(f"❌ Video Generation Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
