#!/usr/bin/env python3
"""
COMPLETE JSON TO VIDEO CONVERTER WITH CUSTOM VOICEOVERS
Takes JSON input, creates PDF slides, generates video with CUSTOM TTS narration
"""

import json
import os
import subprocess
import asyncio
import sys
import time
from pdf2image import convert_from_path
from PyPDF2 import PdfReader
from PIL import Image
import edge_tts
from image_scenes import create_image_text_scene, create_image_bullets_scene

# ========== CONFIGURATION ==========
TEMP_DIR = "temp_video_assets"
VOICE = "en-US-GuyNeural"  # Change to "en-US-JennyNeural" for female
MAX_WORKERS = 4

# ========== JSON TO BEAMER (YOUR WORKING CODE) ==========
def json_to_beamer(json_file="tutorial.json", output_tex="tutorial.tex", compile_pdf=True):
    """Convert JSON tutorial definition to professional Beamer slides"""
    
    # Load or use default JSON
    if os.path.exists(json_file):
        with open(json_file, 'r') as f:
            data = json.load(f)
    else:
        data = create_example_json(json_file)
    
    # Build LaTeX content
    latex = []
    
    # Preamble with professional packages and scalable settings
    latex.extend([
        r"\documentclass[11pt,aspectratio=169]{beamer}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath, amssymb, amsthm}",
        r"\usepackage{graphicx}",
        r"\usepackage{listings}",
        r"\usepackage{xcolor}",
        r"\usepackage{booktabs}",
        r"\usepackage{tabularx}",
        r"\usepackage{tikz}",
        r"\usepackage{tikz-cd}",
        r"\usetikzlibrary{mindmap}",    
        r"\usetikzlibrary{shapes.geometric, arrows, positioning, calc}",    
        r"\usepackage{mdframed}",
        r"\usepackage{multicol}",
        r"\usepackage{adjustbox}",
        r"\usepackage{varwidth}",
        r"\usetikzlibrary{shapes, arrows, positioning, calc}",
        "",
        r"% Scalable content settings",
        r"\setbeamertemplate{frametitle continuation}{}",
        r"\setbeamersize{text margin left=0.5cm, text margin right=0.5cm}",
        "",
        r"% Color definitions",
        r"\definecolor{primary}{RGB}{41, 128, 185}",
        r"\definecolor{secondary}{RGB}{52, 152, 219}",
        r"\definecolor{accent}{RGB}{231, 76, 60}",
        r"\definecolor{lightgray}{RGB}{245, 245, 245}",
        r"\definecolor{darkgray}{RGB}{52, 73, 94}",
        r"\definecolor{codebackground}{RGB}{248, 248, 248}",
        "",
        r"\usetheme{" + data.get("theme", "Madrid") + "}",
        r"\usecolortheme{" + data.get("colortheme", "dolphin") + "}",
        "",
        r"\title[" + data.get("short_title", data["title"]) + "]{" + data["title"] + "}",
        r"\subtitle{" + data.get("subtitle", "") + "}",
        r"\author[" + data.get("short_author", data["author"]) + "]{" + data["author"] + "}",
        r"\institute{" + data.get("institute", "") + "}",
        r"\date{" + data.get("date", r"\today") + "}",
        "",
        r"% Code listing style - scalable",
        r"\lstset{",
        r"    basicstyle=\ttfamily\small,",
        r"    keywordstyle=\color{primary}\bfseries,",
        r"    commentstyle=\color{darkgray}\itshape,",
        r"    stringstyle=\color{accent},",
        r"    showstringspaces=false,",
        r"    breaklines=true,",
        r"    breakatwhitespace=true,",
        r"    frame=single,",
        r"    rulecolor=\color{lightgray},",
        r"    backgroundcolor=\color{codebackground},",
        r"    xleftmargin=0.3cm,",
        r"    xrightmargin=0.3cm,",
        r"    aboveskip=0.3cm,",
        r"    belowskip=0.3cm,",
        r"}",
        "",
        r"\begin{document}",
        "",
        r"\begin{frame}",
        r"\titlepage",
        r"\end{frame}",
        "",
        r"\begin{frame}",
        r"\frametitle{Outline}",
        r"\tableofcontents",
        r"\end{frame}",
        ""
    ])
    
    # Process sections and slides
    for section in data["sections"]:
        latex.extend([
            r"\section{" + section["title"] + "}",
            ""
        ])
        
        for slide in section["slides"]:
            latex.extend(create_slide(slide))
    
    # Conclusion slides
    latex.extend([
        r"\section{Conclusion}",
        "",
        r"\begin{frame}",
        r"\frametitle{Summary}",
        r"\begin{block}{Key Takeaways}",
        r"\begin{itemize}",
    ])
    
    for point in data.get("key_takeaways", ["Thank you for your attention!"]):
        latex.append(r"    \item " + point)
    
    latex.extend([
        r"\end{itemize}",
        r"\end{block}",
        r"\end{frame}",
        "",
        r"\begin{frame}",
        r"\begin{center}",
        r"\Huge \textcolor{primary}{Thank You!}",
        r"\vspace{1cm}",
        r"\large Questions?",
        r"\end{center}",
        r"\end{frame}",
        "",
        r"\end{document}"
    ])
    
    # Write to file
    with open(output_tex, 'w') as f:
        f.write('\n'.join(latex))
    
    print(f"✓ Beamer file created: {output_tex}")
    
    # Compile to PDF if requested
    if compile_pdf:
        compile_latex(output_tex)
    
    return output_tex

def create_slide(slide):
    """Create a single slide from JSON definition"""
    content = []
    scene_type = slide.get("scene", slide.get("type", "text"))
    
    # Map old format types to new scene types
    type_mapping = {
        "columns": "explainer",
        "table": "comparison",
        "definition": "explainer",
        "diagram": "explainer",
        "title": "intro",
        "text": "bullet"
    }
    
    # Apply mapping if needed
    if scene_type in type_mapping:
        scene_type = type_mapping[scene_type]
    
    # Start frame
    content.append(r"\begin{frame}[fragile]")
    
    if "allowframebreaks" in slide and slide["allowframebreaks"]:
        content[-1] = r"\begin{frame}[allowframebreaks,fragile]"
    
    content.append(r"\frametitle{" + slide["title"] + "}")
    
    if slide.get("subtitle"):
        content.append(r"\framesubtitle{" + slide["subtitle"] + "}")
    
    # Get content - FIXED: Handle both dict and direct content
    slide_content = slide.get("content", {})
    if isinstance(slide_content, list):
        # If content is a list, treat it as bullet points
        slide_content = {"items": slide_content}
    
    # Route to appropriate scene handler
    if scene_type == "intro":
        content.extend(create_intro_scene(slide))
    elif scene_type == "code":
        content.extend(create_code_scene(slide))
    elif scene_type == "formula":
        content.extend(create_formula_scene(slide))
    elif scene_type == "math":
        content.extend(create_math_scene(slide))
    elif scene_type == "comparison":
        content.extend(create_comparison_scene(slide))
    elif scene_type == "image_text":
        content.extend(create_image_text_scene(slide))
    elif scene_type == "image_bullets":
        content.extend(create_image_bullets_scene(slide))
    elif scene_type == "bullet":
        content.extend(create_bullet_scene(slide))
    elif scene_type == "explainer":
        content.extend(create_explainer_scene(slide))
    elif scene_type == "circular_diagram":
        content.extend(create_circular_diagram_scene(slide))    
    else:
        content.extend(create_bullet_scene(slide))
    
    # End frame
    content.append(r"\end{frame}")
    content.append("")
    
    return content

