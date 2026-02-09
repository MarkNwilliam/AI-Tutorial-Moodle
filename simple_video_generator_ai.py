#!/usr/bin/env python3
"""
AI-POWERED VIDEO GENERATOR - GEMINI 3 HACKATHON
Integrates Google Gemini 3 to generate presentation JSON from natural language prompts.
Then creates professional educational videos with 40+ scene types.
"""
import json
import os
import subprocess
import asyncio
import time
from pathlib import Path
from typing import List, Dict
import edge_tts
import fitz
# CRITICAL FIX: Load .env BEFORE anything else
from dotenv import load_dotenv
load_dotenv()

# Import the NEW Google GenAI package (not the deprecated google.generativeai)
from google import genai

# Import only the image conversion and video assembly functions
from parallel_pdf_converter import convert_pdf_to_images_optimized as convert_pdf_to_images
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel

# Import scene generators from the scenes package
from scenes import (
    generate_intro,
    generate_image_explainer,
    generate_bullets,
    generate_comparison,
    generate_formula,
    generate_flowchart,
    generate_math,
    generate_2level_mindmap,
    generate_chemistry_reaction,
    generate_circular_diagram,
    generate_code_annotation,
    generate_decision_tree,
    generate_data_flow,
    generate_consort_flowchart,
    generate_dfd_diagram,
    generate_directory_structure,
    generate_doa_diagram,
    generate_financial_markets,
    generate_tikz_flowchart,
    generate_protocol_flowchart,
    generate_full_mindmap,
    generate_selection_flowchart,
    generate_circular_diagram,
    generate_matrix_graph,
    generate_network_diagram,
    generate_navigation_diagram,
    generate_venn_diagram,
    generate_porter_model,
    generate_process_flow,
    generate_scenario_tree,
    generate_constellation,
    generate_priority_diagram,
    generate_horizontal_flow,
    generate_circular_smart,
    generate_abstraction_levels,
    generate_pera_diagram,
    generate_supply_chain_marketing,
    generate_system_combination,
    generate_bar_chart_horizontal,
    generate_image_under_text,
    generate_image_bullets,
    generate_dual_image_rows,
    generate_dual_image_cols,
    generate_labeled_diagram_ai,
    generate_process_gallery
)

# Import image fetching logic
from image_scenes_v2 import get_wikimedia_images_parallel

# ========== CONFIGURATION ========== 
TEMP_DIR = "temp_video_assets"
VOICE = "en-US-GuyNeural"
OUTPUT_DIR = Path.cwd()

# Configure Gemini 3 API - AFTER load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    # Initialize the new Gen AI Client with proper import
    client = genai.Client(api_key=GEMINI_API_KEY)
    print(f"✓ Gemini 3 API configured (Key: {GEMINI_API_KEY[:20]}...)")
else:
    client = None
    print("⚠️  Warning: GEMINI_API_KEY not set. AI generation will be unavailable.")

# ========== GEMINI 3 AI INTEGRATION ========== 

SCENE_TYPES_GUIDE = """
Available Scene Types:
- intro: Title slide with subtitle and description
- bullet: Bullet point list
- comparison: Side-by-side table comparison
- formula: Mathematical formula explanation
- flowchart: Simple process flowchart
- math: Mathematical problem solving
- mindmap_2level: Two-level mind map
- chemistry_reaction: Chemical reaction diagram
- circular: Circular process diagram
- code_annotation: Annotated code snippets
- decision_tree: Decision making tree
- data_flow: Data flow diagram
- consort_flowchart: Clinical trial flowchart
- dfd_diagram: Data flow diagram (advanced)
- directory_structure: File system tree
- doa_diagram: DOA diagram
- financial_markets: Financial market visualization
- tikz_flowchart: Advanced TikZ flowchart
- protocol_flowchart: Protocol/algorithm flowchart
- full_mindmap: Complex multi-level mindmap
- selection_flowchart: Selection process flow
- matrix_graph: Matrix/grid visualization
- network_diagram: Network topology
- navigation_diagram: Navigation structure
- venn_diagram: Venn diagram (2-3 sets)
- porter_model: Porter's Five Forces
- process_flow: Process flow diagram
- scenario_tree: Decision scenario tree
- constellation: Constellation/network graph
- priority_diagram: Priority matrix
- horizontal_flow: Horizontal process flow
- circular_smart: Smart circular diagram
- abstraction_levels: Layered abstraction
- pera_diagram: PERA model
- supply_chain_marketing: Supply chain visualization
- system_combination: System combination diagram
- bar_chart_horizontal: Horizontal bar chart
"""

