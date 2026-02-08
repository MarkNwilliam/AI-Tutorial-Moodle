#!/usr/bin/env python3
"""
CONSOLIDATED VIDEO GENERATOR
Supports both Beamer-based scenes and standalone Python script scenes.
Takes JSON input, creates videos with custom voiceovers.
"""

import json
import os
import subprocess
import asyncio
import time
from pathlib import Path
from typing import List, Dict, Tuple
import edge_tts

# Import existing modules
from videogeneratorv2 import (
    json_to_beamer,
    compile_latex,
    cleanup_temp_files,
    TEMP_DIR,
    VOICE
)
from parallel_pdf_converter import convert_pdf_to_images_optimized as convert_pdf_to_images
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel

# ========== CONFIGURATION ==========
TESTS_DIR = Path(__file__).resolve().parent / 'tests'

# ========== SCENE TYPE DEFINITIONS ==========
BEAMER_SCENE_TYPES = {
    "intro", "bullet", "code", "formula", "math", "comparison",
    "explainer", "circular_diagram", "image_text", "image_bullets"
}

STANDALONE_SCENE_TYPES = {
    "system_diagram": "system_diagram.py",
    "porter_model": "porter_model.py",
    "fullmindmap": "fullmindmap.py",
    "chemistry_reaction": "chemistry_reaction.py",
    "supply_chain": "supply_chain.py",
    "flowchart": "flowchart.py",
    "decision_tree": "decision_tree.py",
    "consort_diagram": "consort_diagram.py",
    "dfd_diagram": "dfd_diagram.py",
    "dialectics_diagram": "dialectics_diagram.py",
    "directory_structure": "directory_structure.py",
    "doa_diagram": "doa_diagram.py",
    "financial_markets": "financial_markets.py",
    "math_flowchart": "math_flowchart.py",
    "matrix_flow": "matrix_flow.py",
    "navigation": "navigation.py",
    "process_flow": "process_flow.py",
    "scenario_tree": "scenario_tree.py",
    "thesis_diagram": "thesis_diagram.py",
    "2levelmindmap": "2levelmindmap.py",
    "minimalmindmap": "minimalmindmap.py",
    "circulardiagram": "circulardiagram.py",
    "code_annotation": "code_annotation.py",
    "smartdiagram": "smartdiagram.py",
    "piechart": "piechart.py",
    "node_graphy": "node_graphy.py",
    "activity_lifecycle": "activity_lifecycle.py",
}


class OptimizedAudioGenerator:
    """
    Optimized audio generation - TRUE parallel processing.
    """
    
    def __init__(self, temp_dir=TEMP_DIR):
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
    
    async def generate_all_audio(self, voiceover_texts: List[str]) -> List[str]:
        """
        Generates all audio files in parallel using asyncio.gather().
        """
        print(f"\n🎤 Generating {len(voiceover_texts)} audio files (TRUE PARALLEL)...")
        tasks = [
            self._generate_single_audio(text, i) 
            for i, text in enumerate(voiceover_texts, 1)
        ]
        audio_paths = await asyncio.gather(*tasks)
        print(f"✓ All {len(audio_paths)} audio files generated concurrently\n")
        return audio_paths
    
    async def _generate_single_audio(self, text: str, slide_num: int) -> str:
        """
        Generates a single audio file asynchronously.
        """
        output_path = self.temp_dir / f"voiceover_{slide_num}.mp3"
        if not text or text.strip() == "":
            return await self._create_silent_audio_optimized(slide_num, output_path)
        
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save(str(output_path))
            if not output_path.exists():
                raise Exception("TTS file not created")
            size_kb = output_path.stat().st_size / 1024
            print(f"  ✓ Slide {slide_num}: TTS generated ({len(text)} chars, {size_kb:.1f}KB)")
        except Exception as e:
            print(f"  ⚠️  Slide {slide_num}: TTS failed ({e}), using silent audio")
            return await self._create_silent_audio_optimized(slide_num, output_path)
        
        return str(output_path)
    
    async def _create_silent_audio_optimized(self, slide_num: int, output_path: Path) -> str:
        """
        Creates a silent MP3 file efficiently using ffmpeg.
        """
        cmd = [
            'ffmpeg', '-y', '-loglevel', 'error',
            '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
            '-t', '2', '-c:a', 'libmp3lame', '-b:a', '128k', str(output_path)
        ]
        process = await asyncio.create_subprocess_exec(*cmd)
        await process.communicate()
        if process.returncode == 0:
            size_kb = output_path.stat().st_size / 1024
            print(f"  ✓ Slide {slide_num}: Silent audio ({size_kb:.1f}KB)")
        else:
            print(f"  ⚠️  Silent audio generation failed for slide {slide_num}")
        return str(output_path)


