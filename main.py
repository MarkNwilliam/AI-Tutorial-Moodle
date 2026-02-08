#!/usr/bin/env python3
"""
PDF to Video Converter with Edge TTS - OPTIMIZED VERSION
Converts tutorial.pdf into a video with speech narration
Much faster with parallel processing and FFmpeg
"""

import asyncio
import edge_tts
from pdf2image import convert_from_path
from PyPDF2 import PdfReader
from PIL import Image
import os
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor
import json

# Configuration
PDF_FILE = "tutorial.pdf"
OUTPUT_VIDEO = "tutorial_video.mp4"
VOICE = "en-US-GuyNeural"  # Male voice, change to "en-US-JennyNeural" for female
TEMP_DIR = "temp_pdf_video"
MAX_WORKERS = 4  # Parallel processing threads

async def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file"""
    print(f"📄 Reading PDF: {pdf_path}")
    try:
        reader = PdfReader(pdf_path)
        text_by_page = []
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text.strip():
                text_by_page.append(text.strip())
                print(f"  ✓ Page {i+1}")
            else:
                text_by_page.append(f"Page {i+1}")
                
        return text_by_page
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
        sys.exit(1)

def convert_pdf_to_images(pdf_path, output_folder):
    """Convert PDF pages to images"""
    print(f"🖼️  Converting PDF to images...")
    try:
        os.makedirs(output_folder, exist_ok=True)
        
        # Lower DPI for faster processing
        images = convert_from_path(pdf_path, dpi=150)
        image_paths = []
        
        for i, image in enumerate(images):
            image_path = os.path.join(output_folder, f"page_{i+1}.png")
            # Resize for faster processing
            image = image.resize((1280, 720), Image.LANCZOS)
            image.save(image_path, "PNG", optimize=True)
            image_paths.append(image_path)
            
        print(f"  ✓ Created {len(image_paths)} images")
        return image_paths
    except Exception as e:
        print(f"❌ Error converting PDF: {e}")
        sys.exit(1)

async def generate_speech(text, output_path, page_num):
    """Generate speech audio from text using Edge TTS"""
    try:
        text_chunk = text[:1000] if len(text) > 1000 else text
        communicate = edge_tts.Communicate(text_chunk, VOICE)
        await communicate.save(output_path)
        print(f"  ✓ Audio {page_num}")
        return output_path
    except Exception as e:
        print(f"❌ Error generating speech for page {page_num}: {e}")
        raise

async def create_audio_files_parallel(text_by_page, output_folder):
    """Create audio files for all pages in parallel"""
    print(f"🎤 Generating speech audio (parallel)...")
    
    tasks = []
    for i, text in enumerate(text_by_page):
        audio_path = os.path.join(output_folder, f"audio_{i+1}.mp3")
        tasks.append(generate_speech(text, audio_path, i+1))
    
    audio_paths = await asyncio.gather(*tasks)
    return audio_paths

def get_audio_duration(audio_path):
    """Get audio duration using ffprobe"""
    try:
        cmd = [
            'ffprobe', '-v', 'error', '-show_entries',
            'format=duration', '-of', 'json', audio_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        data = json.loads(result.stdout)
        return float(data['format']['duration'])
    except Exception as e:
        print(f"Warning: Could not get duration for {audio_path}, using 5s default")
        return 5.0

def create_video_ffmpeg(image_paths, audio_paths, output_path):
    """Create video using FFmpeg directly (much faster than MoviePy)"""
    print(f"🎬 Creating video with FFmpeg...")
    
    try:
        # Create a concat file for FFmpeg
        concat_file = os.path.join(TEMP_DIR, "concat.txt")
        video_segments = []
        
        # Create individual video segments
        for i, (img_path, audio_path) in enumerate(zip(image_paths, audio_paths)):
            print(f"  ⏳ Processing clip {i+1}/{len(image_paths)}...")
            
            segment_path = os.path.join(TEMP_DIR, f"segment_{i+1}.mp4")
            
            # Create video segment with image and audio
            cmd = [
                'ffmpeg', '-y', '-loop', '1', '-i', img_path,
                '-i', audio_path,
                '-c:v', 'libx264', '-tune', 'stillimage',
                '-c:a', 'aac', '-b:a', '192k',
                '-pix_fmt', 'yuv420p',
                '-shortest',
                '-preset', 'ultrafast',
                '-movflags', '+faststart',  # Better compatibility
                segment_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"FFmpeg stderr: {result.stderr}")
                raise subprocess.CalledProcessError(result.returncode, cmd)
            
            video_segments.append(segment_path)
            
            duration = get_audio_duration(audio_path)
            print(f"  ✓ Clip {i+1} ready ({duration:.2f}s)")
        
        # Create concat file with absolute paths
        with open(concat_file, 'w') as f:
            for segment in video_segments:
                # Use absolute path to avoid issues
                abs_path = os.path.abspath(segment)
                f.write(f"file '{abs_path}'\n")
        
        # Concatenate all segments - re-encode for compatibility
        print("  ⏳ Concatenating clips...")
        cmd = [
            'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
            '-i', os.path.abspath(concat_file),
            '-c:v', 'libx264',  # Re-encode video
            '-c:a', 'aac',       # Re-encode audio
            '-preset', 'ultrafast',
            '-movflags', '+faststart',
            os.path.abspath(output_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"FFmpeg stderr: {result.stderr}")
            raise subprocess.CalledProcessError(result.returncode, cmd)
        
        print(f"✅ Video created successfully: {output_path}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ FFmpeg error: {e}")
        print("\nTroubleshooting:")
        print("1. Check FFmpeg is installed: ffmpeg -version")
        print("2. If installed, there may be codec issues with the segments")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error creating video: {e}")
        sys.exit(1)

def cleanup_temp_files(temp_dir):
    """Clean up temporary files"""
    print(f"🧹 Cleaning up...")
    try:
        import shutil
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        print("  ✓ Done")
    except Exception as e:
        print(f"  ⚠️  Warning: {e}")

async def main():
    """Main function"""
    import time
    start_time = time.time()
    
    print("=" * 60)
    print("📹 PDF to Video Converter (FAST MODE)")
    print("=" * 60)
    
    if not os.path.exists(PDF_FILE):
        print(f"❌ Error: {PDF_FILE} not found")
        sys.exit(1)
    
    try:
        # Step 1: Extract text
        text_by_page = await extract_text_from_pdf(PDF_FILE)
        print(f"✓ Extracted {len(text_by_page)} pages\n")
        
        # Step 2: Convert to images
        image_paths = convert_pdf_to_images(PDF_FILE, TEMP_DIR)
        
        # Step 3: Generate audio (PARALLEL)
        audio_paths = await create_audio_files_parallel(text_by_page, TEMP_DIR)
        print(f"✓ Generated {len(audio_paths)} audio files\n")
        
        # Step 4: Create video (FFmpeg)
        create_video_ffmpeg(image_paths, audio_paths, OUTPUT_VIDEO)
        
        # Step 5: Cleanup
        cleanup_temp_files(TEMP_DIR)
        
        elapsed = time.time() - start_time
        print("\n" + "=" * 60)
        print(f"🎉 SUCCESS! Video: {OUTPUT_VIDEO}")
        print(f"⏱️  Total time: {elapsed:.1f} seconds")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
        cleanup_temp_files(TEMP_DIR)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        cleanup_temp_files(TEMP_DIR)
        sys.exit(1)

if __name__ == "__main__":
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        sys.exit(1)
    
    asyncio.run(main())