JSON_STRUCTURE_TEMPLATE = """
{
  "title": "Presentation Title",
  "author": "Author Name",
  "date": "\\\\today",
  "title_voiceover": "Opening narration for title slide",
  "slides": [
    {
      "title": "Slide Title",
      "scene": "scene_type",
      "voiceover": "What to say during this slide (natural, conversational)",
      "content": {
        // Scene-specific content structure
      }
    }
  ]
}
"""

def generate_json_with_gemini(prompt: str, model_name: str = "gemini-3-flash-preview") -> Dict:
    """
    Use Gemini 3 to generate presentation JSON from a natural language prompt.
    
    Args:
        prompt: User's description of desired video
        model_name: Gemini model to use (default: gemini-2.0-flash-exp for latest Gemini)
    
    Returns:
        Dictionary containing the generated presentation structure
    """
    if not client:
        raise ValueError("GEMINI_API_KEY environment variable not set. Check your .env file.")
    
    print(f"\n🤖 Generating presentation with Gemini ({model_name})...")
    
    # Construct the system prompt
    system_prompt = f"""
You are an expert educational content designer and a helpful tutor, specializing in creating engaging and informative video tutorials. Your goal is to make complex topics easy to understand.

Your task is to convert user requests into structured JSON for an automated video generation system, focusing on creating comprehensive tutorials.

{SCENE_TYPES_GUIDE}

**CRITICAL JSON STRUCTURE:**
{JSON_STRUCTURE_TEMPLATE}

**IMPORTANT RULES:**
1. Return ONLY valid JSON - no markdown, no code blocks, no explanations.
2. Use appropriate scene types for the content, ensuring a good flow for a tutorial.
3. Write natural, conversational, and detailed voiceovers (as if a friendly and knowledgeable tutor is speaking). The voiceover content MUST be significantly more detailed and expansive than the visual content presented on the slide or page.
4. For image scenes (image_under_text, image_bullets, dual_image_*, labeled_diagram, process_gallery):
   - Use "image_keyword" or "image_keyword1", "image_keyword2", etc.
   - Keywords should be 2-4 words describing what image to fetch (e.g., "solar system", "DNA helix", "photosynthesis diagram")
5. Each slide's voiceover should be detailed enough to provide a thorough explanation, often longer than 2-4 sentences (aim for 20-40 seconds of speech per slide).
6. Structure content logically: intro → main content with sub-sections → conclusion.
7. Use varied scene types to maintain visual interest and effectively convey information.
8. For technical content, use appropriate specialized scenes (formula, flowchart, chemistry_reaction, etc.), and break down complex concepts into digestible parts.
9. Incorporate analogies and real-world examples frequently to explain concepts, making them relatable and easier to grasp.
10. Think step-by-step and explain the 'why' behind concepts, not just the 'what'.

**CONTENT STRUCTURE EXAMPLES:**

intro scene:
{json.dumps({
    "title": "The Future of AI",
    "subtitle": "Unlocking New Possibilities",
    "description": "A comprehensive overview of artificial intelligence, its current applications, and future potential."
})}

bullet scene:
{json.dumps({
    "description": "Key takeaways from the report:",
    "items": [
        "Increased market share by 15%",
        "Launched new product line",
        "Expanded into international markets"
    ]
})}

comparison scene:
{json.dumps({
    "headers": ["Feature", "Product A", "Product B"],
    "rows": [
        ["Price", "$100", "$120"],
        ["Battery Life", "10 hours", "12 hours"],
        ["Weight", "1.5 kg", "1.2 kg"]
    ],
    "alignment": "lcr"
})}

formula scene:
{json.dumps({
    "formulas": [
        {
            "label": "Einstein's Mass-Energy Equivalence",
            "equation": "E = mc^2",
            "description": "This equation states that energy (E) and mass (m) are interchangeable, proportional to the speed of light (c) squared."
        },
        "\\\\int_{{a}}^{{b}} f(x) dx = F(b) - F(a)"
    ]
})}

labeled_diagram scene:
{json.dumps({
    "image_keyword": "human heart diagram",
    "labels": ["Aorta", "Left Ventricle", "Right Atrium", "Pulmonary Valve"]
})}

decision_tree scene:
{json.dumps({
    "config": {
        "node_distance": "2cm",
        "auto": True
    },
    "styles": {
        "start": {
            "shape": "rectangle",
            "draw": True,
            "fill": "green!20",
            "text_width": "3cm",
            "text_centered": True,
            "rounded_corners": True
        }
    },
    "nodes": [
        {
            "id": "start_node",
            "type": "start",
            "text": "Start Process"
        }
    ],
    "edges": [
        {
            "from": "start_node",
            "to": "decision1"
        }
    ]
})}

flowchart scene:
{json.dumps({
    "nodes": [
        {"type": "box", "label": "Start", "position": ""},
        {"type": "decision", "label": "Is condition met?", "position": "below of=n0"},
        {"type": "box", "label": "Action A", "position": "left of=n1"},
        {"type": "box", "label": "Action B", "position": "right of=n1"}
    ],
    "arrows": [
        {"from": 0, "to": 1},
        {"from": 1, "to": 2, "label": "Yes"},
        {"from": 1, "to": 3, "label": "No"}
    ]
})}

chemistry_reaction scene:
{json.dumps({
    "reactions": [
        {
            "equation": "\\\\ce{{2Na(s) + Cl2(g) -> 2NaCl(s)}}",
            "arrows": [
                {"style": "oxidation", "from": "Na", "to": "Na", "label": "Oxidation", "position": "above"},
                {"style": "reduction", "from": "Cl2", "to": "Cl2", "label": "Reduction", "position": "below"}
            ]
        }
    ]
})}

bar_chart_horizontal scene:
{json.dumps({
    "title": "Quarterly Sales Performance",
    "categories": ["Q1", "Q2", "Q3", "Q4"],
    "series": [
        {"name": "Product A", "values": [150, 200, 180, 250]},
        {"name": "Product B", "values": [100, 120, 140, 160]}
    ]
})}

image_bullets scene:
{json.dumps({
    "bullets": [
        "First key point with an image",
        "Second key point for illustration",
        "Third important detail"
    ],
    "image_keyword": "Eiffel Tower",
    "image_side": "right"
})}

circular scene:
{json.dumps({
    "labels": ["Concept A", "Concept B", "Concept C", "Concept D"]
})}

mindmap_2level scene:
{json.dumps({
    "root": "Central Idea",
    "child": "Main Branch",
    "grandchildren": ["Sub-idea 1", "Sub-idea 2", "Sub-idea 3"]
})}

horizontal_flow scene:
{json.dumps({
    "steps": ["Step One", "Step Two", "Step Three", "Step Four"]
})}

process_flow scene:
{json.dumps({
    "nodes": ["Start", "Process Data", "Analyze Results", "End"],
    "labels": ["Input", "Transformation", "Output"]
})}

circular_smart scene:
{json.dumps({
    "steps": ["Phase 1: Plan", "Phase 2: Execute", "Phase 3: Review", "Phase 4: Adapt"]
})}

venn_diagram scene:
{json.dumps({
    "center": "Overlap Area",
    "circles": ["Set X", "Set Y", "Set Z"]
})}

porter_model scene:
{json.dumps({
    "forces": {
        "rivalry": {"title": "Industry Rivalry", "comments": ["High competition"]},
        "substitutes": {"title": "Threat of Substitutes", "comments": ["New technologies"]},
        "suppliers": {"title": "Supplier Power", "comments": ["Few suppliers"]},
        "buyers": {"title": "Buyer Power", "comments": ["Price sensitive customers"]},
        "entrants": {"title": "Threat of New Entrants", "comments": ["Low barriers to entry"]}
    }
})}

matrix_graph scene:
{json.dumps({
    "matrix": [
        ["A", "B", "C"],
        ["D", "E", "F"],
        ["G", "H", "I"]
    ],
    "edges": [
        {"from": [1, 1], "to": [2, 2]},
        {"from": [1, 2], "to": [2, 1]},
        {"from": [2, 2], "to": [3, 3]}
    ]
})}

network_diagram scene:
{json.dumps({
    "nodes": ["Server 1", "Database", "User App", "API Gateway"],
    "edges": ["Traffic A", "Query B", "Response C", "Auth D", "Log E"]
})}
process_gallery scene:
{json.dumps({
    "image_keyword1": "search term for image 1",
    "caption1": "Description for the first image",
    "image_keyword2": "search term for image 2",
    "caption2": "Description for the second image",
    "image_keyword3": "search term for image 3", 
    "caption3": "Description for the third image",
    "image_keyword4": "search term for image 4",
    "caption4": "Description for the fourth image"
})}
"""
    
    try:
        # Combine system prompt and user prompt for the new API
        contents_prompt = f"{system_prompt}\n\nUser Request: {prompt}"
        
        # Use the NEW Gemini API with updated syntax
        response = client.models.generate_content(
            model=model_name,
            contents=contents_prompt,
            config=genai.types.GenerateContentConfig(
                temperature=0.7,
                top_p=0.9,
                top_k=40,
                max_output_tokens=8000,
            )
        )
        
        # Extract and parse JSON
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            response_text = "\n".join(lines[1:-1])
        if response_text.startswith("json"):
            response_text = response_text[4:].strip()
        
        # Parse JSON
        presentation_data = json.loads(response_text)
        
        print("✓ AI generation successful!")
        print(f"  - Title: {presentation_data.get('title', 'N/A')}")
        print(f"  - Slides: {len(presentation_data.get('slides', []))}")
        
        return presentation_data
        
    except json.JSONDecodeError as e:
        print(f"❌ Failed to parse AI response as JSON: {e}")
        print(f"\nResponse text:\n{response_text[:500]}...")
        raise
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        raise