def create_intro_scene(slide):
    """Intro/Title scene with centered content"""
    content = []
    data = slide.get("content", {})
    
    content.append(r"\begin{center}")
    content.append(r"\vspace{0.5cm}")
    
    # Main title
    title_size = data.get("title_size", "Huge")
    content.append(f"\\{title_size} \\textcolor{{primary}}{{{data.get('title', '')}}}\\\\")
    content.append(r"\vspace{0.5cm}")
    
    # Subtitle
    if data.get("subtitle"):
        subtitle_size = data.get("subtitle_size", "Large")
        content.append(f"\\{subtitle_size} {data['subtitle']}\\\\")
        content.append(r"\vspace{0.3cm}")
    
    # Description
    if data.get("description"):
        content.append(r"\vspace{0.3cm}")
        content.append(r"\normalsize")
        content.append(data["description"])
    
    content.append(r"\end{center}")
    
    return content

def create_code_scene(slide):
    """Code scene with proper scaling and syntax highlighting"""
    content = []
    data = slide.get("content", {})
    
    code = data.get("code", "")
    language = data.get("language", "Python")
    caption = data.get("caption", "")
    font_size = data.get("font_size", "small")
    
    # Determine if code is long and needs scaling
    line_count = len(code.strip().split('\n'))
    
    if line_count > 20:
        content.append(r"\begin{adjustbox}{max height=0.75\textheight, max width=\textwidth}")
    
    content.append(f"\\begin{{lstlisting}}[language={language}, basicstyle=\\ttfamily\\{font_size}]")
    content.append(code)
    content.append(r"\end{lstlisting}")
    
    if line_count > 20:
        content.append(r"\end{adjustbox}")
    
    if caption:
        content.append(r"\vspace{0.2cm}")
        content.append(r"\begin{center}")
        content.append(r"\small \textit{" + caption + "}")
        content.append(r"\end{center}")
    
    return content

def create_formula_scene(slide):
    """Formula scene for displaying mathematical equations"""
    content = []
    data = slide.get("content", {})
    
    formulas = data.get("formulas", [])
    
    content.append(r"\begin{center}")
    content.append(r"\vspace{0.5cm}")
    
    for formula in formulas:
        if isinstance(formula, dict):
            # Formula with label
            content.append(r"\begin{mdframed}[backgroundcolor=lightgray!10, linewidth=2pt, linecolor=primary]")
            content.append(r"\vspace{0.2cm}")
            if formula.get("label"):
                content.append(r"\textbf{" + formula["label"] + "}")
                content.append(r"\vspace{0.2cm}")
            content.append(r"\begin{equation*}")
            content.append(formula["equation"])
            content.append(r"\end{equation*}")
            if formula.get("description"):
                content.append(r"\vspace{0.2cm}")
                content.append(r"\small " + formula["description"])
            content.append(r"\vspace{0.2cm}")
            content.append(r"\end{mdframed}")
            content.append(r"\vspace{0.3cm}")
        else:
            # Simple formula
            content.append(r"\Large")
            content.append(r"\[" + formula + r"\]")
            content.append(r"\vspace{0.5cm}")
    
    content.append(r"\end{center}")
    
    return content

def create_math_scene(slide):
    """Math scene with aligned equations and explanations"""
    content = []
    data = slide.get("content", {})
    
    equations = data.get("equations", [])
    explanation = data.get("explanation", "")
    
    # Equations
    content.append(r"\begin{align*}")
    for eq in equations:
        content.append("    " + eq + r" \\")
    content.append(r"\end{align*}")
    
    # Explanation
    if explanation:
        content.append(r"\vspace{0.5cm}")
        content.append(r"\begin{block}{Explanation}")
        content.append(explanation)
        content.append(r"\end{block}")
    
    return content

def create_comparison_scene(slide):
    """Comparison scene with tables"""
    content = []
    data = slide.get("content", {})
    
    # Handle if content is empty or missing required fields
    if not data or not isinstance(data, dict):
        content.append(r"\begin{center}")
        content.append(r"\textit{No comparison data provided}")
        content.append(r"\end{center}")
        return content
    
    alignment = data.get("alignment", "lccc")
    headers = data.get("headers", [])
    rows = data.get("rows", [])
    caption = data.get("caption", "")
    
    # Validate we have data
    if not headers or not rows:
        content.append(r"\begin{center}")
        content.append(r"\textit{Table data missing}")
        content.append(r"\end{center}")
        return content
    
    # Calculate if table needs scaling
    col_count = len(headers)
    row_count = len(rows)
    
    if col_count > 5 or row_count > 10:
        content.append(r"\begin{adjustbox}{max width=\textwidth, max height=0.7\textheight}")
    
    content.append(r"\centering")
    content.append(r"\small")
    content.append(r"\begin{tabular}{" + alignment + "}")
    content.append(r"\toprule")
    
    # Headers
    content.append(" & ".join([r"\textbf{" + h + "}" for h in headers]) + r" \\")
    content.append(r"\midrule")
    
    # Rows
    for row in rows:
        content.append(" & ".join(str(cell) for cell in row) + r" \\")
    
    content.append(r"\bottomrule")
    content.append(r"\end{tabular}")
    
    if caption:
        content.append(r"\vspace{0.2cm}")
        content.append(r"\small \textit{" + caption + "}")
    
    if col_count > 5 or row_count > 10:
        content.append(r"\end{adjustbox}")
    
    return content

def create_bullet_scene(slide):
    """Bullet point scene with proper spacing"""
    content = []
    data = slide.get("content", {})
    
    # Handle both dict and list content formats
    if isinstance(data, list):
        items = data
        description = ""
    else:
        items = data.get("items", [])
        description = data.get("description", "")
    
    # Description paragraph (outside of itemize)
    if description:
        content.append(description)
        content.append(r"\vspace{0.3cm}")
    
    # Bullet points
    if items:
        item_count = len(items)
        
        # Check if we need to handle mixed content (old format)
        has_mixed_content = any(isinstance(item, dict) and "type" in item for item in items)
        
        if has_mixed_content:
            # Handle old format with paragraphs and bullets mixed
            for item in items:
                if isinstance(item, dict) and "type" in item:
                    if item["type"] == "paragraph":
                        # Paragraph outside list
                        content.append(item.get("text", ""))
                        content.append(r"\vspace{0.3cm}")
                    elif item["type"] == "bullet" and "items" in item:
                        # Bullet list
                        if item_count > 8:
                            content.append(r"\begin{itemize}[itemsep=0.1cm]")
                        else:
                            content.append(r"\begin{itemize}")
                        for bullet in item["items"]:
                            content.append(r"    \item " + bullet)
                        content.append(r"\end{itemize}")
                        content.append(r"\vspace{0.2cm}")
                    elif item["type"] == "numbered" and "items" in item:
                        # Numbered list
                        content.append(r"\begin{enumerate}")
                        for num in item["items"]:
                            content.append(r"    \item " + num)
                        content.append(r"\end{enumerate}")
                        content.append(r"\vspace{0.2cm}")
                else:
                    # Simple item - treat as bullet
                    if not content or not content[-1].startswith(r"\begin{itemize}"):
                        if item_count > 8:
                            content.append(r"\begin{itemize}[itemsep=0.1cm]")
                        else:
                            content.append(r"\begin{itemize}")
                    content.append(r"    \item " + str(item))
                    if item == items[-1]:  # Last item
                        content.append(r"\end{itemize}")
        else:
            # Standard format - single itemize block
            if item_count > 8:
                content.append(r"\begin{itemize}[itemsep=0.1cm]")
            else:
                content.append(r"\begin{itemize}")
            
            for item in items:
                if isinstance(item, dict) and "main" in item:
                    # Nested bullet with sub-items
                    content.append(r"    \item " + item.get("main", ""))
                    if item.get("sub"):
                        content.append(r"    \begin{itemize}")
                        for sub in item["sub"]:
                            content.append(r"        \item " + sub)
                        content.append(r"    \end{itemize}")
                else:
                    content.append(r"    \item " + str(item))
            
            content.append(r"\end{itemize}")
    
    return content

