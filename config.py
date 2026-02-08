# config.py
"""Global configuration for the video pipeline"""

# ========== PROJECT SETTINGS ==========
PROJECT_NAME = "Tutorial Generator"

# ========== PATHS ==========
TEMP_DIR = "temp_files"          # Temporary files directory
OUTPUT_DIR = "output"            # Final output directory
AUDIO_CACHE_DIR = "audio_cache"  # Cache for generated audio

# ========== VIDEO SETTINGS ==========
VIDEO_SETTINGS = {
    "fps": 24,
    "codec": "libx264",
    "audio_codec": "aac",
    "resolution": (1280, 720),   # HD resolution
    "dpi": 150,                  # PDF to image quality
}

# ========== AUDIO SETTINGS ==========
AUDIO_SETTINGS = {
    "voice": "en-US-AndrewNeural",  # Edge TTS voice
    "speed": 1.0,                   # Playback speed
    "title_duration": 3.0,          # Title slide (seconds)
    "outline_duration": 2.0,        # Outline slide (seconds)
    "default_duration": 5.0,        # Default slide (seconds)
}

# ========== BEAMER SETTINGS ==========
BEAMER_SETTINGS = {
    "theme": "Madrid",
    "colortheme": "dolphin",
    "aspect_ratio": "169",         # 16:9 aspect ratio
    "font_size": "11pt",
}

# ========== SCENE TYPE MAPPING ==========
SCENE_TYPE_MAP = {
    "columns": "explainer",
    "table": "comparison",
    "definition": "explainer",
    "diagram": "explainer",
    "title": "intro",
    "text": "bullet"
}