# ========== LATEX GENERATION ========== 

def generate_latex(data: Dict) -> str:
    """Generate complete LaTeX document from JSON data."""
    latex = [
        r"\documentclass[11pt,aspectratio=169]{beamer}",  # FIXED: single backslash
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath, amssymb, bm}",
        r"\usepackage{times}",
        r"\usepackage{pgfplots}",
        r"\pgfplotsset{compat=1.18}",
        r"\newcommand{\mx}[1]{\mathbf{\bm{#1}}}",
        r"\newcommand{\vc}[1]{\mathbf{\bm{#1}}}",
        r"\usepackage{graphicx}",
        r"\usepackage{listings}",
        r"\usepackage{xcolor}",
        r"\usepackage{booktabs}",
        r"\usepackage{tikz}",
        r"\usepackage{caption}",
        r"\usepackage{array}",
        r"\usepackage{adjustbox}",
        r"\usepackage{smartdiagram}",
        r"\usepackage{tikz-cd}",
        r"\usepackage[version=3,arrows=pgf]{mhchem}",
        r"\usepackage{inconsolata}",
        r"\usetikzlibrary{shapes, arrows, positioning, calc, shadows, shadows.blur, trees, mindmap, matrix, automata, quotes, chains, decorations.pathmorphing, decorations.pathreplacing, backgrounds, fit, shapes.symbols, shapes.multipart, arrows.meta, graphs, patterns}",
        r"\pgfdeclarelayer{background}",
        r"\pgfdeclarelayer{foreground}",
        r"\pgfsetlayers{background,main,foreground}",
        "",
        r"% Custom PGF Shape: Datastore for DFD",
        r"\makeatletter",
        r"\pgfdeclareshape{datastore}{",
        r"  \inheritsavedanchors[from=rectangle]",
        r"  \inheritanchorborder[from=rectangle]",
        r"  \inheritanchor[from=rectangle]{center}",
        r"  \inheritanchor[from=rectangle]{base}",
        r"  \inheritanchor[from=rectangle]{north}",
        r"  \inheritanchor[from=rectangle]{north east}",
        r"  \inheritanchor[from=rectangle]{east}",
        r"  \inheritanchor[from=rectangle]{south east}",
        r"  \inheritanchor[from=rectangle]{south}",
        r"  \inheritanchor[from=rectangle]{south west}",
        r"  \inheritanchor[from=rectangle]{west}",
        r"  \inheritanchor[from=rectangle]{north west}",
        r"  \backgroundpath{",
        r"    \southwest \pgf@xa=\pgf@x \pgf@ya=\pgf@y",
        r"    \northeast \pgf@xb=\pgf@x \pgf@yb=\pgf@y",
        r"    \pgfpathmoveto{\pgfpoint{\pgf@xa}{\pgf@ya}}",
        r"    \pgfpathlineto{\pgfpoint{\pgf@xb}{\pgf@ya}}",
        r"    \pgfpathmoveto{\pgfpoint{\pgf@xa}{\pgf@yb}}",
        r"    \pgfpathlineto{\pgfpoint{\pgf@xb}{\pgf@yb}}",
        r"  }",
        r"}",
        r"\makeatother",
        "",
        r"% Chemistry definitions",
        r"\newcommand*\ncoord[2][0,0]{%",
        r"    \tikz[remember picture,overlay]{\path (#1) coordinate (#2);}%",
        r"}",
        r"\newcommand*\ccoord[1]{\ncoord[0.5em,0.9em]{#1}}%",
        r"\newcommand*\bcoord[1]{\ncoord[0.4em,-0.3em]{#1}}%",
        r"\newcommand*\dcoord[1]{\ncoord[0.9em,1.5em]{#1}}%",
        r"\newcommand*\ecoord[1]{\ncoord[0.9em,-0.3em]{#1}}%",
        r"\tikzset{",
        r"    oxidation/.style={thick,red!80!black},",
        r"    reduction/.style={thick,blue!80!black},",
        r"}",
        "",
        r"% Theme and colors",
        r"\usetheme{Madrid}",
        r"\usecolortheme{dolphin}",
        r"\definecolor{primary}{RGB}{41, 128, 185}",
        r"\definecolor{accent}{RGB}{231, 76, 60}",
        r"\definecolor{lightgray}{RGB}{245, 245, 245}",
        "",
        f"\\title{{{data.get('title', 'Presentation')}}}",  # Regular f-string needs double backslash
        f"\\author{{{data.get('author', '')}}}",
        f"\\date{{{data.get('date', r'\\today')}}}",  # Keep double for \today
        "",
        r"\begin{document}",
        "",
        r"\begin{frame}",
        r"\titlepage",
        r"\end{frame}",
        ""
    ]
    
    # Process each slide
    for slide in data.get("slides", []):
        latex.extend(generate_slide(slide))
    
    latex.append(r"\end{document}")
    return "\n".join(latex)