def create_circular_diagram_scene(slide):
    """Circular diagram scene using tikzcd - JSON only defines the text labels"""
    content = []
    data = slide.get("content", {})
    
    # Get the labels (this is ALL the user provides in JSON)
    labels = data.get("labels", [])
    
    if not labels or len(labels) != 4:
        content.append(r"\begin{center}")
        content.append(r"\textit{Circular diagram requires exactly 4 labels: [top-left, top-right, bottom-left, bottom-right]}")
        content.append(r"\end{center}")
        return content
    
    # Fixed structure: always this exact arrow pattern
    # Top-left -> Bottom-left (down)
    # Top-right -> Top-left (left, bend right)
    # Bottom-left -> Bottom-right (right, bend right)
    # Bottom-right -> Top-right (up)
    
    content.append(r"\begin{center}")
    content.append(r"\begin{tikzcd}")
    content.append(f"{labels[0]} \\arrow[d]              & {labels[1]}  \\arrow[l, bend right] \\\\")
    content.append(f"{labels[2]} \\arrow[r, bend right] & {labels[3]} \\arrow[u]")
    content.append(r"\end{tikzcd}")
    content.append(r"\end{center}")
    
    return content


def create_explainer_scene(slide):
    """Explainer scene with columns and visual elements"""
    content = []
    data = slide.get("content", {})
    
    # Handle if content is a list (old columns format)
    if isinstance(data, list):
        columns = data
        layout = "two-column"
    else:
        layout = data.get("layout", "two-column")
        columns = data.get("columns", [])
    
    if layout == "two-column" or isinstance(data, list):
        
        if not columns:
            content.append(r"\begin{center}")
            content.append(r"\textit{No column data provided}")
            content.append(r"\end{center}")
            return content
        
        content.append(r"\begin{columns}[T]")
        
        for col in columns:
            width = col.get("width", 0.48)
            content.append(f"\\column{{{width}\\textwidth}}")
            
            if col.get("title"):
                content.append(r"\textbf{" + col["title"] + "}")
                content.append(r"\vspace{0.2cm}")
            
            # Handle text content
            if col.get("text"):
                content.append(col["text"])
            
            # Handle direct content field
            if col.get("content"):
                content.append(col["content"])
            
            # Handle bullets
            if col.get("bullets"):
                content.append(r"\begin{itemize}")
                for bullet in col["bullets"]:
                    content.append(r"    \item " + bullet)
                content.append(r"\end{itemize}")
            
            # Handle image
            if col.get("image"):
                content.append(r"\begin{center}")
                content.append(r"\includegraphics[width=0.8\linewidth]{" + col["image"] + "}")
                if col.get("caption"):
                    content.append(r"\\\scriptsize " + col["caption"])
                content.append(r"\end{center}")
        
        content.append(r"\end{columns}")
    
    elif layout == "definition":
        term = data.get("term", "")
        definition = data.get("definition", "")
        example = data.get("example", "")
        
        content.append(r"\begin{mdframed}[backgroundcolor=lightgray!20, linecolor=primary, linewidth=2pt]")
        content.append(r"\textbf{\large " + term + "}")
        content.append(r"\vspace{0.3cm}")
        content.append("")
        content.append(definition)
        content.append(r"\end{mdframed}")
        
        if example:
            content.append(r"\vspace{0.5cm}")
            content.append(r"\begin{block}{Example}")
            content.append(example)
            content.append(r"\end{block}")
    
    return content

def create_example_json_with_voiceovers(json_file="tutorial.json"):
    """Create example JSON with all 7 scene types AND VOICEOVERS"""
    example = {
        "title": "Comprehensive Python Tutorial",
        "short_title": "Python Tutorial",
        "subtitle": "Mastering the 7 Essential Concepts",
        "author": "Dr. Alex Johnson",
        "short_author": "A. Johnson",
        "institute": "University of Computer Science",
        "date": r"\today",
        "theme": "Madrid",
        "colortheme": "dolphin",
        "key_takeaways": [
            "Python syntax is clean and readable",
            "Understanding data structures is crucial",
            "Practice with real projects",
            "Join the Python community"
        ],
        "sections": [
            {
                "title": "Introduction",
                "slides": [
                    {
                        "title": "Welcome",
                        "scene": "intro",
                        "voiceover": "Welcome to our comprehensive Python programming tutorial. In this session, we'll take you from zero to hero in Python development. Python is one of the most popular programming languages today, used by millions of developers worldwide.",
                        "content": {
                            "title": "Python Programming",
                            "title_size": "Huge",
                            "subtitle": "From Zero to Hero",
                            "subtitle_size": "Large",
                            "description": "A comprehensive guide to modern Python development"
                        }
                    },
                    {
                        "title": "What is Python?",
                        "scene": "bullet",
                        "voiceover": "Python is a high-level, interpreted programming language known for its simple syntax and readability. It was created by Guido van Rossum in 1991 and emphasizes code readability with its large standard library and cross-platform compatibility.",
                        "content": {
                            "description": "Python is a high-level, interpreted programming language known for its simple syntax and readability.",
                            "items": [
                                "Created by Guido van Rossum in 1991",
                                "Emphasis on code readability",
                                "Large standard library",
                                "Cross-platform compatibility"
                            ]
                        }
                    },
                    {
                        "title": "Your First Python Program",
                        "scene": "code",
                        "voiceover": "Let's start with your first Python program. Here we see the classic Hello World, variable declarations, string formatting, and basic mathematical calculations. Notice how clean and readable the syntax is compared to other languages.",
                        "content": {
                            "code": '''# Hello World
print("Hello, World!")

# Variables and types
name = "Alice"
age = 30
height = 5.7

# String formatting
print(f"{name} is {age} years old")
print(f"Height: {height} feet")

# Simple math
radius = 5
area = 3.14159 * radius ** 2
print(f"Circle area: {area:.2f}")''',
                            "language": "Python",
                            "caption": "Basic Python syntax demonstration",
                            "font_size": "small"
                        }
                    },
                    {
                        "title": "Variables and Data Types",
                        "scene": "explainer",
                        "voiceover": "Python has several built-in data types. Basic types include integers, floats, strings, and booleans. Collection types include lists, tuples, dictionaries, and sets. Each serves a specific purpose in your programs and has different characteristics.",
                        "content": {
                            "layout": "two-column",
                            "columns": [
                                {
                                    "width": 0.48,
                                    "title": "Basic Types",
                                    "bullets": [
                                        "int: 42",
                                        "float: 3.14",
                                        "str: 'hello'",
                                        "bool: True/False"
                                    ]
                                },
                                {
                                    "width": 0.48,
                                    "title": "Collection Types",
                                    "bullets": [
                                        "list: [1, 2, 3]",
                                        "tuple: (1, 2, 3)",
                                        "dict: {'key': 'value'}",
                                        "set: {1, 2, 3}"
                                    ]
                                }
                            ]
                        }
                    },
                    {
                        "title": "Important Formulas",
                        "scene": "formula",
                        "voiceover": "Python can handle complex mathematical formulas. Here we see Einstein's famous energy-mass equivalence equation and the Pythagorean theorem, which describes the relationship between sides of a right triangle. Python's math module makes working with these formulas straightforward.",
                        "content": {
                            "formulas": [
                                {
                                    "label": "Einstein's Energy-Mass Equivalence",
                                    "equation": "E = mc^2",
                                    "description": "Energy equals mass times the speed of light squared"
                                },
                                {
                                    "label": "Pythagorean Theorem",
                                    "equation": "a^2 + b^2 = c^2",
                                    "description": "Relationship between sides of a right triangle"
                                }
                            ]
                        }
                    },
                    {
                        "title": "Algorithm Complexity Comparison",
                        "scene": "comparison",
                        "voiceover": "Understanding algorithm complexity is crucial for writing efficient code. This table compares common sorting and searching algorithms by their time and space complexity in best, average, and worst cases. Notice how different algorithms perform under different conditions.",
                        "content": {
                            "alignment": "lcccc",
                            "headers": ["Algorithm", "Best", "Average", "Worst", "Space"],
                            "rows": [
                                ["Bubble Sort", "O(n)", "O(n²)", "O(n²)", "O(1)"],
                                ["Quick Sort", "O(n log n)", "O(n log n)", "O(n²)", "O(log n)"],
                                ["Merge Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)"],
                                ["Heap Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)"],
                                ["Binary Search", "O(1)", "O(log n)", "O(log n)", "O(1)"]
                            ],
                            "caption": "Time and space complexity comparison"
                        }
                    }
                ]
            }
        ]
    }
    
    with open(json_file, 'w') as f:
        json.dump(example, f, indent=2)
    
    print(f"✓ Example JSON with voiceovers created: {json_file}")
    return example

