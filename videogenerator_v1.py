#!/usr/bin/env python3
"""
SIMPLIFIED VIDEO GENERATOR V1
Clean interface to generate videos from JSON (inline or file)
"""

import asyncio
import json
import os
import tempfile
from videogenerator import (
    json_to_beamer,
    convert_pdf_to_images,
    extract_voiceovers_from_json,
    create_voiceover_audio_parallel,
    create_video_with_custom_voiceovers,
    cleanup_temp_files,
    TEMP_DIR
)
from image_scenes import create_image_text_scene, create_image_bullets_scene


class VideoGenerator:
    """Simple class to generate videos from JSON data"""
    
    def __init__(self, temp_dir=TEMP_DIR):
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)
    
    async def generate_from_dict(self, json_data: dict, output_video: str = "output_video.mp4"):
        """
        Generate video directly from Python dictionary
        
        Args:
            json_data: Dictionary containing presentation structure
            output_video: Output video filename
        """
        # Create temporary JSON file in CURRENT directory (like original)
        temp_json = "temp_presentation.json"
        
        with open(temp_json, 'w') as f:
            json.dump(json_data, f, indent=2)
        
        # Generate video using the JSON file
        await self.generate_from_file(temp_json, output_video)
        
        # Cleanup temp JSON
        if os.path.exists(temp_json):
            os.remove(temp_json)
    
    async def generate_from_file(self, json_file: str, output_video: str = None):
        """
        Generate video from JSON file
        
        Args:
            json_file: Path to JSON file
            output_video: Output video filename (auto-generated if None)
        """
        if output_video is None:
            output_video = json_file.replace('.json', '_video.mp4')
        
        print(f"\n🚀 Generating video from: {json_file}")
        print(f"   Output: {output_video}\n")
        
        # Step 1: Create PDF from JSON
        print("1️⃣  Creating PDF slides...")
        tex_file = json_file.replace('.json', '.tex')
        pdf_file = json_file.replace('.json', '.pdf')
        
        # Check if pdflatex is available
        import subprocess
        try:
            result = subprocess.run(['pdflatex', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print("⚠️  pdflatex found but returned error")
                print(f"   {result.stderr[:200]}")
        except FileNotFoundError:
            print("\n❌ ERROR: pdflatex not found!")
            print("\n📥 Install LaTeX:")
            print("   macOS: brew install --cask mactex")
            print("   Ubuntu: sudo apt-get install texlive-full")
            print("   Windows: Install MikTeX from miktex.org")
            raise Exception("pdflatex not installed")
        
        json_to_beamer(json_file, tex_file, compile_pdf=True)
        
        if not os.path.exists(pdf_file):
            # Show more detailed error
            print(f"\n❌ PDF not created: {pdf_file}")
            print(f"   Checking LaTeX log file...")
            log_file = tex_file.replace('.tex', '.log')
            if os.path.exists(log_file):
                print(f"\n📄 LaTeX log (last 30 lines):")
                with open(log_file, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-30:]:
                        if 'error' in line.lower() or '!' in line:
                            print(f"   {line.rstrip()}")
            raise Exception(f"Failed to create PDF: {pdf_file}")
        
        # Step 2: Extract voiceovers
        print("\n2️⃣  Extracting voiceovers...")
        voiceover_texts = extract_voiceovers_from_json(json_file)
        
        # Step 3: Convert PDF to images
        print("\n3️⃣  Converting PDF to images...")
        image_paths = convert_pdf_to_images(pdf_file, self.temp_dir)
        
        # Step 4: Generate audio
        print("\n4️⃣  Generating audio narration...")
        audio_paths = await create_voiceover_audio_parallel(voiceover_texts, self.temp_dir)
        
        # Ensure matching lengths
        min_length = min(len(image_paths), len(audio_paths))
        image_paths = image_paths[:min_length]
        audio_paths = audio_paths[:min_length]
        
        # Step 5: Create video
        print("\n5️⃣  Creating final video...")
        create_video_with_custom_voiceovers(image_paths, audio_paths, output_video)
        
        # Step 6: Cleanup
        print("\n6️⃣  Cleaning up temporary files...")
        cleanup_temp_files(self.temp_dir)
        
        print(f"\n✅ Video generated successfully: {output_video}\n")
        return output_video


# ========== EXAMPLE JSON TEMPLATES ==========

def create_simple_presentation():
    """Create a simple 3-slide presentation"""
    return {
    "title": "AI and Machine Learning",
    "author": "Tech Educator",
    "sections": [
        {
            "title": "Introduction",
            "slides": [
                {
                    "title": "What is Machine Learning?",
                    "type": "image_text",
                    "voiceover": "Machine learning is a subset of AI...",
                    "content": {
                        "image_keyword": "machine learning",
                        "text": "ML enables computers to learn from data."
                    }
                },
                {
                    "title": "Python for AI",
                    "type": "image_bullets",
                    "voiceover": "Python is the leading ML language...",
                    "content": {
                        "image_keyword": "python programming",
                        "bullets": [
                            "Simple syntax",
                            "Rich ecosystem",
                            "Large community"
                        ]
                    }
                }
            ]
        }
    ]
}

def create_comprehensive_presentation():
    """Create a more detailed presentation with multiple scene types"""
    return {
        "title": "Advanced Python Concepts",
        "short_title": "Python Advanced",
        "subtitle": "Data Structures and Algorithms",
        "author": "Dr. Sarah Johnson",
        "institute": "Tech University",
        "theme": "Madrid",
        "colortheme": "dolphin",
        "sections": [
            {
                "title": "Data Structures",
                "slides": [
                    {
                        "title": "Python Data Structures",
                        "type": "columns",
                        "voiceover": "Python offers several built-in data structures. On the left we have basic types like integers and strings. On the right we have collection types like lists and dictionaries.",
                        "content": [
                            {
                                "width": 0.48,
                                "title": "Basic Types",
                                "type": "text",
                                "content": "\\begin{itemize}\\item \\texttt{int}: Integers\\item \\texttt{float}: Decimals\\item \\texttt{str}: Text\\item \\texttt{bool}: True/False\\end{itemize}"
                            },
                            {
                                "width": 0.48,
                                "title": "Collections",
                                "type": "text",
                                "content": "\\begin{itemize}\\item \\texttt{list}: Ordered items\\item \\texttt{dict}: Key-value pairs\\item \\texttt{set}: Unique items\\item \\texttt{tuple}: Immutable list\\end{itemize}"
                            }
                        ]
                    },
                    {
                        "title": "List Operations",
                        "type": "code",
                        "voiceover": "Here are common list operations in Python. We can create lists, add items, remove items, and perform slicing operations.",
                        "content": {
                            "code": "# Create list\nfruits = [\"apple\", \"banana\", \"cherry\"]\n\n# Add items\nfruits.append(\"date\")\nfruits.insert(0, \"avocado\")\n\n# Remove items\nfruits.remove(\"banana\")\npopped = fruits.pop()\n\n# Slicing\nfirst_two = fruits[:2]\nprint(first_two)",
                            "language": "Python",
                            "caption": "List manipulation examples"
                        }
                    },
                    {
                        "title": "Time Complexity",
                        "type": "table",
                        "voiceover": "Understanding time complexity is crucial. This table shows the performance characteristics of common operations on different data structures.",
                        "content": {
                            "alignment": "lccc",
                            "headers": ["Operation", "List", "Set", "Dict"],
                            "rows": [
                                ["Access", "O(1)", "N/A", "O(1)"],
                                ["Search", "O(n)", "O(1)", "O(1)"],
                                ["Insert", "O(n)", "O(1)", "O(1)"],
                                ["Delete", "O(n)", "O(1)", "O(1)"]
                            ],
                            "caption": "Average time complexity"
                        }
                    }
                ]
            }
        ],
        "key_takeaways": [
            "Choose the right data structure",
            "Consider time complexity",
            "Practice with examples"
        ]
    }


# ========== SIMPLE USAGE EXAMPLES ==========

async def example_inline_json():
    """Example: Generate video from inline JSON"""
    
    # Define your presentation as a Python dictionary
    my_presentation = {
        "title": "My Custom Presentation",
        "author": "Your Name",
        "sections": [
            {
                "title": "Main Topic",
                "slides": [
                    {
                        "title": "Introduction",
                        "scene": "bullet",
                        "voiceover": "This is my custom presentation about an interesting topic.",
                        "content": {
                            "items": [
                                "Point number one",
                                "Point number two",
                                "Point number three"
                            ]
                        }
                    }
                ]
            }
        ]
    }
    
    # Generate video
    generator = VideoGenerator()
    await generator.generate_from_dict(my_presentation, "my_video.mp4")


async def example_from_file():
    """Example: Generate video from JSON file"""
    generator = VideoGenerator()
    await generator.generate_from_file("tutorial.json", "tutorial_video.mp4")


async def example_simple_template():
    """Example: Use pre-built simple template"""
    generator = VideoGenerator()
    presentation = create_simple_presentation()
    await generator.generate_from_dict(presentation, "simple_tutorial.mp4")


async def example_comprehensive_template():
    """Example: Use pre-built comprehensive template"""
    generator = VideoGenerator()
    presentation = create_comprehensive_presentation()
    await generator.generate_from_dict(presentation, "advanced_tutorial.mp4")


# ========== MAIN ==========

async def main():
    """Main entry point - choose your example here"""
    
    print("\n" + "="*60)
    print("VIDEO GENERATOR V1 - Examples")
    print("="*60 + "\n")
    
    print("Choose an example:")
    print("1. Simple template (3 slides)")
    print("2. Comprehensive template (multiple scenes)")
    print("3. Custom inline JSON")
    print("4. From JSON file")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == "1":
        await example_simple_template()
    elif choice == "2":
        await example_comprehensive_template()
    elif choice == "3":
        await example_inline_json()
    elif choice == "4":
        json_file = input("Enter JSON file path: ").strip()
        output_video = input("Enter output video name (or press Enter for auto): ").strip()
        generator = VideoGenerator()
        await generator.generate_from_file(
            json_file, 
            output_video if output_video else None
        )
    else:
        print("Invalid choice")


if __name__ == "__main__":
    asyncio.run(main())