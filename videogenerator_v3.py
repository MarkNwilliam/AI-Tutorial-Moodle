#!/usr/bin/env python3
"""
OPTIMIZED VIDEO GENERATOR V2
This version has been refactored to run standalone scene-generation
scripts and combine their outputs into a final video.
"""
import asyncio
import json
import os
import time
from pathlib import Path
from typing import List, Dict
import edge_tts
import subprocess

# Import your existing modules
from videogeneratorv2 import (
    cleanup_temp_files,
    TEMP_DIR
)
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel
from parallel_pdf_converter import convert_pdf_to_images_optimized as convert_pdf_to_images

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
            communicate = edge_tts.Communicate(text, "en-US-GuyNeural")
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


async def main():
    """
    New test runner for generating a video from 7 standalone scenes.
    This approach executes each scene's Python script to generate a PDF,
    then combines their outputs into a video.
    """
    start_time = time.time()
    
    # 1. Define the 7 scenes to test
    scenes_to_generate = [
        {
            "script_name": "system_diagram.py", "output_name": "test_system_diagram",
            "voiceover": "This slide visualizes a complex process for Automated Speech Recognition system combination, showing both training and validation phases."
        },
        {
            "script_name": "porter_model.py", "output_name": "test_porter_model",
            "voiceover": "This slide uses the Porter's Five Forces model to analyze the competitive landscape for FOSS in Chrome, detailing rivalry and other market forces."
        },
        {
            "script_name": "fullmindmap.py", "output_name": "test_full_mindmap",
            "voiceover": "This mind map demonstrates a multi-level structure, branching from the root concept of TikZ into graphs, basics, and diagrams."
        },
        {
            "script_name": "chemistry_reaction.py", "output_name": "test_chemistry_reaction",
            "voiceover": "Here we visualize two redox reactions using chemical equation formatting, showing oxidation and reduction processes for Sodium and Chlorine."
        },
        {
            "script_name": "supply_chain.py", "output_name": "test_supply_chain",
            "voiceover": "This slide displays a supply chain model, showing the relationship between a manufacturer and two retailers."
        },
        {
            "script_name": "flowchart.py", "output_name": "test_flowchart_main",
            "voiceover": "This flowchart illustrates a protocol for managing a stroke, from initial presentation to discharge.",
        },
        {
            "script_name": "decision_tree.py", "output_name": "test_decision_tree",
            "voiceover": "This decision tree visualizes a model selection process, with different paths for candidate evaluation."
        }
    ]

    tests_dir = Path(__file__).resolve().parent / 'tests'
    temp_dir = Path(TEMP_DIR)
    
    generated_pdfs = []
    voiceovers = []
    
    # 2. Generate a separate PDF for each scene by running its script
    print("1️⃣  Generating individual PDFs for each scene...")
    for scene in scenes_to_generate:
        script_path = tests_dir / scene["script_name"]
        
        # We must run the script from within the 'tests' directory so it can find its own dependencies
        cmd = f'python3 "{script_path.name}"'
        
        process = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(tests_dir) # Set the current working directory
        )
        stdout, stderr = await process.communicate()

        # The scripts generate PDFs with a fixed name, let's find it
        # e.g., porter_model.py generates test_porter_model.pdf
        expected_pdf_name = scene['output_name'] + '.pdf'
        generated_pdf_path = tests_dir / expected_pdf_name

        if generated_pdf_path.exists():
            # Move PDF to temp dir to avoid name clashes and for easier cleanup
            final_pdf_path = temp_dir / generated_pdf_path.name
            generated_pdf_path.rename(final_pdf_path)
            
            generated_pdfs.append(str(final_pdf_path))
            voiceovers.append(scene["voiceover"])
            print(f"  ✓ Successfully generated and moved {final_pdf_path.name}")
        else:
            print(f"  ⚠️  Failed to generate PDF for {script_path.name}")
            if stdout: print(f"     STDOUT: {stdout.decode().strip()}")
            if stderr: print(f"     STDERR: {stderr.decode().strip()}")

    if not generated_pdfs:
        print("\n❌ No PDFs were generated. Aborting video creation.")
        return

    # 3. Convert all generated PDFs to images
    print("\n2️⃣  Converting all PDFs to images...")
    all_images = []
    for pdf_path in generated_pdfs:
        # Each PDF is a single slide, so the result is a list with one image
        images = convert_pdf_to_images(pdf_path, str(temp_dir))
        all_images.extend(images)
    print(f"  ✓ Converted {len(generated_pdfs)} PDFs to {len(all_images)} images.")

    # 4. Generate audio for all scenes
    print("\n3️⃣  Generating audio narrations...")
    audio_gen = OptimizedAudioGenerator(temp_dir=str(temp_dir))
    audio_paths = await audio_gen.generate_all_audio(voiceovers)

    # 5. Assemble the final video
    print("\n4️⃣  Assembling the final video...")
    output_video_path = "test_7_scenes_standalone.mp4"
    await create_video_with_custom_voiceovers_parallel(all_images, audio_paths, output_video_path, str(temp_dir))
    
    # 6. Cleanup
    print("\n5️⃣  Cleaning up temporary files...")
    cleanup_temp_files(str(temp_dir))
    print("  ✓ Cleanup complete.")

    total_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f"✅ Video generated successfully: {output_video_path}")
    print(f"{'='*70}")
    print(f"⏱️  TOTAL GENERATION TIME: {total_time:.2f}s ({total_time/60:.2f} minutes)")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("OPTIMIZED VIDEO GENERATOR - STANDALONE SCENE TEST")
    print("="*60)
    
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)
        
    asyncio.run(main())