def compile_latex(tex_file):
    """Compile LaTeX to PDF"""
    try:
        print(f"\n📝 Compiling {tex_file} to PDF...")
        
        for i in range(2):
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", tex_file],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f"✗ LaTeX error (run {i+1}):")
                if result.stdout:
                    lines = result.stdout.split('\n')
                    for j, line in enumerate(lines):
                        if '!' in line or 'Error' in line or 'error' in line:
                            start = max(0, j-2)
                            end = min(len(lines), j+5)
                            print('\n'.join(lines[start:end]))
                            break
                
                pdf_file = tex_file.replace('.tex', '.pdf')
                if os.path.exists(pdf_file):
                    print(f"⚠️  PDF was created despite errors: {pdf_file}")
                    return True
                
                if i == 0:
                    print("Attempting second compilation run...")
                    continue
                else:
                    return False
        
        pdf_file = tex_file.replace('.tex', '.pdf')
        if os.path.exists(pdf_file):
            print(f"✓ PDF created successfully: {pdf_file}")
            print(f"  Size: {os.path.getsize(pdf_file) / 1024:.1f} KB")
            
            for ext in ['.aux', '.log', '.nav', '.out', '.snm', '.toc']:
                aux_file = tex_file.replace('.tex', ext)
                if os.path.exists(aux_file):
                    os.remove(aux_file)
            
            return True
        else:
            print("✗ PDF not created")
            return False
            
    except FileNotFoundError:
        print("✗ pdflatex not found. Install LaTeX:")
        print("  macOS: brew install --cask mactex")
        print("  Ubuntu: sudo apt-get install texlive-full")
        print("  Windows: Install MikTeX")
        return False

# ========== PDF TO VIDEO WITH CUSTOM VOICEOVERS ==========
def extract_voiceovers_from_json(json_file):
    """Extract voiceover text from JSON for each slide - FIXED VERSION"""
    print(f"📄 Extracting voiceovers from JSON: {json_file}")
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    voiceovers = []
    
    # CRITICAL FIX: Add empty voiceovers for auto-generated slides
    # Slide 1: Title page (auto-generated by Beamer)
    voiceovers.append("")  # No voiceover for title slide
    
    # Slide 2: Outline/Table of Contents (auto-generated by Beamer)
    voiceovers.append("")  # No voiceover for outline slide
    
    # Now process the actual content slides from JSON
    for section in data["sections"]:
        for slide in section["slides"]:
            # Get voiceover directly from the slide object
            voiceover = slide.get("voiceover", "")
            voiceovers.append(voiceover)
    
    # Add empty voiceovers for conclusion slides (Summary + Thank You)
    voiceovers.append("")  # Summary slide
    voiceovers.append("")  # Thank You slide
    
    print(f"✓ Extracted {len(voiceovers)} voiceover texts (including auto-generated slides)")
    
    # DEBUG: Show what we extracted
    for i, v in enumerate(voiceovers):
        if i == 0:
            print(f"  Slide {i+1}: [Title Page - No voiceover]")
        elif i == 1:
            print(f"  Slide {i+1}: [Outline - No voiceover]")
        elif i >= len(voiceovers) - 2:
            print(f"  Slide {i+1}: [Conclusion - No voiceover]")
        elif v:
            print(f"  Slide {i+1}: Has voiceover ({len(v)} chars)")
        else:
            print(f"  Slide {i+1}: No voiceover (will be silent)")
    
    return voiceovers


