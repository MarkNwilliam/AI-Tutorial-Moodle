import asyncio
import edge_tts
import time
import os
import requests
from moviepy import TextClip, CompositeVideoClip, ColorClip, AudioFileClip, concatenate_videoclips, ImageClip, VideoFileClip
from concurrent.futures import ProcessPoolExecutor
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

# --- CONFIG ---
MAC_CODEC = "h264_videotoolbox"  # Hardware acceleration for Mac

# --- DATA ---
slides_content = [
    {"type": "text_only", "title": "Abstract", 
     "text": "This study analyzes the stability of mRNA vaccines under varying thermal conditions."},
    {"type": "image_and_text", "title": "mRNA Vaccine", 
     "text": "Modern mRNA vaccines use lipid nanoparticles to deliver genetic instructions to cells.",
     "image_keywords": "mRNA vaccine"},
    {"type": "bullet_points", "title": "Key Findings",
     "bullets": ["Temperature sensitivity varies by formulation", "Cold chain logistics are critical",
                 "Degradation rates accelerate above 8°C", "Protein structure remains stable at 4°C"]},
    {"type": "formula_and_symbols", "title": "Einstein's Equation",
     "text": "The mass-energy equivalence is fundamental to modern physics.",
     "formula": r"$E = mc^2$"},
    {"type": "comparison", "title": "Storage Temperature Comparison",
     "left_label": "Standard (4°C)", "left_text": "98% stability over 6 months\nOptimal for long-term storage",
     "right_label": "Room Temp (25°C)", "right_text": "15% degradation in 48 hours\nRequires immediate use"},
    {"type": "two_images", "title": "DNA vs RNA Structure",
     "left_image": "DNA structure", "right_image": "RNA structure",
     "caption": "Comparing the structural differences between DNA and RNA molecules"},
    {"type": "text_and_subtopic", "title": "Methodology", "subtopic": "High-Performance Liquid Chromatography",
     "text": "Researchers employed HPLC to measure degradation rates with precision measurements every 24 hours."},
    {"type": "text_only", "title": "Conclusion",
     "text": "Strict cold-chain logistics remain the primary requirement for maintaining vaccine efficacy."}
]

# --- UTILITIES ---

def get_audio_text(slide):
    """Extracts appropriate text for audio based on slide type."""
    if slide['type'] == 'bullet_points':
        return slide['title'] + ". " + ". ".join(slide['bullets'])
    elif slide['type'] == 'comparison':
        return f"{slide['title']}. {slide['left_label']}: {slide['left_text']}. {slide['right_label']}: {slide['right_text']}"
    elif slide['type'] == 'two_images':
        return slide['title'] + ". " + slide.get('caption', '')
    elif slide['type'] == 'text_and_subtopic':
        return slide['title'] + ". " + slide['subtopic'] + ". " + slide['text']
    else:
        return slide.get('text', slide['title'])

async def generate_audio(text, filename):
    """Generates audio for a single slide."""
    communicate = edge_tts.Communicate(text, "en-US-AndrewNeural")
    await communicate.save(filename)
    return filename

async def create_all_audio(slides):
    """Generates all audio files in parallel."""
    tasks = [generate_audio(get_audio_text(slide), f"audio_{i}.mp3") 
             for i, slide in enumerate(slides)]
    return await asyncio.gather(*tasks)

