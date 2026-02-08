# pdf_to_video.py - NEW FILE
"""Convert PDF to video with Edge TTS voiceovers"""

import os
import json
import asyncio
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Optional

# MoviePy for video creation
try:
    from moviepy import ImageClip, AudioFileClip, concatenate_videoclips
    MOVIEPY_AVAILABLE = True
except ImportError:
    print("⚠️  MoviePy not installed. Run: pip install moviepy")
    MOVIEPY_AVAILABLE = False

# Edge TTS for voice generation
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    print("⚠️  Edge TTS not installed. Run: pip install edge-tts")
    EDGE_TTS_AVAILABLE = False

# Import our config
try:
    from config import (
        TEMP_DIR, OUTPUT_DIR, AUDIO_CACHE_DIR,
        VIDEO_SETTINGS, AUDIO_SETTINGS
    )
except ImportError:
    # Fallback defaults
    TEMP_DIR = "temp_files"
    OUTPUT_DIR = "output"
    AUDIO_CACHE_DIR = "audio_cache"
    VIDEO_SETTINGS = {"fps": 24, "dpi": 150}
    AUDIO_SETTINGS = {"voice": "en-US-AndrewNeural"}


class PDFToVideoConverter:
    """Main class for converting PDF to video"""
    
    def __init__(self, pdf_path: str, json_path: str, output_path: str = None):
        self.pdf_path = pdf_path
        self.json_path = json_path
        self.output_path = output_path or os.path.join(OUTPUT_DIR, "presentation.mp4")
        
        # Create directories
        Path(TEMP_DIR).mkdir(exist_ok=True)
        Path(OUTPUT_DIR).mkdir(exist_ok=True)
        Path(AUDIO_CACHE_DIR).mkdir(exist_ok=True)
        
        # Load JSON data
        self.json_data = self.load_json_data()
        
        # Track files for cleanup
        self.temp_files = []
    
    def load_json_data(self) -> Dict:
        """Load JSON configuration file"""
        if not os.path.exists(self.json_path):
            print(f"❌ JSON file not found: {self.json_path}")
            return {"sections": []}
        
        try:
            with open(self.json_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON: {e}")
            return {"sections": []}
    
    def extract_slide_texts(self) -> List[str]:
        """Extract voiceover text for each slide from JSON"""
        slide_texts = []
        
        # Title slide (index 0)
        slide_texts.append("")
        
        # Outline slide (index 1)
        slide_texts.append("")
        
        # Content slides
        for section in self.json_data.get("sections", []):
            for slide in section.get("slides", []):
                voiceover = slide.get("voiceover", "")
                
                # Create voiceover from content if not provided
                if not voiceover:
                    voiceover = self.create_voiceover_from_slide(slide)
                
                slide_texts.append(voiceover)
        
        # Conclusion slides (summary + thank you)
        slide_texts.append("")  # Summary
        slide_texts.append("")  # Thank you
        
        return slide_texts
    
    def create_voiceover_from_slide(self, slide: Dict) -> str:
        """Create voiceover text from slide content"""
        title = slide.get("title", "")
        scene_type = slide.get("scene", slide.get("type", "text"))
        
        if scene_type == "bullet":
            items = slide.get("content", {}).get("items", [])
            if items:
                return f"{title}. " + ". ".join(items[:3])
            return title
        
        elif scene_type == "code":
            caption = slide.get("content", {}).get("caption", "")
            return f"{title}. {caption}" if caption else title
        
        elif scene_type == "comparison":
            left = slide.get("content", {}).get("left_label", "")
            right = slide.get("content", {}).get("right_label", "")
            return f"{title}. Comparing {left} and {right}"
        
        else:
            # Try to get any text content
            text = slide.get("content", {}).get("text", "")
            description = slide.get("content", {}).get("description", "")
            content = text or description or ""
            return f"{title}. {content}" if content else title
    
    def pdf_to_images(self) -> List[str]:
        """Convert PDF to PNG images"""
        print(f"📄 Converting PDF to images...")
        
        images_dir = os.path.join(TEMP_DIR, "images")
        Path(images_dir).mkdir(exist_ok=True)
        
        # Use pdftoppm
        cmd = [
            "pdftoppm", "-png", "-r", str(VIDEO_SETTINGS["dpi"]),
            self.pdf_path, os.path.join(images_dir, "slide")
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"⚠️  pdftoppm failed: {result.stderr[:200]}")
            return self.pdf_to_images_fallback(images_dir)
        
        # Get generated images
        image_files = sorted([
            os.path.join(images_dir, f) 
            for f in os.listdir(images_dir) 
            if f.endswith('.png')
        ])
        
        print(f"✅ Created {len(image_files)} slide images")
        self.temp_files.extend(image_files)
        return image_files
    
    def pdf_to_images_fallback(self, output_dir: str) -> List[str]:
        """Fallback PDF to image conversion"""
        try:
            from pdf2image import convert_from_path
            
            print("⚠️  Trying pdf2image fallback...")
            images = convert_from_path(
                self.pdf_path,
                dpi=VIDEO_SETTINGS["dpi"],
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
            print("❌ Need pdftoppm or pdf2image. Install:")
            print("  Ubuntu: sudo apt-get install poppler-utils")
            print("  macOS: brew install poppler")
            print("  Or: pip install pdf2image")
            return []
    
    async def generate_audio_async(self, text: str, index: int) -> Optional[str]:
        """Generate audio for a single slide"""
        if not text or not text.strip():
            return None
        
        # Cache audio files
        import hashlib
        text_hash = hashlib.md5(text.encode()).hexdigest()
        audio_file = os.path.join(AUDIO_CACHE_DIR, f"{text_hash}.mp3")
        
        # Return cached file if it exists
        if os.path.exists(audio_file):
            return audio_file
        
        # Generate new audio
        try:
            communicate = edge_tts.Communicate(text, AUDIO_SETTINGS["voice"])
            await communicate.save(audio_file)
            print(f"  ✓ Slide {index+1}: Audio generated")
            return audio_file
        except Exception as e:
            print(f"  ⚠️  Slide {index+1}: Audio failed - {str(e)[:50]}")
            return None
    
    async def generate_all_audio_async(self, texts: List[str]) -> List[Optional[str]]:
        """Generate all audio files in parallel"""
        print("🔊 Generating voiceovers...")
        
        tasks = []
        for i, text in enumerate(texts):
            if text and text.strip():
                tasks.append(self.generate_audio_async(text, i))
        
        # Run in parallel
        if tasks:
            audio_files = await asyncio.gather(*tasks)
        else:
            audio_files = []
        
        # Create list matching slide count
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
            print("❌ MoviePy required. Install: pip install moviepy")
            return False
        
        print("🎬 Creating video...")
        
        try:
            video_clips = []
            
            for i, (img_path, audio_path) in enumerate(zip(image_files, audio_files)):
                if not os.path.exists(img_path):
                    continue
                
                # Determine duration
                if i == 0:  # Title
                    duration = AUDIO_SETTINGS["title_duration"]
                elif i == 1:  # Outline
                    duration = AUDIO_SETTINGS["outline_duration"]
                elif audio_path and os.path.exists(audio_path):
                    # Get audio duration
                    try:
                        audio = AudioFileClip(audio_path)
                        duration = audio.duration
                        audio.close()
                    except:
                        duration = AUDIO_SETTINGS["default_duration"]
                else:
                    duration = AUDIO_SETTINGS["default_duration"]
                
                # Create clip
                img_clip = ImageClip(img_path).with_duration(duration)
                
                # Add audio if available
                if audio_path and os.path.exists(audio_path):
                    try:
                        audio = AudioFileClip(audio_path)
                        img_clip = img_clip.with_audio(audio)
                    except:
                        pass
                
                video_clips.append(img_clip)
            
            # Concatenate all clips
            if video_clips:
                final_video = concatenate_videoclips(video_clips, method="compose")
                
                # Write video file
                final_video.write_videofile(
                    self.output_path,
                    fps=VIDEO_SETTINGS["fps"],
                    codec=VIDEO_SETTINGS["codec"],
                    audio_codec=VIDEO_SETTINGS["audio_codec"],
                    verbose=False,
                    logger=None
                )
                
                final_video.close()
                
                # Close all clips
                for clip in video_clips:
                    if hasattr(clip, 'close'):
                        clip.close()
                
                print(f"✅ Video created: {self.output_path}")
                return True
            
        except Exception as e:
            print(f"❌ Video creation error: {e}")
        
        return False
    
    def cleanup(self):
        """Clean up temporary files"""
        for file_path in self.temp_files:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except:
                    pass
    
    def convert(self) -> bool:
        """Main conversion method - call this to run everything"""
        if not EDGE_TTS_AVAILABLE:
            print("❌ Edge TTS required. Install: pip install edge-tts")
            return False
        
        if not os.path.exists(self.pdf_path):
            print(f"❌ PDF file not found: {self.pdf_path}")
            return False
        
        start_time = time.time()
        
        try:
            # 1. Extract voiceover texts from JSON
            slide_texts = self.extract_slide_texts()
            
            # 2. Convert PDF to images
            image_files = self.pdf_to_images()
            if not image_files:
                return False
            
            # 3. Adjust text count to match images
            if len(image_files) > len(slide_texts):
                slide_texts.extend([""] * (len(image_files) - len(slide_texts)))
            elif len(slide_texts) > len(image_files):
                slide_texts = slide_texts[:len(image_files)]
            
            # 4. Generate audio files
            audio_files = asyncio.run(self.generate_all_audio_async(slide_texts))
            
            # 5. Create video
            success = self.create_video(image_files, audio_files)
            
            # 6. Cleanup
            self.cleanup()
            
            # Print summary
            elapsed = time.time() - start_time
            print("=" * 50)
            print(f"⏱️  Total time: {elapsed:.1f} seconds")
            print(f"📊 Slides: {len(image_files)}")
            print(f"🔊 Voiceovers: {sum(1 for f in audio_files if f)}")
            print("=" * 50)
            
            return success
            
        except Exception as e:
            print(f"❌ Conversion failed: {e}")
            return False


def main():
    """Command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert PDF to video with voiceovers')
    parser.add_argument('--pdf', required=True, help='Input PDF file')
    parser.add_argument('--json', required=True, help='JSON file with slide texts')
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