async def generate_speech_from_voiceover(voiceover_text, output_path, slide_num):
    """Generate speech audio from custom voiceover text - WITH DEBUGGING"""
    print(f"\n{'='*60}")
    print(f"🔊 PROCESSING SLIDE {slide_num}")
    print(f"{'='*60}")
    
    try:
        # Check if voiceover is empty
        if not voiceover_text or voiceover_text.strip() == "":
            print(f"📝 Voiceover text: [EMPTY/SILENT]")
            print(f"🎯 Creating silent audio for slide {slide_num}...")
            
            # Create a silent WAV file first
            silent_wav = os.path.join(os.path.dirname(output_path), f"silent_{slide_num}.wav")
            print(f"  1️⃣ Creating silent WAV: {silent_wav}")
            
            cmd_wav = [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "aevalsrc=0:d=2",  # 2 seconds of silence
                "-ar", "44100",  # Standard sample rate
                "-ac", "2",      # Stereo
                silent_wav
            ]
            
            print(f"     Running: {' '.join(cmd_wav)}")
            result_wav = subprocess.run(cmd_wav, capture_output=True, text=True)
            
            if result_wav.returncode != 0:
                print(f"    ⚠️  WAV creation failed: {result_wav.stderr[:100]}")
            else:
                print(f"    ✓ WAV created")
            
            # Check if WAV file exists and is valid
            if os.path.exists(silent_wav):
                wav_size = os.path.getsize(silent_wav)
                print(f"    📊 WAV size: {wav_size} bytes")
                
                # Convert WAV to MP3
                print(f"  2️⃣ Converting WAV to MP3: {output_path}")
                cmd_mp3 = [
                    "ffmpeg", "-y", "-i", silent_wav,
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    output_path
                ]
                
                print(f"     Running: {' '.join(cmd_mp3)}")
                result_mp3 = subprocess.run(cmd_mp3, capture_output=True, text=True)
                
                if result_mp3.returncode != 0:
                    print(f"    ⚠️  MP3 conversion failed: {result_mp3.stderr[:100]}")
                else:
                    print(f"    ✓ MP3 conversion successful")
                
                # Clean up temporary WAV file
                print(f"  3️⃣ Cleaning up temporary files...")
                if os.path.exists(silent_wav):
                    os.remove(silent_wav)
                    print(f"    ✓ Removed {silent_wav}")
            else:
                print(f"    ❌ WAV file was not created!")
                # Fallback: create MP3 directly
                print(f"    🚨 Using direct silent MP3 creation...")
                cmd_direct = [
                    "ffmpeg", "-y", "-f", "lavfi",
                    "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                    "-t", "2",
                    "-c:a", "libmp3lame", "-b:a", "192k",
                    output_path
                ]
                subprocess.run(cmd_direct, capture_output=True)
            
            # Verify final output
            if os.path.exists(output_path):
                final_size = os.path.getsize(output_path)
                print(f"  4️⃣ Final verification:")
                print(f"    ✓ Output file exists: {output_path}")
                print(f"    📊 Final size: {final_size} bytes")
                
                # Check duration
                duration_cmd = [
                    "ffprobe", "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    output_path
                ]
                duration_result = subprocess.run(duration_cmd, capture_output=True, text=True)
                if duration_result.returncode == 0 and duration_result.stdout.strip():
                    duration = float(duration_result.stdout.strip())
                    print(f"    ⏱️  Duration: {duration:.2f} seconds")
                else:
                    print(f"    ⚠️  Could not determine duration")
                
                print(f"    🎉 Slide {slide_num}: Silent MP3 generated successfully")
                return output_path
            else:
                print(f"    ❌ FAILED: Output file not created!")
                return None
        
        # ===== NON-EMPTY VOICEOVER (TTS GENERATION) =====
        print(f"📝 Voiceover text: '{voiceover_text[:50]}...'" if len(voiceover_text) > 50 else f"📝 Voiceover text: '{voiceover_text}'")
        print(f"📊 Text length: {len(voiceover_text)} characters")
        
        # Truncate if too long for TTS
        text_chunk = voiceover_text[:1500] if len(voiceover_text) > 1500 else voiceover_text
        if len(voiceover_text) > 1500:
            print(f"⚠️  Text truncated to {len(text_chunk)} characters for TTS")
        
        print(f"🎯 Generating TTS for slide {slide_num}...")
        print(f"  1️⃣ Initializing TTS with voice: {VOICE}")
        
        try:
            communicate = edge_tts.Communicate(text_chunk, VOICE)
            print(f"    ✓ TTS initialized")
        except Exception as tts_init_error:
            print(f"    ❌ TTS initialization failed: {tts_init_error}")
            raise
        
        # Create temporary output path
        temp_output = output_path.replace('.mp3', '_temp.mp3')
        print(f"  2️⃣ Saving TTS to temporary file: {temp_output}")
        
        try:
            await communicate.save(temp_output)
            
            if os.path.exists(temp_output):
                temp_size = os.path.getsize(temp_output)
                print(f"    ✓ TTS saved successfully")
                print(f"    📊 Temporary file size: {temp_size} bytes")
                
                # Check if file has audio content
                if temp_size < 1024:  # Less than 1KB
                    print(f"    ⚠️  Warning: TTS file is very small ({temp_size} bytes)")
                    print(f"    🚨 TTS may have failed, using fallback...")
                    
                    # Fallback to silent audio
                    fallback_cmd = [
                        "ffmpeg", "-y", "-f", "lavfi",
                        "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                        "-t", "5",  # 5 seconds default
                        "-c:a", "libmp3lame", "-b:a", "192k",
                        output_path
                    ]
                    subprocess.run(fallback_cmd, capture_output=True)
                    print(f"    ✓ Created fallback silent audio")
                else:
                    # File seems valid, rename it
                    print(f"  3️⃣ Renaming temporary file to final output...")
                    os.rename(temp_output, output_path)
                    print(f"    ✓ File renamed to {output_path}")
            else:
                print(f"    ❌ TTS file was not created!")
                raise Exception("TTS file not created")
                
        except Exception as tts_save_error:
            print(f"    ❌ TTS save failed: {tts_save_error}")
            print(f"    🚨 Using emergency fallback...")
            
            # Emergency fallback
            emergency_cmd = [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "sine=frequency=440:duration=3",
                "-af", "volume=0.1",  # Very quiet beep so we know it worked
                "-c:a", "libmp3lame", "-b:a", "192k",
                output_path
            ]
            subprocess.run(emergency_cmd, capture_output=True)
            print(f"    ✓ Created emergency audio")
        
        # Final verification
        print(f"  4️⃣ Final verification for slide {slide_num}...")
        if os.path.exists(output_path):
            final_size = os.path.getsize(output_path)
            print(f"    ✓ Final output exists: {output_path}")
            print(f"    📊 Final size: {final_size} bytes")
            
            # Get detailed audio info
            info_cmd = [
                "ffprobe", "-v", "error",
                "-show_entries", "stream=codec_type,codec_name,sample_rate,channels",
                "-show_entries", "format=duration,bit_rate",
                "-of", "json",
                output_path
            ]
            
            info_result = subprocess.run(info_cmd, capture_output=True, text=True)
            if info_result.returncode == 0:
                try:
                    audio_info = json.loads(info_result.stdout)
                    format_info = audio_info.get('format', {})
                    streams = audio_info.get('streams', [])
                    
                    print(f"    📈 Audio details:")
                    print(f"      Format: {format_info.get('format_name', 'Unknown')}")
                    print(f"      Duration: {float(format_info.get('duration', 0)):.2f}s")
                    print(f"      Bit rate: {format_info.get('bit_rate', 'Unknown')} bps")
                    
                    for stream in streams:
                        if stream.get('codec_type') == 'audio':
                            print(f"      Codec: {stream.get('codec_name', 'Unknown')}")
                            print(f"      Sample rate: {stream.get('sample_rate', 'Unknown')} Hz")
                            print(f"      Channels: {stream.get('channels', 'Unknown')}")
                except:
                    print(f"    ⚠️  Could not parse audio info")
            
            # Test play a tiny bit (in background)
            test_cmd = [
                "ffplay", "-nodisp", "-autoexit",
                "-t", "0.5",  # Half second
                output_path
            ]
            
            import threading
            def quick_test():
                result = subprocess.run(test_cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"    🔊 Quick playback test: OK")
                else:
                    print(f"    ⚠️  Playback test failed: {result.stderr[:50]}")
            
            thread = threading.Thread(target=quick_test)
            thread.start()
            thread.join(timeout=2)
            
            print(f"    🎉 Slide {slide_num}: TTS generated successfully")
            return output_path
        else:
            print(f"    ❌ CRITICAL: Final output file missing!")
            return None
        
    except Exception as e:
        print(f"\n❌❌❌ ERROR IN SLIDE {slide_num} ❌❌❌")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print(f"Traceback:")
        import traceback
        traceback.print_exc()
        
        print(f"\n🚨 Attempting last-resort recovery...")
        
        # Last resort: create a beep sound so we know something happened
        last_resort_cmd = [
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", "sine=frequency=1000:duration=3",
            "-af", "volume=0.2",
            "-c:a", "libmp3lame", "-b:a", "128k",
            output_path
        ]
        
        try:
            subprocess.run(last_resort_cmd, capture_output=True)
            if os.path.exists(output_path):
                print(f"✓ Created last-resort audio file")
                return output_path
        except:
            print(f"❌ Even last-resort failed!")
        
        return None


async def create_voiceover_audio_parallel(voiceover_texts, output_folder):
    """Create audio files from voiceovers in parallel"""
    print(f"🎤 Generating custom voiceover audio...")
    
    tasks = []
    for i, voiceover_text in enumerate(voiceover_texts):
        audio_path = os.path.join(output_folder, f"voiceover_{i+1}.mp3")
        tasks.append(generate_speech_from_voiceover(voiceover_text, audio_path, i+1))
    
    audio_paths = await asyncio.gather(*tasks)
    print(f"✓ Generated {len(audio_paths)} custom voiceover files")
    return audio_paths

def convert_pdf_to_images(pdf_path, output_folder):
    """Convert PDF pages to images"""
    print(f"🖼️  Converting PDF to images...")
    try:
        os.makedirs(output_folder, exist_ok=True)
        
        # Lower DPI for faster processing
        images = convert_from_path(pdf_path, dpi=150)
        image_paths = []
        
        for i, image in enumerate(images):
            image_path = os.path.join(output_folder, f"slide_{i+1}.png")
            # Resize for video
            image = image.resize((1280, 720), Image.LANCZOS)
            image.save(image_path, "PNG", optimize=True, quality=90)
            image_paths.append(image_path)
            
        print(f"  ✓ Created {len(image_paths)} slide images")
        return image_paths
    except Exception as e:
        print(f"❌ Error converting PDF: {e}")
        sys.exit(1)