def generate_slide(slide: Dict) -> List[str]:
    """Generate LaTeX for a single slide based on scene type."""
    scene_type = slide.get("scene", "bullet")
    content = []
    
    content.append(r"\begin{frame}[fragile]")
    content.append(f"\\frametitle{{{slide.get('title', '')}}}")
    
    # Route to appropriate scene generator
    scene_map = {
        "intro": generate_intro,
        "image_explainer": generate_image_explainer,
        "bullet": generate_bullets,
        "comparison": generate_comparison,
        "formula": generate_formula,
        "flowchart": generate_flowchart,
        "math": generate_math,
        "mindmap_2level": generate_2level_mindmap,
        "chemistry_reaction": generate_chemistry_reaction,
        "circular": generate_circular_diagram,
        "code_annotation": generate_code_annotation,
        "decision_tree": generate_decision_tree,
        "data_flow": generate_data_flow,
        "consort_flowchart": generate_consort_flowchart,
        "dfd_diagram": generate_dfd_diagram,
        "directory_structure": generate_directory_structure,
        "doa_diagram": generate_doa_diagram,
        "financial_markets": generate_financial_markets,
        "tikz_flowchart": generate_tikz_flowchart,
        "protocol_flowchart": generate_protocol_flowchart,
        "full_mindmap": generate_full_mindmap,
        "selection_flowchart": generate_selection_flowchart,
        "matrix_graph": generate_matrix_graph,
        "network_diagram": generate_network_diagram,
        "navigation_diagram": generate_navigation_diagram,
        "venn_diagram": generate_venn_diagram,
        "porter_model": generate_porter_model,
        "process_flow": generate_process_flow,
        "scenario_tree": generate_scenario_tree,
        "constellation": generate_constellation,
        "priority_diagram": generate_priority_diagram,
        "horizontal_flow": generate_horizontal_flow,
        "circular_smart": generate_circular_smart,
        "abstraction_levels": generate_abstraction_levels,
        "pera_diagram": generate_pera_diagram,
        "supply_chain_marketing": generate_supply_chain_marketing,
        "system_combination": generate_system_combination,
        "bar_chart_horizontal": generate_bar_chart_horizontal,
        "image_under_text": generate_image_under_text,
        "image_bullets": generate_image_bullets,
        "dual_image_rows": generate_dual_image_rows,
        "dual_image_cols": generate_dual_image_cols,
        "labeled_diagram": generate_labeled_diagram_ai,
        "process_gallery": generate_process_gallery,
    }
    
    try:
        generator = scene_map.get(scene_type, generate_bullets)
        print(f"DEBUG: Processing scene '{scene_type}' with generator {generator.__name__ if hasattr(generator, '__name__') else generator}")
        slide_content = generator(slide)
        content.extend(slide_content)
    except Exception as e:
        print(f"❌ ERROR in scene '{scene_type}': {e}")
        # Fallback to simple content
        content.append(r"\begin{center}")
        content.append(f"\\Large{{{slide.get('title', 'Error')}}}")
        content.append(r"\end{center}")
    
    content.append(r"\end{frame}")
    content.append("")
    
    return content