async def execute_standalone_scene(script_name: str, scene_data: Dict, temp_dir: Path) -> Tuple[str, str]:
    """
    Execute a standalone Python script to generate a PDF scene.
    First checks for pre-existing PDF, then attempts generation if not found.
    Returns: (pdf_path, voiceover_text)
    """
    script_path = TESTS_DIR / script_name
    
    # Extract output name from scene_data or use default
    output_name = scene_data.get("output_name", script_name.replace(".py", ""))
    expected_pdf_name = f"{output_name}.pdf"
    
    # Check if PDF already exists in tests directory
    existing_pdf_path = TESTS_DIR / expected_pdf_name
    
    if existing_pdf_path.exists():
        print(f"  ✓ Using existing PDF: {expected_pdf_name}")
        # Copy to temp dir
        final_pdf_path = temp_dir / f"standalone_{expected_pdf_name}"
        import shutil
        shutil.copy(existing_pdf_path, final_pdf_path)
        voiceover = scene_data.get("voiceover", "")
        return str(final_pdf_path), voiceover
    
    # PDF doesn't exist, try to generate it
    if not script_path.exists():
        print(f"  ⚠️  Script not found: {script_path}")
        return None, ""
    
    print(f"  🔧 Executing: {script_name} (generating PDF)")
    
    # Run the script from within the 'tests' directory
    cmd = f'python3 "{script_path.name}"'
    
    process = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(TESTS_DIR)
    )
    stdout, stderr = await process.communicate()
    
    # Check if PDF was generated
    generated_pdf_path = TESTS_DIR / expected_pdf_name
    
    if generated_pdf_path.exists():
        # Move PDF to temp dir
        final_pdf_path = temp_dir / f"standalone_{generated_pdf_path.name}"
        generated_pdf_path.rename(final_pdf_path)
        
        print(f"  ✓ Generated: {final_pdf_path.name}")
        voiceover = scene_data.get("voiceover", "")
        return str(final_pdf_path), voiceover
    else:
        print(f"  ⚠️  Failed to generate PDF for {script_name}")
        if stdout:
            print(f"     STDOUT: {stdout.decode().strip()[:200]}")
        if stderr:
            print(f"     STDERR: {stderr.decode().strip()[:200]}")
        return None, ""



def process_json_scenes(json_data: Dict) -> Tuple[List[Dict], List[str]]:
    """
    Process JSON and categorize scenes into Beamer and standalone types.
    Returns: (scenes_list, voiceovers_list)
    """
    scenes = []
    voiceovers = []
    
    # Add empty voiceovers for auto-generated Beamer slides
    # Title page and Outline
    has_beamer_scenes = False
    
    for section in json_data.get("sections", []):
        for slide in section.get("slides", []):
            scene_type = slide.get("scene", slide.get("type", "bullet"))
            
            if scene_type in BEAMER_SCENE_TYPES:
                has_beamer_scenes = True
                scenes.append({
                    "type": "beamer",
                    "data": slide
                })
                voiceovers.append(slide.get("voiceover", ""))
            
            elif scene_type in STANDALONE_SCENE_TYPES:
                script_name = STANDALONE_SCENE_TYPES[scene_type]
                scenes.append({
                    "type": "standalone",
                    "script": script_name,
                    "data": slide
                })
                voiceovers.append(slide.get("voiceover", ""))
            
            else:
                # Unknown scene type, treat as bullet
                print(f"  ⚠️  Unknown scene type '{scene_type}', treating as bullet")
                scenes.append({
                    "type": "beamer",
                    "data": slide
                })
                voiceovers.append(slide.get("voiceover", ""))
    
    # If we have Beamer scenes, we need to account for title and outline slides
    if has_beamer_scenes:
        # These will be added when we generate the full Beamer PDF
        pass
    
    return scenes, voiceovers