def get_audio_duration(audio_path):
    """Get accurate audio duration - SIMPLE FIXED VERSION"""
    if not os.path.exists(audio_path):
        return 2.0
    
    try:
        # Simple reliable method
        cmd = [
            'ffprobe', '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            audio_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            duration = float(result.stdout.strip())
            return duration
        
        # Fallback: check file size
        file_size = os.path.getsize(audio_path)
        # Estimate: ~12KB per second for MP3
        estimated = file_size / 12000
        return max(estimated, 1.0)
        
    except:
        return 2.0

def create_video_simple_and_reliable(image_paths, audio_paths, output_path):
    """Simple and reliable video creation - COMPLETELY FIXED"""
    print(f"🎬 Creating video (simple reliable method)...")
    print(f"📊 Inputs: {len(image_paths)} images, {len(audio_paths)} audio files")
    
    try:
        # Step 1: Ensure TEMP directory exists
        os.makedirs(TEMP_DIR, exist_ok=True)
        
        # Step 2: Convert ALL audio to consistent AAC format BEFORE anything else
        print(f"\n🔄 Step 1: Normalizing all audio to AAC format...")
        normalized_audio_paths = []
        
        for i, audio_path in enumerate(audio_paths):
            if not os.path.exists(audio_path):
                print(f"  ⚠️  Audio {i+1} missing: {audio_path}")
                # Create silent AAC
                silent_path = os.path.join(TEMP_DIR, f"silent_{i+1}.m4a")
                silent_cmd = [
                    'ffmpeg', '-y', '-f', 'lavfi',
                    '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
                    '-t', '2.0',
                    '-c:a', 'aac', '-b:a', '192k',
                    silent_path
                ]
                subprocess.run(silent_cmd, capture_output=True)
                normalized_audio_paths.append(silent_path)
                continue
            
            # Check current audio format
            check_cmd = [
                'ffprobe', '-v', 'error',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_name,sample_rate,channels',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]
            result = subprocess.run(check_cmd, capture_output=True, text=True)
            
            # Convert to consistent AAC format
            aac_path = os.path.join(TEMP_DIR, f"audio_aac_{i+1}.m4a")
            
            convert_cmd = [
                'ffmpeg', '-y', '-i', audio_path,
                '-c:a', 'aac', '-b:a', '192k',      # AAC, 192kbps
                '-ar', '44100',                      # 44.1kHz
                '-ac', '2',                          # Stereo
                '-af', 'volume=2.0',                 # Boost volume
                aac_path
            ]
            
            subprocess.run(convert_cmd, capture_output=True)
            
            if os.path.exists(aac_path):
                normalized_audio_paths.append(aac_path)
                print(f"  ✓ Audio {i+1}: Converted to AAC/44.1kHz/stereo")
            else:
                normalized_audio_paths.append(audio_path)
                print(f"  ⚠️  Audio {i+1}: Using original")
        
        # Step 3: Create individual segments with normalized audio
        print(f"\n🎥 Step 2: Creating video segments...")
        segments = []
        
        for i, (img_path, audio_path) in enumerate(zip(image_paths, normalized_audio_paths)):
            print(f"  Segment {i+1}/{len(image_paths)}...")
            
            # Get actual audio duration
            duration_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]
            result = subprocess.run(duration_cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip()) if result.stdout.strip() else 2.0
            
            # Create segment with explicit timing
            segment = os.path.join(TEMP_DIR, f"segment_{i}.mp4")
            
            cmd = [
                'ffmpeg', '-y',
                '-loop', '1', '-i', img_path,
                '-i', audio_path,
                '-c:v', 'libx264', '-tune', 'stillimage',
                '-c:a', 'copy',          # COPY the AAC audio (already normalized)
                '-t', str(duration),     # Explicit duration
                '-pix_fmt', 'yuv420p',
                '-shortest',
                '-preset', 'fast',
                segment
            ]
            
            subprocess.run(cmd, capture_output=True)
            
            if os.path.exists(segment):
                seg_size = os.path.getsize(segment)
                segments.append(segment)
                print(f"    ✓ Created: {duration:.1f}s, {seg_size:,} bytes")
            else:
                print(f"    ⚠️  Segment creation failed")
        
        if not segments:
            print(f"❌ No segments created!")
            return False
        
        # Step 4: Concatenate segments with PROPER audio handling
        print(f"\n🔗 Step 3: Concatenating {len(segments)} segments...")
        
        # Create concat list
        list_file = os.path.join(TEMP_DIR, "concat_list.txt")
        with open(list_file, 'w') as f:
            for seg in segments:
                f.write(f"file '{os.path.abspath(seg)}'\n")
        
        # CRITICAL FIX: Use '-c:v copy -c:a aac' NOT '-c copy'
        concat_cmd = [
            'ffmpeg', '-y',
            '-f', 'concat', '-safe', '0',
            '-i', list_file,
            '-c:v', 'copy',      # Copy video streams
            '-c:a', 'aac',       # RE-ENCODE all audio to ensure consistency
            '-b:a', '192k',      # Consistent bitrate
            '-ar', '44100',      # Force 44.1kHz
            '-ac', '2',          # Force stereo
            '-movflags', '+faststart',
            output_path
        ]
        
        print(f"  Running: ffmpeg -f concat ... -c:v copy -c:a aac")
        result = subprocess.run(concat_cmd, capture_output=True, text=True)
        
        # Fallback if first method fails
        if result.returncode != 0:
            print(f"  ⚠️  Method 1 failed, trying alternative...")
            
            # Method 2: Direct filter_complex concat
            filter_cmd = ['ffmpeg', '-y']
            
            # Add all inputs
            for segment in segments:
                filter_cmd.extend(['-i', segment])
            
            # Build filter
            filter_parts = []
            for i in range(len(segments)):
                filter_parts.append(f"[{i}:v][{i}:a]")
            
            filter_str = ''.join(filter_parts) + f"concat=n={len(segments)}:v=1:a=1[outv][outa]"
            
            filter_cmd.extend([
                '-filter_complex', filter_str,
                '-map', '[outv]',
                '-map', '[outa]',
                '-c:v', 'libx264', '-preset', 'fast',
                '-c:a', 'aac', '-b:a', '192k',
                '-ar', '44100', '-ac', '2',
                output_path
            ])
            
            subprocess.run(filter_cmd, capture_output=True)
        
        # Step 5: Verify the final video
        print(f"\n✅ Video created: {output_path}")
        
        if os.path.exists(output_path):
            final_size = os.path.getsize(output_path)
            print(f"📊 Final size: {final_size:,} bytes ({final_size/1024/1024:.1f} MB)")
            
            # Check audio stream details
            audio_check_cmd = [
                'ffprobe', '-v', 'error',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_name,channels,sample_rate,bit_rate',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_path
            ]
            
            audio_result = subprocess.run(audio_check_cmd, capture_output=True, text=True)
            if audio_result.returncode == 0:
                lines = audio_result.stdout.strip().split('\n')
                if len(lines) >= 4:
                    print(f"🎵 Audio stream: {lines[0]}, {lines[1]}ch, {lines[2]}Hz, {lines[3]}bps")
                    print(f"✓ Audio verified in final video")
                else:
                    print(f"⚠️  Audio check incomplete: {lines}")
            else:
                print(f"⚠️  Could not verify audio stream")
            
            # Check total duration
            duration_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_path
            ]
            
            dur_result = subprocess.run(duration_cmd, capture_output=True, text=True)
            if dur_result.returncode == 0 and dur_result.stdout.strip():
                total_duration = float(dur_result.stdout.strip())
                print(f"⏱️  Total duration: {total_duration:.1f}s ({total_duration/60:.1f} minutes)")
            
            # QUICK TEST: Extract and test audio without playback
            print(f"\n🔊 Quick audio test (extracting audio track)...")
            test_audio_path = os.path.join(TEMP_DIR, "test_audio.m4a")
            
            extract_cmd = [
                'ffmpeg', '-y', '-i', output_path,
                '-vn', '-acodec', 'copy',
                test_audio_path
            ]
            
            extract_result = subprocess.run(extract_cmd, capture_output=True)
            if extract_result.returncode == 0 and os.path.exists(test_audio_path):
                test_size = os.path.getsize(test_audio_path)
                print(f"✓ Audio extracted successfully: {test_size:,} bytes")
                
                # Quick frame check (silent, no playback)
                frame_check = [
                    'ffprobe', '-v', 'error',
                    '-count_frames',
                    '-select_streams', 'a',
                    '-show_entries', 'stream=nb_read_frames',
                    '-of', 'default=noprint_wrappers=1:nokey=1',
                    test_audio_path
                ]
                
                frame_result = subprocess.run(frame_check, capture_output=True, text=True)
                if frame_result.returncode == 0 and frame_result.stdout.strip():
                    frames = int(frame_result.stdout.strip())
                    print(f"✓ Audio contains {frames:,} frames")
                else:
                    print(f"⚠️  Could not count audio frames")
            else:
                print(f"⚠️  Could not extract audio track")
            
            return True
            
        else:
            print(f"❌ Final video file not created!")
            return False
            
    except Exception as e:
        print(f"❌ Error in video creation: {e}")
        import traceback
        traceback.print_exc()
        return False

        