# ========== PDF COMPILATION ========== 

def compile_latex_to_pdf(latex_content: str, output_name: str = "presentation") -> str:
    """Compile LaTeX to PDF."""
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(exist_ok=True)
    
    tex_file = temp_dir / f"{output_name}.tex"
    pdf_file = temp_dir / f"{output_name}.pdf"  # <-- FIXED: output_name not output_file_name
    
    # Write LaTeX file
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(latex_content)
    print(f"✓ Created: {tex_file}")
    
    # DEBUG: Save LaTeX for inspection
    debug_file = temp_dir / "debug_latex.tex"
    with open(debug_file, 'w', encoding='utf-8') as f:
        f.write(latex_content)
    print(f"✓ DEBUG: Full LaTeX saved to {debug_file}")
    
    # Compile to PDF
    print(f"📝 Compiling PDF...")
    for i in range(2):  # Run twice for references
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-output-directory", str(temp_dir), str(tex_file)],
            capture_output=True,
            text=True
        )
        
        # SHOW ERRORS
        if result.stderr:
            print(f"❌ LaTeX stderr:\n{result.stderr}")
        
        if "error" in result.stdout.lower():
            print(f"❌ LaTeX errors found in stdout:")
            # Extract error lines
            lines = result.stdout.split('\n')
            for idx, line in enumerate(lines):
                if "error" in line.lower():
                    print(f"  Line {idx}: {line}")
                    # Show context
                    for j in range(max(0, idx-2), min(len(lines), idx+3)):
                        print(f"    {j}: {lines[j]}")
        
        if result.returncode != 0 and i == 1:
            print(f"⚠️  LaTeX compilation had errors")
            
            # Read and show the log file
            log_file = temp_dir / f"{output_name}.log"
            if log_file.exists():
                print(f"📄 Last 30 lines of {log_file}:")
                with open(log_file, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-30:]:
                        if "error" in line.lower() or "!" in line:
                            print(f"  {line.strip()}")
            
            if not pdf_file.exists():
                print("❌ PDF not created")
                return None
    
    if pdf_file.exists():
        print(f"✓ PDF created: {pdf_file}")
        # Clean up auxiliary files
        for ext in ['.aux', '.log', '.nav', '.out', '.snm', '.toc', '.vrb']:
            aux_file = temp_dir / f"{output_name}{ext}"
            if aux_file.exists():
                aux_file.unlink()
        return str(pdf_file)
    
    return None



