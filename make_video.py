import asyncio
import edge_tts
# NEW v2.0 IMPORTS
from moviepy import TextClip, CompositeVideoClip, ColorClip, AudioFileClip

TOPIC = "ICH Q1A: Stability Testing"
SCRIPT = "Stability testing of new drug substances is essential for regulatory compliance."

async def main():
    # Generate Voiceover
    communicate = edge_tts.Communicate(SCRIPT, "en-US-AndrewNeural")
    await communicate.save("audio.mp3")
    
    # Load Audio
    audio = AudioFileClip("audio.mp3")
    
    # Create Background
    # v2.0 uses 'color' instead of 'col'
    bg = ColorClip(size=(1280, 720), color=(20, 40, 80)).with_duration(audio.duration)
    
    # Text Overlay
    # v2.0 requires a path to a font file or it uses a default
    txt = TextClip(
        text=TOPIC, 
        font_size=70, 
        color='white', 
        method='caption',
        size=(1000, None)
    ).with_duration(audio.duration).with_position('center')
    
    # Combine and Write
    final_video = CompositeVideoClip([bg, txt]).with_audio(audio)
    final_video.write_videofile("dossier_test.mp4", fps=24)

if __name__ == "__main__":
    asyncio.run(main())