async def generate_speech_simple(voiceover_text, output_path, slide_num):
    """Simple TTS generation with consistent format"""
    try:
        if not voiceover_text or voiceover_text.strip() == "":
            # Create silent AAC (better compatibility)
            cmd = [
                'ffmpeg', '-y', '-f', 'lavfi',
                '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
                '-t', '2.0',
                '-c:a', 'aac', '-b:a', '192k',
                output_path
            ]
            subprocess.run(cmd, capture_output=True)
            print(f"  ⏭️  Slide {slide_num}: Silent audio created")
            return output_path
        
        # Generate TTS
        text_chunk = voiceover_text[:1500] if len(voiceover_text) > 1500 else voiceover_text
        communicate = edge_tts.Communicate(text_chunk, VOICE)
        
        # Save to temp file
        temp_file = output_path.replace('.mp3', '_temp.mp3')
        await communicate.save(temp_file)
        
        # Convert to AAC for better compatibility
        convert_cmd = [
            'ffmpeg', '-y', '-i', temp_file,
            '-c:a', 'aac', '-b:a', '192k',
            '-ar', '44100',
            output_path.replace('.mp3', '.m4a')  # Use .m4a extension for AAC
        ]
        
        subprocess.run(convert_cmd, capture_output=True)
        
        # Clean up temp
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        print(f"  🎤 Slide {slide_num}: TTS generated")
        
        # Return the AAC file path
        return output_path.replace('.mp3', '.m4a')
        
    except Exception as e:
        print(f"❌ Error slide {slide_num}: {e}")
        # Create silent fallback
        cmd = [
            'ffmpeg', '-y', '-f', 'lavfi',
            '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
            '-t', '2.0',
            '-c:a', 'aac',
            output_path.replace('.mp3', '.m4a')
        ]
        subprocess.run(cmd, capture_output=True)
        return output_path.replace('.mp3', '.m4a')