# ========== AUDIO GENERATION ========== 

async def generate_audio(voiceovers: List[str]) -> List[str]:
    """Generate audio files for all voiceovers in parallel."""
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(exist_ok=True)
    
    print(f"\n🎤 Generating {len(voiceovers)} audio files...")
    
    tasks = [
        generate_single_audio(text, i, temp_dir)
        for i, text in enumerate(voiceovers, 1)
    ]
    
    audio_paths = await asyncio.gather(*tasks)
    print(f"✓ All audio files generated\n")
    
    return audio_paths

async def generate_single_audio(text: str, slide_num: int, temp_dir: Path) -> str:
    """Generate a single audio file."""
    output_path = temp_dir / f"audio_{slide_num}.mp3"
    
    if not text or text.strip() == "":
        # Create silent audio
        cmd = [
            'ffmpeg', '-y', '-loglevel', 'error',
            '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
            '-t', '2', '-c:a', 'libmp3lame', '-b:a', '128k', str(output_path)
        ]
        process = await asyncio.create_subprocess_exec(*cmd)
        await process.communicate()
        print(f"  ✓ Slide {slide_num}: Silent audio")
    else:
        # Generate TTS
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save(str(output_path))
            print(f"  ✓ Slide {slide_num}: TTS generated ({len(text)} chars)")
        except Exception as e:
            print(f"  ⚠️  Slide {slide_num}: TTS failed, using silent audio")
            # Fallback to silent
            cmd = [
                'ffmpeg', '-y', '-loglevel', 'error',
                '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                '-t', '2', '-c:a', 'libmp3lame', '-b:a', '128k', str(output_path)
            ]
            process = await asyncio.create_subprocess_exec(*cmd)
            await process.communicate()
    
    return str(output_path)

# ========== MAIN FUNCTION ========== 