def search_wikipedia_image(keywords, filename):
    """Search Wikipedia for an image."""
    try:
        search_url = "https://en.wikipedia.org/w/api.php"
        headers = {'User-Agent': 'VideoGenerator/1.0'}
        search_params = {"action": "query", "format": "json", "list": "search",
                        "srsearch": keywords, "srlimit": 1, "origin": "*"}
        r = requests.get(search_url, params=search_params, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        
        if not data.get('query', {}).get('search'):
            return None
        
        page_title = data['query']['search'][0]['title']
        img_params = {"action": "query", "format": "json", "titles": page_title,
                     "prop": "pageimages", "piprop": "original", "origin": "*"}
        img_r = requests.get(search_url, params=img_params, headers=headers, timeout=15)
        img_r.raise_for_status()
        img_data = img_r.json()
        
        pages = img_data.get('query', {}).get('pages', {})
        page = list(pages.values())[0]
        
        if 'original' not in page:
            return None
        
        image_url = page['original']['source']
        img_response = requests.get(image_url, headers=headers, timeout=20)
        img_response.raise_for_status()
        
        with open(filename, 'wb') as f:
            f.write(img_response.content)
        return filename
    except:
        return None

def render_latex_formula(formula_latex, filename):
    """Renders a LaTeX formula to an image file."""
    fig = plt.figure(figsize=(12, 2), facecolor='none')
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis('off')
    ax.text(0.5, 0.5, formula_latex, fontsize=50, color='white',
            ha='center', va='center', usetex=False)
    fig.savefig(filename, transparent=True, bbox_inches='tight', dpi=150)
    plt.close(fig)
    return filename

# --- PARALLEL SCENE RENDERER ---

def render_single_scene(args):
    """Renders one scene completely - runs in separate process for parallel execution."""
    slide, audio_file, index = args
    
    audio = AudioFileClip(audio_file)
    duration = audio.duration
    bg = ColorClip(size=(1280, 720), color=(20, 30, 50)).with_duration(duration)
    clips = [bg]
    
    scene_type = slide['type']
    
    # TEXT ONLY
    if scene_type == 'text_only':
        title = TextClip(text=slide['title'], font_size=52, color='yellow',
                        method='label', size=(1100, 120)).with_duration(duration).with_position(('center', 100))
        body = TextClip(text=slide['text'], font_size=38, color='white',
                       method='label', size=(1000, 400)).with_duration(duration).with_position(('center', 280))
        clips.extend([title, body])
    
    # IMAGE AND TEXT
    elif scene_type == 'image_and_text':
        title = TextClip(text=slide['title'], font_size=42, color='yellow',
                        method='label', size=(550, 100)).with_duration(duration).with_position((50, 50))
        body = TextClip(text=slide['text'], font_size=30, color='white',
                       method='label', size=(550, 400)).with_duration(duration).with_position((50, 180))
        clips.extend([title, body])
        
        img_file = f"temp_img_{index}.jpg"
        if search_wikipedia_image(slide['image_keywords'], img_file):
            img = ImageClip(img_file).resized(height=500).with_duration(duration).with_position((680, 110))
            clips.append(img)
    
    # BULLET POINTS
    elif scene_type == 'bullet_points':
        title = TextClip(text=slide['title'], font_size=52, color='yellow',
                        method='label', size=(1100, 120)).with_duration(duration).with_position(('center', 80))
        clips.append(title)
        
        y_pos = 240
        for bullet in slide['bullets'][:5]:
            bullet_text = f"• {bullet}"
            bullet_clip = TextClip(text=bullet_text, font_size=32, color='white',
                                  method='label', size=(1000, None)).with_duration(duration).with_position((140, y_pos))
            clips.append(bullet_clip)
            y_pos += 90
    
    # FORMULA
    elif scene_type == 'formula_and_symbols':
        title = TextClip(text=slide['title'], font_size=52, color='yellow',
                        method='label', size=(1100, 120)).with_duration(duration).with_position(('center', 80))
        body = TextClip(text=slide['text'], font_size=36, color='white',
                       method='label', size=(1000, 200)).with_duration(duration).with_position(('center', 220))
        clips.extend([title, body])
        
        formula_file = f"temp_formula_{index}.png"
        render_latex_formula(slide['formula'], formula_file)
        formula = ImageClip(formula_file).with_duration(duration).with_position(('center', 450))
        clips.append(formula)
    
    # COMPARISON
    elif scene_type == 'comparison':
        title = TextClip(text=slide['title'], font_size=48, color='yellow',
                        method='label', size=(1100, 100)).with_duration(duration).with_position(('center', 50))
        left_label = TextClip(text=slide['left_label'], font_size=36, color='#4CAF50',
                             method='label').with_duration(duration).with_position((100, 180))
        left_text = TextClip(text=slide['left_text'], font_size=28, color='white',
                            method='label', size=(500, 300)).with_duration(duration).with_position((100, 250))
        right_label = TextClip(text=slide['right_label'], font_size=36, color='#FF5722',
                              method='label').with_duration(duration).with_position((680, 180))
        right_text = TextClip(text=slide['right_text'], font_size=28, color='white',
                             method='label', size=(500, 300)).with_duration(duration).with_position((680, 250))
        divider = ColorClip(size=(4, 500), color=(100, 100, 100)).with_duration(duration).with_position((638, 150))
        clips.extend([title, divider, left_label, left_text, right_label, right_text])
    
    # TWO IMAGES
    elif scene_type == 'two_images':
        title = TextClip(text=slide['title'], font_size=48, color='yellow',
                        method='label', size=(1100, 100)).with_duration(duration).with_position(('center', 40))
        clips.append(title)
        
        left_file = f"temp_left_{index}.jpg"
        if search_wikipedia_image(slide['left_image'], left_file):
            left_img = ImageClip(left_file).resized(width=550).with_duration(duration).with_position((50, 150))
            clips.append(left_img)
        
        right_file = f"temp_right_{index}.jpg"
        if search_wikipedia_image(slide['right_image'], right_file):
            right_img = ImageClip(right_file).resized(width=550).with_duration(duration).with_position((680, 150))
            clips.append(right_img)
        
        if 'caption' in slide:
            caption = TextClip(text=slide['caption'], font_size=26, color='lightgray',
                              method='label', size=(1100, None)).with_duration(duration).with_position(('center', 620))
            clips.append(caption)
    
    # TEXT AND SUBTOPIC
    elif scene_type == 'text_and_subtopic':
        title = TextClip(text=slide['title'], font_size=52, color='yellow',
                        method='label', size=(1100, 100)).with_duration(duration).with_position(('center', 80))
        subtopic = TextClip(text=slide['subtopic'], font_size=38, color='#64B5F6',
                           method='label', size=(1000, 100)).with_duration(duration).with_position(('center', 200))
        body = TextClip(text=slide['text'], font_size=32, color='white',
                       method='label', size=(1000, 300)).with_duration(duration).with_position(('center', 320))
        clips.extend([title, subtopic, body])
    
    # Render scene to individual video file
    final_clip = CompositeVideoClip(clips, size=(1280, 720)).with_audio(audio)
    output_file = f"scene_{index}.mp4"
    
    final_clip.write_videofile(
        output_file,
        fps=24,
        codec=MAC_CODEC,
        audio_codec="aac",
        logger=None,
        preset='ultrafast'
    )
    
    # Cleanup temp files
    for temp_file in [f"temp_img_{index}.jpg", f"temp_formula_{index}.png", 
                      f"temp_left_{index}.jpg", f"temp_right_{index}.jpg"]:
        if os.path.exists(temp_file):
            os.remove(temp_file)
    
    return output_file

# --- MAIN PIPELINE ---

async def run_pipeline():
    start = time.time()
    
    # Step 1: Generate ALL audio in parallel (async)
    print("🔊 Generating audio in parallel...")
    audio_start = time.time()
    audio_files = await create_all_audio(slides_content)
    print(f"   ✓ Audio: {time.time() - audio_start:.2f}s")
    
    # Step 2: Render ALL scenes in parallel (multiprocessing)
    print("🎬 Rendering scenes in PARALLEL (one per CPU core)...")
    render_start = time.time()
    
    render_args = [(slides_content[i], audio_files[i], i) for i in range(len(slides_content))]
    
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        scene_files = list(executor.map(render_single_scene, render_args))
    
    print(f"   ✓ Scenes rendered: {time.time() - render_start:.2f}s")
    
    # Step 3: Stitch scenes together (fast concatenation)
    print("🧵 Stitching scenes...")
    stitch_start = time.time()
    
    video_clips = [VideoFileClip(f) for f in scene_files]
    final = concatenate_videoclips(video_clips, method="compose")
    
    final.write_videofile(
        "research_summary.mp4",
        fps=24,
        codec=MAC_CODEC,
        audio_codec="aac",
        preset='ultrafast'
    )
    
    print(f"   ✓ Stitched: {time.time() - stitch_start:.2f}s")
    
    # Cleanup
    for f in audio_files + scene_files:
        if os.path.exists(f):
            os.remove(f)
    
    print(f"\n✅ TOTAL TIME: {time.time() - start:.2f}s")
    print(f"📹 Video: research_summary.mp4")

if __name__ == "__main__":
    asyncio.run(run_pipeline())