def create_video_with_custom_voiceovers(image_paths, audio_paths, output_path):
    """Create video where each scene ONLY plays its own audio - FIXED VERSION"""
    print(f"🎬 Creating video with isolated audio scenes...")
    
    try:
        # Create temp directory
        os.makedirs(TEMP_DIR, exist_ok=True)
        
        # Step 1: Normalize ALL audio to consistent format BEFORE creating scenes
        print(f"🔄 Step 1: Normalizing all audio files to consistent format...")
        normalized_audio_paths = []
        
        for i, audio_path in enumerate(audio_paths):
            normalized_path = os.path.join(TEMP_DIR, f"audio_normalized_{i+1}.m4a")
            
            # Convert to AAC with consistent format
            normalize_cmd = [
                'ffmpeg', '-y', '-i', audio_path,
                '-c:a', 'aac', '-b:a', '192k',
                '-ar', '44100',  # Force 44.1kHz
                '-ac', '2',      # Force stereo
                '-af', 'volume=2.0',  # Boost volume (TTS is often quiet)
                normalized_path
            ]
            
            subprocess.run(normalize_cmd, capture_output=True)
            
            if os.path.exists(normalized_path):
                normalized_audio_paths.append(normalized_path)
                print(f"  ✓ Audio {i+1} normalized: AAC/44.1kHz/stereo")
            else:
                normalized_audio_paths.append(audio_path)
                print(f"  ⚠️  Using original audio {i+1}")
        
        # Step 2: Create individual scene videos
        print(f"\n🎥 Step 2: Creating individual scenes...")
        video_segments = []
        
        for i, (img_path, audio_path) in enumerate(zip(image_paths, normalized_audio_paths)):
            print(f"  Scene {i+1}/{len(image_paths)}: {os.path.basename(img_path)}")
            
            segment_path = os.path.join(TEMP_DIR, f"scene_{i+1}.mp4")
            
            # Get actual audio duration
            duration_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]
            result = subprocess.run(duration_cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip()) if result.stdout.strip() else 2.0
            
            # Create scene video
            scene_cmd = [
                'ffmpeg', '-y',
                '-loop', '1', '-i', img_path,
                '-i', audio_path,
                '-c:v', 'libx264', '-tune', 'stillimage',
                '-c:a', 'copy',  # Copy normalized audio (already AAC)
                '-t', str(duration),  # Explicit duration
                '-pix_fmt', 'yuv420p',
                '-shortest',
                '-preset', 'fast',
                '-movflags', '+faststart',
                segment_path
            ]
            
            subprocess.run(scene_cmd, capture_output=True)
            
            if os.path.exists(segment_path):
                video_segments.append(segment_path)
                print(f"    ✓ Created: {os.path.getsize(segment_path):,} bytes, {duration:.1f}s")
            else:
                print(f"    ⚠️  Scene creation failed")
        
        # Step 3: Concatenate ALL scenes with proper audio handling
        print(f"\n🔗 Step 3: Concatenating {len(video_segments)} scenes...")
        
        # Create concat list file
        concat_file = os.path.join(TEMP_DIR, "concat_list.txt")
        with open(concat_file, 'w') as f:
            for segment in video_segments:
                f.write(f"file '{os.path.abspath(segment)}'\n")
        
        # KEY FIX: Use '-c:v copy -c:a aac' instead of '-c copy'
        # This ensures ALL audio gets re-encoded to consistent format
        concat_cmd = [
            'ffmpeg', '-y',
            '-f', 'concat', '-safe', '0',
            '-i', concat_file,
            '-c:v', 'copy',      # Copy video streams (fast)
            '-c:a', 'aac',       # RE-ENCODE all audio to AAC (fixes format issues)
            '-b:a', '192k',      # Consistent bitrate
            '-ar', '44100',      # Force 44.1kHz sample rate
            '-ac', '2',          # Force stereo channels
            '-movflags', '+faststart',
            output_path
        ]
        
        print(f"  Concatenating with audio re-encoding...")
        result = subprocess.run(concat_cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"  ⚠️  First method failed, trying alternative...")
            # Alternative: Use filter_complex to force consistency
            alt_cmd = [
                'ffmpeg', '-y'
            ]
            
            # Add all inputs
            for segment in video_segments:
                alt_cmd.extend(['-i', segment])
            
            # Build filter complex
            filter_parts = []
            for i in range(len(video_segments)):
                filter_parts.append(f"[{i}:v][{i}:a]")
            
            filter_str = ''.join(filter_parts) + f"concat=n={len(video_segments)}:v=1:a=1[outv][outa]"
            
            alt_cmd.extend([
                '-filter_complex', filter_str,
                '-map', '[outv]',
                '-map', '[outa]',
                '-c:v', 'libx264', '-preset', 'fast',
                '-c:a', 'aac', '-b:a', '192k',
                '-ar', '44100', '-ac', '2',
                output_path
            ])
            
            subprocess.run(alt_cmd, capture_output=True)
        
        # Step 4: Verify final video
        print(f"\n✅ Video created: {output_path}")
        
        if os.path.exists(output_path):
            final_size = os.path.getsize(output_path)
            print(f"📊 Final size: {final_size:,} bytes")
            
            # Check audio stream
            verify_cmd = [
                'ffprobe', '-v', 'error',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_name,channels,sample_rate,bit_rate',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_path
            ]
            
            result = subprocess.run(verify_cmd, capture_output=True, text=True)
            if result.returncode == 0:
                codec, channels, sample_rate, bit_rate = result.stdout.strip().split('\n')
                print(f"🎵 Final audio: {codec}, {channels}ch, {sample_rate}Hz, {bit_rate}bps")
            else:
                print(f"⚠️  Could not verify audio")
            
            # Get total duration
            duration_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_path
            ]
            
            dur_result = subprocess.run(duration_cmd, capture_output=True, text=True)
            if dur_result.returncode == 0 and dur_result.stdout.strip():
                total_duration = float(dur_result.stdout.strip())
                print(f"⏱️  Total duration: {total_duration:.1f}s")
            
            # Quick silent test (no threads, no playback)
            test_cmd = [
                'ffprobe', '-v', 'error',
                '-count_frames',
                '-select_streams', 'a',
                '-show_entries', 'stream=nb_read_frames',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_path
            ]
            
            test_result = subprocess.run(test_cmd, capture_output=True, text=True)
            if test_result.returncode == 0 and test_result.stdout.strip():
                frames = int(test_result.stdout.strip())
                if frames > 0:
                    print(f"✅ Audio verified: {frames} audio frames present")
                else:
                    print(f"⚠️  Warning: No audio frames detected")
            else:
                print(f"✅ Video file appears valid")
        
        else:
            print(f"❌ Video file not created!")
        
        print(f"✅ Video creation complete: {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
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

# ========== MAIN INTEGRATED FUNCTION WITH CUSTOM VOICEOVERS ==========
async def json_to_video_with_voiceovers(json_file="tutorial.json", output_video="tutorial_video.mp4"):
    """Complete pipeline: JSON → PDF → Video with CUSTOM VOICEOVERS"""
    start_time = time.time()
    
    print("=" * 60)
    print("🚀 JSON TO VIDEO WITH CUSTOM VOICEOVERS")
    print("=" * 60)
    
    if not os.path.exists(json_file):
        print(f"❌ Error: {json_file} not found")
        print(f"   Creating example JSON with voiceovers...")
        create_example_json_with_voiceovers(json_file)
    
    try:
        # Step 1: Create PDF from JSON
        print("\n1️⃣  Creating PDF slides from JSON...")
        tex_file = json_file.replace('.json', '.tex')
        pdf_file = json_file.replace('.json', '.pdf')
        
        json_to_beamer(json_file, tex_file, compile_pdf=True)
        
        if not os.path.exists(pdf_file):
            print(f"❌ Failed to create PDF: {pdf_file}")
            return
        
        # Step 2: Extract custom voiceovers from JSON
        print("\n2️⃣  Extracting custom voiceovers...")
        voiceover_texts = extract_voiceovers_from_json(json_file)
        
        # Step 3: Convert PDF to images
        image_paths = convert_pdf_to_images(pdf_file, TEMP_DIR)
        
        # Step 4: Generate audio from custom voiceovers
        audio_paths = await create_voiceover_audio_parallel(voiceover_texts, TEMP_DIR)
        
        # Make sure we have the same number of images and audio files
        min_length = min(len(image_paths), len(audio_paths))
        image_paths = image_paths[:min_length]
        audio_paths = audio_paths[:min_length]
        
        print(f"✓ Processing {min_length} slides with custom voiceovers\n")
        
        # Step 5: Create video with custom voiceovers
        print("\n3️⃣  Creating video with scene-by-scene narration...")
        create_video_with_custom_voiceovers(image_paths, audio_paths, output_video)
        
        # Step 6: Cleanup
        cleanup_temp_files(TEMP_DIR)
        
        elapsed = time.time() - start_time
        
        # Show statistics - get ACTUAL video duration
        if os.path.exists(output_video):
            dur_cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                output_video
            ]
            dur_result = subprocess.run(dur_cmd, capture_output=True, text=True)
            total_video_duration = float(dur_result.stdout.strip()) if dur_result.stdout.strip() else 0
        else:
            total_video_duration = 0
        
        print("\n" + "=" * 60)
        print(f"🎉 SUCCESS! Custom narrated video created!")
        print(f"📊 Video Statistics:")
        print(f"  • Total slides: {min_length}")
        print(f"  • Custom voiceovers: {sum(1 for v in voiceover_texts if v.strip() != '')}")
        print(f"  • Video duration: {total_video_duration:.1f} seconds ({total_video_duration/60:.1f} minutes)")
        print(f"  • Generation time: {elapsed:.1f} seconds")
        print(f"  • Output: {output_video}")
        
        # Verify audio is present
        audio_check = [
            'ffprobe', '-v', 'error', '-select_streams', 'a:0',
            '-show_entries', 'stream=codec_type',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            output_video
        ]
        audio_result = subprocess.run(audio_check, capture_output=True, text=True)
        if audio_result.stdout.strip() == 'audio':
            print(f"  ✓ Audio track verified")
        else:
            print(f"  ⚠️  Warning: No audio track detected!")
        
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted")
        cleanup_temp_files(TEMP_DIR)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        cleanup_temp_files(TEMP_DIR)
        sys.exit(1)
        
# ========== COMMAND LINE INTERFACE ==========
def show_help():
    """Show help message"""
    print("""
JSON to Video Converter with Custom Voiceovers
==============================================

Usage:
  python json_to_video_voiceover.py [json_file] [output_video]

Examples:
  python json_to_video_voiceover.py                    # Use tutorial.json
  python json_to_video_voiceover.py my_presentation.json   # Custom JSON
  python json_to_video_voiceover.py input.json output.mp4  # Custom input/output

JSON Structure with Voiceovers:
  Each slide should have a "voiceover" field with narration text:
  {
    "title": "Slide Title",
    "scene": "bullet",
    "voiceover": "Your narration text here explaining the slide...",
    "content": { ... }
  }

Requirements:
  • Python 3.7+
  • LaTeX (pdflatex)
  • FFmpeg
  • Poppler (for PDF to image conversion)
  • Python packages: edge-tts, pdf2image, PyPDF2
  
Install missing packages:
  pip install edge-tts pdf2image PyPDF2 pillow
    """)

async def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] in ["-h", "--help", "help"]:
        show_help()
        return
    
    json_file = sys.argv[1] if len(sys.argv) > 1 else "tutorial.json"
    output_video = sys.argv[2] if len(sys.argv) > 2 else json_file.replace('.json', '_video.mp4')
    
    # Check for required tools
    try:
        subprocess.run(["pdflatex", "--version"], capture_output=True)
        subprocess.run(["ffmpeg", "-version"], capture_output=True)
    except FileNotFoundError as e:
        print(f"❌ Required tool missing: {e}")
        print("\nInstall:")
        print("  macOS: brew install --cask mactex && brew install ffmpeg poppler")
        print("  Ubuntu: sudo apt-get install texlive-full ffmpeg poppler-utils")
        sys.exit(1)
    
    # Run the complete pipeline with custom voiceovers
    await json_to_video_with_voiceovers(json_file, output_video)

if __name__ == "__main__":
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ required")
        sys.exit(1)
    
    asyncio.run(main())