async def generate_video_from_json(json_file: str, output_video: str = "output.mp4"):
    """Main function to generate video from JSON."""
    start_time = time.time()
    step_times = {}
    
    print(f"\n{'='*70}")
    print(f"AI-POWERED VIDEO GENERATOR - GEMINI 3 HACKATHON")
    print(f"{'='*70}\n")
    
    # 1. Load JSON
    step_start = time.time()
    print("1️⃣  Loading JSON...")
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"  ✓ Loaded: {json_file}")
    except Exception as e:
        print(f"❌ Failed to load JSON: {e}")
        return
    step_times['1. Load JSON'] = time.time() - step_start
    
    # 1.5 Pre-download images if keyword exists
    step_start = time.time()
    print("\n1.5️⃣  Processing automated images...")
    keywords = set()
    image_scenes = [
        "image_under_text", "image_bullets", "dual_image_rows",
        "dual_image_cols", "image_explainer", "labeled_diagram",
        "process_gallery"
    ]
    
    for slide in data.get("slides", []):
        if slide.get("scene") in image_scenes:
            content = slide.get("content", {})
            kw = content.get("image_keyword")
            if kw:
                keywords.add(kw)
            for i in range(1, 5):
                kw_i = content.get(f"image_keyword{i}")
                if kw_i:
                    keywords.add(kw_i)
    
    if keywords:
        image_map = get_wikimedia_images_parallel(list(keywords))
        for slide in data.get("slides", []):
            if slide.get("scene") in image_scenes:
                content = slide.get("content", {})
                kw = content.get("image_keyword")
                if kw and image_map.get(kw):
                    content["image"] = image_map[kw]
                for i in range(1, 5):
                    kw_i = content.get(f"image_keyword{i}")
                    if kw_i and image_map.get(kw_i):
                        content[f"image{i}"] = image_map[kw_i]
    else:
        print("  ℹ️  No automated images requested")
    
    step_times['1.5 Download Images'] = time.time() - step_start
    
    # 2. Generate LaTeX
    step_start = time.time()
    print("\n2️⃣  Generating LaTeX...")
    try:
        latex_content = generate_latex(data)
    except Exception as e:
        print(f"❌ Failed to generate LaTeX: {e}")
        return
    step_times['2. Generate LaTeX'] = time.time() - step_start
    
    # 3. Compile to PDF
    step_start = time.time()
    print("\n3️⃣  Compiling PDF...")
    pdf_path = compile_latex_to_pdf(latex_content, "presentation")
    if not pdf_path:
        print("❌ Failed to create PDF")
        return
    step_times['3. Compile PDF'] = time.time() - step_start
    
    # 4. Convert PDF to images
    step_start = time.time()
    print("\n4️⃣  Converting PDF to images...")
    try:
        images = convert_pdf_to_images(pdf_path, TEMP_DIR)
        print(f"  ✓ Created {len(images)} images")
    except Exception as e:
        print(f"❌ Failed to convert PDF to images: {e}")
        return
    
    if not images or len(images) == 0:
        print("❌ No images were created")
        return
    
    step_times['4. PDF to Images'] = time.time() - step_start
    
    # 5. Extract voiceovers
    step_start = time.time()
    voiceovers = []
    title_voiceover = data.get("title_voiceover", "") or data.get("title", "")
    voiceovers.append(title_voiceover)
    
    for slide in data.get("slides", []):
        voiceover = slide.get("voiceover", "")
        if not voiceover:
            voiceover = slide.get("title", "")
        voiceovers.append(voiceover)
    
    print(f"\n  ℹ️  Total scenes: {len(images)}")
    print(f"  ℹ️  Total voiceovers: {len(voiceovers)}")
    
    # Align voiceovers with images
    if len(voiceovers) < len(images):
        voiceovers.extend([""] * (len(images) - len(voiceovers)))
    elif len(voiceovers) > len(images):
        voiceovers = voiceovers[:len(images)]
    
    step_times['5. Extract Voiceovers'] = time.time() - step_start
    
    # 6. Generate audio
    step_start = time.time()
    print("\n5️⃣  Generating audio...")
    try:
        audio_paths = await generate_audio(voiceovers)
    except Exception as e:
        print(f"❌ Failed to generate audio: {e}")
        return
    step_times['6. Generate Audio'] = time.time() - step_start
    
    # 7. Create video
    step_start = time.time()
    print("\n6️⃣  Assembling video...")
    try:
        await create_video_with_custom_voiceovers_parallel(
            images,
            audio_paths,
            output_video,
            TEMP_DIR
        )
    except Exception as e:
        print(f"❌ Failed to assemble video: {e}")
        return
    step_times['7. Assemble Video'] = time.time() - step_start
    
    # 8. Cleanup
    step_start = time.time()
    print("\n7️⃣  Cleaning up...")
    temp_dir = Path(TEMP_DIR)
    try:
        for file in temp_dir.glob("*"):
            if file.is_file():
                file.unlink()
        print("  ✓ Cleanup complete")
    except Exception as e:
        print(f"  ⚠️  Cleanup warning: {e}")
    step_times['8. Cleanup'] = time.time() - step_start
    
    # Final timing report
    total_time = time.time() - start_time
    
    print(f"\n{'='*70}")
    print(f"✅ Video generated: {output_video}")
    print(f"\n📊 TIMING BREAKDOWN:")
    print(f"{'='*70}")
    
    for step, duration in step_times.items():
        percentage = (duration / total_time * 100) if total_time > 0 else 0
        print(f"  {step:.<30} {duration:>6.2f}s ({percentage:>5.1f}%)")
    
    print(f"{'='*70}")
    print(f"⏱️  TOTAL TIME: {total_time:.2f}s")
    print(f"{'='*70}\n")


