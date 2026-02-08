#!/usr/bin/env python3
"""
pdf_to_video.py - FIXED FOR MOVIEPY v2.x
Create video from PDF slides with Edge TTS
"""

import os
import json
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
import time

# ========== MOVIEPY v2.x IMPORTS ==========
try:
    from moviepy import VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips
    MOVIEPY_AVAILABLE = True
except ImportError as e:
    MOVIEPY_AVAILABLE = False
    print(f"❌ MoviePy import failed: {e}")
    print("Install: pip install moviepy")

# ========== EDGE TTS IMPORT ==========
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    print("⚠️  Edge TTS not installed. Install: pip install edge-tts")

# ========== CONFIG ==========
TEMP_DIR = "temp_video_files"
OUTPUT_DIR = "output"
SLIDE_DURATION = 3.0  # seconds per slide

class PDFToVideoConverter:
    """Convert PDF to video with voiceovers"""
    
    def __init__(self, pdf_path: str, json_path: str, output_path: str = None):
        self.pdf_path = pdf_path
        self.json_path = json_path
        self.output_path = output_path or os.path.join(OUTPUT_DIR, "presentation.mp4")
        
        # Create directories
        Path(TEMP_DIR).mkdir(exist_ok=True)
        Path(OUTPUT_DIR).mkdir(exist_ok=True)
        
        # Load JSON
        self.json_data = self.load_json()
        self.temp_files = []
    
    def load_json(self) -> Dict:
        """Load JSON configuration"""
        if not os.path.exists(self.json_path):
            print(f"❌ JSON not found: {self.json_path}")
            return {"sections": []}
        
        try:
            with open(self.json_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            print(f"❌ JSON error: {e}")
            return {"sections": []}
    
    def extract_slide_texts(self) -> List[str]:
        """Extract voiceover text for each slide"""
        texts = []
        
        # Title slide (index 0)
        texts.append("")
        
        # Outline slide (index 1)
        texts.append("")
        
        # Content slides
        for section in self.json_data.get("sections", []):
            for slide in section.get("slides", []):
                voiceover = slide.get("voiceover", "")
                texts.append(voiceover if voiceover else "")
        
        # Conclusion slides
        texts.append("")  # Summary
        texts.append("")  # Thank you
        
        return texts
    
    def pdf_to_images(self) -> List[str]:
        """Convert PDF to PNG images"""
        print(f"📄 Converting PDF to images...")
        
        images_dir = os.path.join(TEMP_DIR, "images")
        Path(images_dir).mkdir(exist_ok=True)
        
        # Use pdftoppm
        cmd = [
            "pdftoppm", "-png", "-r", "150",
            self.pdf_path, os.path.join(images_dir, "slide")
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ PDF to image failed: {result.stderr[:200]}")
            return self.fallback_pdf_to_images(images_dir)
        
        # Get images
        images = sorted([
            os.path.join(images_dir, f)
            for f in os.listdir(images_dir)
            if f.endswith('.png')
        ])
        
        print(f"✅ Created {len(images)} slide images")
        self.temp_files.extend(images)
        return images
    
    def fallback_pdf_to_images(self, output_dir: str) -> List[str]:
        """Fallback using pdf2image"""
        try:
            from pdf2image import convert_from_path
            
            print("⚠️  Using pdf2image fallback...")
            images = convert_from_path(
                self.pdf_path,
                dpi=150,
                output_folder=output_dir,
                fmt='png',
                output_file='slide'
            )
            
            image_files = sorted([
                os.path.join(output_dir, f)
                for f in os.listdir(output_dir)
                if f.endswith('.png')
            ])
            
            self.temp_files.extend(image_files)
            return image_files
            
        except ImportError:
            print("❌ Need pdftoppm or pdf2image")
            return []
    
    async def generate_audio(self, text: str, index: int) -> Optional[str]:
        """Generate audio for a slide"""
        if not text or not text.strip() or not EDGE_TTS_AVAILABLE:
            return None
        
        audio_dir = os.path.join(TEMP_DIR, "audio")
        Path(audio_dir).mkdir(exist_ok=True)
        
        audio_file = os.path.join(audio_dir, f"slide_{index:03d}.mp3")
        
        try:
            communicate = edge_tts.Communicate(text, "en-US-AndrewNeural")
            await communicate.save(audio_file)
            self.temp_files.append(audio_file)
            return audio_file
        except Exception as e:
            print(f"⚠️  Audio gen failed for slide {index}: {str(e)[:50]}")
            return None
    
    async def generate_all_audio(self, texts: List[str]) -> List[Optional[str]]:
        """Generate all audio files"""
        print("🔊 Generating voiceovers...")
        
        tasks = []
        for i, text in enumerate(texts):
            if text and text.strip():
                tasks.append(self.generate_audio(text, i))
        
        if tasks:
            audio_files = await asyncio.gather(*tasks)
        else:
            audio_files = []
        
        # Match audio files to slide positions
        result = [None] * len(texts)
        audio_idx = 0
        
        for i, text in enumerate(texts):
            if text and text.strip():
                if audio_idx < len(audio_files):
                    result[i] = audio_files[audio_idx]
                    audio_idx += 1
        
        print(f"✅ Generated {sum(1 for f in result if f)} voiceovers")
        return result
    
    def create_video(self, image_files: List[str], audio_files: List[Optional[str]]) -> bool:
        """Create final video from images and audio"""
        if not MOVIEPY_AVAILABLE:
            print("❌ MoviePy not available")
            return False
        
        print("🎬 Creating video...")
        
        try:
            clips = []
            
            for i, (img_path, audio_path) in enumerate(zip(image_files, audio_files)):
                if not os.path.exists(img_path):
                    continue
                
                # Determine duration
                if i == 0:  # Title
                    duration = 3.0
                elif i == 1:  # Outline
                    duration = 2.0
                elif audio_path and os.path.exists(audio_path):
                    # Use audio duration
                    try:
                        audio = AudioFileClip(audio_path)
                        duration = audio.duration
                        audio.close()
                    except:
                        duration = SLIDE_DURATION
                else:
                    duration = SLIDE_DURATION
                
                # Create image clip
                img_clip = ImageClip(img_path).with_duration(duration)
                
                # Add audio if available
                if audio_path and os.path.exists(audio_path):
                    try:
                        audio = AudioFileClip(audio_path)
                        img_clip = img_clip.with_audio(audio)
                    except:
                        pass
                
                clips.append(img_clip)
                print(f"  Slide {i+1}: {duration:.1f}s {'(with audio)' if audio_path else ''}")
            
            # Concatenate all clips
            if clips:
                final_video = concatenate_videoclips(clips, method="compose")
                
                # Write video file
                final_video.write_videofile(
                    self.output_path,
                    fps=24,
                    codec="libx264",
                    audio_codec="aac",
                    verbose=False,
                    logger=None
                )
                
                # Cleanup
                final_video.close()
                for clip in clips:
                    clip.close()
                
                print(f"✅ Video created: {self.output_path}")
                return True
            
        except Exception as e:
            print(f"❌ Video creation failed: {e}")
        
        return False
    
    def cleanup(self):
        """Clean temporary files"""
        for file_path in self.temp_files:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
        
        # Remove empty directories
        for dir_path in [TEMP_DIR, os.path.join(TEMP_DIR, "images"), os.path.join(TEMP_DIR, "audio")]:
            if os.path.exists(dir_path) and not os.listdir(dir_path):
                try:
                    os.rmdir(dir_path)
                except:
                    pass
    
    def convert(self) -> bool:
        """Main conversion pipeline"""
        start_time = time.time()
        
        print("=" * 50)
        print("🎬 PDF TO VIDEO CONVERSION")
        print("=" * 50)
        
        if not os.path.exists(self.pdf_path):
            print(f"❌ PDF not found: {self.pdf_path}")
            return False
        
        # 1. Convert PDF to images
        image_files = self.pdf_to_images()
        if not image_files:
            return False
        
        # 2. Get slide texts
        slide_texts = self.extract_slide_texts()
        
        # 3. Match counts
        if len(image_files) > len(slide_texts):
            slide_texts.extend([""] * (len(image_files) - len(slide_texts)))
        elif len(slide_texts) > len(image_files):
            slide_texts = slide_texts[:len(image_files)]
        
        # 4. Generate audio
        audio_files = asyncio.run(self.generate_all_audio(slide_texts))
        
        # 5. Create video
        success = self.create_video(image_files, audio_files)
        
        # 6. Cleanup
        self.cleanup()
        
        # 7. Summary
        elapsed = time.time() - start_time
        print("=" * 50)
        print(f"📊 Slides: {len(image_files)}")
        print(f"🔊 Voiceovers: {sum(1 for f in audio_files if f)}")
        print(f"⏱️  Time: {elapsed:.1f}s")
        print("=" * 50)
        
        return success

# ========== COMMAND LINE ==========
def main():
    """Command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert PDF to video')
    parser.add_argument('--pdf', required=True, help='Input PDF file')
    parser.add_argument('--json', required=True, help='JSON with slide texts')
    parser.add_argument('--output', help='Output video file')
    
    args = parser.parse_args()
    
    converter = PDFToVideoConverter(
        pdf_path=args.pdf,
        json_path=args.json,
        output_path=args.output
    )
    
    success = converter.convert()
    exit(0 if success else 1)

if __name__ == "__main__":
    main()