async def generate_video_from_json(json_file: str, output_video: str = "output_video.mp4"):
    """
    Main function to generate video from JSON with mixed scene types.
    """
    start_time = time.time()
    
    print(f"\n{'='*70}")
    print(f"CONSOLIDATED VIDEO GENERATOR")
    print(f"{'='*70}\n")
    
    # 1. Load JSON
    print("1️⃣  Loading JSON configuration...")
    with open(json_file, 'r') as f:
        json_data = json.load(f)
    print(f"  ✓ Loaded: {json_file}")
    
    # 2. Process scenes
    print("\n2️⃣  Processing scene definitions...")
    scenes, voiceovers = process_json_scenes(json_data)
    print(f"  ✓ Found {len(scenes)} scenes")
    
    # Count scene types
    beamer_count = sum(1 for s in scenes if s["type"] == "beamer")
    standalone_count = sum(1 for s in scenes if s["type"] == "standalone")
    print(f"    - Beamer scenes: {beamer_count}")
    print(f"    - Standalone scenes: {standalone_count}")
    
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(exist_ok=True)
    
    all_pdfs = []
    all_voiceovers = []
    
    # 3. Generate Beamer PDF if we have Beamer scenes
    if beamer_count > 0:
        print("\n3️⃣  Generating Beamer presentation...")
        
        # Create a temporary JSON with only Beamer scenes
        beamer_json = {
            "title": json_data.get("title", "Presentation"),
            "short_title": json_data.get("short_title", ""),
            "subtitle": json_data.get("subtitle", ""),
            "author": json_data.get("author", ""),
            "short_author": json_data.get("short_author", ""),
            "institute": json_data.get("institute", ""),
            "date": json_data.get("date", r"\today"),
            "theme": json_data.get("theme", "Madrid"),
            "colortheme": json_data.get("colortheme", "dolphin"),
            "key_takeaways": json_data.get("key_takeaways", []),
            "sections": []
        }
        
        # Filter only Beamer scenes
        for section in json_data.get("sections", []):
            beamer_slides = [
                slide for slide in section.get("slides", [])
                if slide.get("scene", slide.get("type", "bullet")) in BEAMER_SCENE_TYPES
            ]
            if beamer_slides:
                beamer_json["sections"].append({
                    "title": section["title"],
                    "slides": beamer_slides
                })
        
        # Generate Beamer PDF
        temp_beamer_json = str(temp_dir / "temp_beamer.json")
        with open(temp_beamer_json, 'w') as f:
            json.dump(beamer_json, f, indent=2)
        
        beamer_tex = str(temp_dir / "beamer_presentation.tex")
        json_to_beamer(temp_beamer_json, beamer_tex, compile_pdf=True)
        
        beamer_pdf = beamer_tex.replace('.tex', '.pdf')
        if os.path.exists(beamer_pdf):
            all_pdfs.append(beamer_pdf)
            # Add voiceovers for title and outline
            all_voiceovers.extend(["", ""])  # Title and Outline
            # Add voiceovers for content slides
            for scene in scenes:
                if scene["type"] == "beamer":
                    all_voiceovers.append(scene["data"].get("voiceover", ""))
            # Add voiceovers for conclusion slides
            all_voiceovers.extend(["", ""])  # Summary and Thank You
            print(f"  ✓ Beamer PDF created with {beamer_count} content slides")
    
    # 4. Generate standalone scene PDFs
    if standalone_count > 0:
        print(f"\n4️⃣  Generating {standalone_count} standalone scenes...")
        for scene in scenes:
            if scene["type"] == "standalone":
                pdf_path, voiceover = await execute_standalone_scene(
                    scene["script"],
                    scene["data"],
                    temp_dir
                )
                if pdf_path:
                    all_pdfs.append(pdf_path)
                    all_voiceovers.append(voiceover)
    
    if not all_pdfs:
        print("\n❌ No PDFs were generated. Aborting video creation.")
        return
    
    # 5. Convert all PDFs to images
    print(f"\n5️⃣  Converting {len(all_pdfs)} PDFs to images...")
    all_images = []
    for pdf_path in all_pdfs:
        images = convert_pdf_to_images(pdf_path, str(temp_dir))
        all_images.extend(images)
    print(f"  ✓ Converted to {len(all_images)} images")
    
    # 6. Generate audio for all scenes
    print(f"\n6️⃣  Generating audio narrations...")
    audio_gen = OptimizedAudioGenerator(temp_dir=str(temp_dir))
    audio_paths = await audio_gen.generate_all_audio(all_voiceovers)
    
    # 7. Assemble the final video
    print(f"\n7️⃣  Assembling the final video...")
    await create_video_with_custom_voiceovers_parallel(
        all_images,
        audio_paths,
        output_video,
        str(temp_dir)
    )
    
    # 8. Cleanup
    print(f"\n8️⃣  Cleaning up temporary files...")
    cleanup_temp_files(str(temp_dir))
    print("  ✓ Cleanup complete.")
    
    total_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f"✅ Video generated successfully: {output_video}")
    print(f"{'='*70}")
    print(f"⏱️  TOTAL GENERATION TIME: {total_time:.2f}s ({total_time/60:.2f} minutes)")
    print(f"{'='*70}\n")