async def generate_video_from_prompt(prompt: str, output_video: str = "output.mp4", save_json: bool = True):
    """Generate video directly from a natural language prompt using Gemini."""
    print(f"\n{'='*70}")
    print(f"AI-POWERED VIDEO GENERATOR - GEMINI 3 HACKATHON")
    print(f"{'='*70}\n")
    
    # 1. Generate JSON with Gemini
    try:
        data = generate_json_with_gemini(prompt)

        print("=== RAW JSON FROM GEMINI ===")
        print(json.dumps(data, indent=2))
        print("=== END RAW JSON ===\n")

    except Exception as e:
        print(f"❌ Failed to generate presentation: {e}")
        raise e
    
    # 2. Optionally save JSON
    if save_json:
        json_filename = output_video.replace('.mp4', '.json')
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f"✓ Saved JSON: {json_filename}\n")
    
    # 3. Create temporary JSON and generate video
    temp_json = Path(TEMP_DIR) / "temp_presentation.json"
    temp_json.parent.mkdir(exist_ok=True)
    
    with open(temp_json, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    
    await generate_video_from_json(str(temp_json), output_video)
    
    # Cleanup temp JSON
    if temp_json.exists():
        temp_json.unlink()

# ========== CLI INTERFACE ========== 

def print_usage():
    """Print usage instructions."""
    print("""
AI-Powered Video Generator - Gemini Hackathon
================================================

Usage:
  1. Generate from prompt (AI-powered with Gemini):
     python script.py --prompt "Create a video about photosynthesis"
  
  2. Generate from existing JSON:
     python script.py --json presentation.json

Options:
  --prompt TEXT      Natural language description of desired video
  --json FILE        Path to JSON file with presentation structure
  --output FILE      Output video filename (default: output.mp4)
  --save-json        Save generated JSON when using --prompt
  --model MODEL      Gemini model to use (default: gemini-2.0-flash-exp)

Environment Variables:
  GEMINI_API_KEY    Google Gemini API key (required for --prompt mode)

Examples:
  # AI-generated video about climate change
  python script.py --prompt "Make an educational video about climate change" --output climate.mp4
  
  # From existing JSON
  python script.py --json my_presentation.json --output my_video.mp4
    """)

# ========== MAIN ========== 

if __name__ == "__main__":
    import sys
    
    Path(TEMP_DIR).mkdir(exist_ok=True)
    
    args = sys.argv[1:]
    
    if not args or "--help" in args or "-h" in args:
        print_usage()
        sys.exit(0)
    
    # Parse options
    mode = None
    prompt_text = None
    json_file = None
    output_video = "output.mp4"
    save_json_flag = False
    model_name = "gemini-2.0-flash-exp"  # Updated to current model
    
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--prompt":
            mode = "prompt"
            prompt_text = args[i + 1]
            i += 2
        elif arg == "--json":
            mode = "json"
            json_file = args[i + 1]
            i += 2
        elif arg == "--output":
            output_video = args[i + 1]
            i += 2
        elif arg == "--save-json":
            save_json_flag = True
            i += 1
        elif arg == "--model":
            model_name = args[i + 1]
            i += 2
        else:
            print(f"Unknown argument: {arg}")
            print_usage()
            sys.exit(1)
    
    # Execute based on mode
    if mode == "prompt":
        if not prompt_text:
            print("❌ --prompt requires a text argument")
            sys.exit(1)
        asyncio.run(generate_video_from_prompt(prompt_text, output_video, save_json_flag))
    elif mode == "json":
        if not json_file:
            print("❌ --json requires a file path")
            sys.exit(1)
        asyncio.run(generate_video_from_json(json_file, output_video))
    else:
        print("❌ No mode specified. Use --prompt or --json")
        print_usage()
        sys.exit(1)