def create_example_mixed_json(output_file: str = "mixed_tutorial.json"):
    """
    Create an example JSON with mixed Beamer and standalone scenes.
    Uses standalone scenes that have pre-existing PDFs.
    """
    example = {
        "title": "Advanced Tutorial with Mixed Scenes",
        "short_title": "Mixed Tutorial",
        "subtitle": "Combining Beamer and Standalone Visualizations",
        "author": "Dr. Example",
        "short_author": "Example",
        "institute": "Example University",
        "date": r"\today",
        "theme": "Madrid",
        "colortheme": "dolphin",
        "key_takeaways": [
            "Beamer scenes are great for text and code",
            "Standalone scenes excel at complex diagrams",
            "Combining both gives maximum flexibility"
        ],
        "sections": [
            {
                "title": "Introduction",
                "slides": [
                    {
                        "title": "Welcome",
                        "scene": "intro",
                        "voiceover": "Welcome to this advanced tutorial demonstrating mixed scene types.",
                        "content": {
                            "title": "Mixed Scene Tutorial",
                            "title_size": "Huge",
                            "subtitle": "The Best of Both Worlds",
                            "description": "Combining Beamer slides with standalone visualizations"
                        }
                    },
                    {
                        "title": "Mind Map Overview",
                        "scene": "fullmindmap",
                        "output_name": "test_mindmap",
                        "voiceover": "This mind map shows the structure of TikZ, a powerful graphics package for LaTeX."
                    },
                    {
                        "title": "Key Concepts",
                        "scene": "bullet",
                        "voiceover": "Here are the key concepts we'll cover in this tutorial.",
                        "content": {
                            "items": [
                                "Beamer-based slides for text content",
                                "Standalone scripts for complex diagrams",
                                "Seamless integration of both approaches",
                                "Automated video generation with voiceovers"
                            ]
                        }
                    },
                    {
                        "title": "Decision Tree Example",
                        "scene": "decision_tree",
                        "output_name": "test_decision_tree",
                        "voiceover": "This decision tree visualizes a model selection process with different evaluation paths."
                    },
                    {
                        "title": "Code Example",
                        "scene": "code",
                        "voiceover": "Here's a simple Python code example demonstrating the concepts.",
                        "content": {
                            "code": "def generate_video(json_file):\n    # Load configuration\n    with open(json_file) as f:\n        config = json.load(f)\n    \n    # Process scenes\n    scenes = process_scenes(config)\n    \n    # Generate video\n    return create_video(scenes)",
                            "language": "Python",
                            "caption": "Video generation function"
                        }
                    },
                    {
                        "title": "Flowchart Visualization",
                        "scene": "flowchart",
                        "output_name": "test_flowchart",
                        "voiceover": "This flowchart illustrates a complex decision-making process with multiple branches and outcomes."
                    }
                ]
            }
        ]
    }
    
    with open(output_file, 'w') as f:
        json.dump(example, f, indent=2)
    
    print(f"✓ Example mixed JSON created: {output_file}")
    return example



if __name__ == "__main__":
    import sys
    
    print("\n" + "="*60)
    print("CONSOLIDATED VIDEO GENERATOR")
    print("="*60)
    
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)
    
    # Check command line arguments
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
        output_video = sys.argv[2] if len(sys.argv) > 2 else "output_video.mp4"
    else:
        # Create example and use it
        print("\nNo JSON file provided. Creating example...")
        create_example_mixed_json("mixed_tutorial.json")
        json_file = "mixed_tutorial.json"
        output_video = "mixed_tutorial_video.mp4"
    
    asyncio.run(generate_video_from_json(json_file, output_video))
