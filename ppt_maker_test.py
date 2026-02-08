import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

# ========== MAIN CONVERSION FUNCTION ==========
def json_to_beamer(json_file="tutorial.json", output_tex="tutorial.tex", compile_pdf=True):
    """
    Convert JSON tutorial definition to professional Beamer slides with 7 scene types
    """
    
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
    """
    Create a single slide from JSON definition
    Supports 7 scene types with scalable content
    """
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
    elif scene_type == "bullet":
        content.extend(create_bullet_scene(slide))
    elif scene_type == "explainer":
        content.extend(create_explainer_scene(slide))
    else:
        # Fallback to basic text
        content.extend(create_bullet_scene(slide))
    
    # End frame
    content.append(r"\end{frame}")
    content.append("")
    
    return content

# ========== SCENE TYPE 1: INTRO SCENE ==========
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

# ========== SCENE TYPE 2: CODE SCENE ==========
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

# ========== SCENE TYPE 3: FORMULA SCENE ==========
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

# ========== SCENE TYPE 4: MATH SCENE ==========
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

# ========== SCENE TYPE 5: COMPARISON SCENE ==========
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

# ========== SCENE TYPE 6: BULLET SCENE ==========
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

# ========== SCENE TYPE 7: EXPLAINER SCENE ==========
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

def create_example_json(json_file="tutorial.json"):
    """Create example JSON with all 7 scene types"""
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
                        "voiceover": "Welcome to our comprehensive Python programming tutorial. In this session, we'll take you from zero to hero in Python development.",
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
                    }
                ]
            },
            {
                "title": "Basic Concepts",
                "slides": [
                    {
                        "title": "Your First Python Program",
                        "scene": "code",
                        "voiceover": "Let's start with your first Python program. Here we see the classic Hello World, variable declarations, string formatting, and basic mathematical calculations. Notice how clean and readable the syntax is.",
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
                        "voiceover": "Python has several built-in data types. Basic types include integers, floats, strings, and booleans. Collection types include lists, tuples, dictionaries, and sets. Each serves a specific purpose in your programs.",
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
                                        "dict: \\{'key': 'value'\\}",
                                        "set: \\{1, 2, 3\\}"
                                    ]
                                }
                            ]
                        }
                    }
                ]
            },
            {
                "title": "Mathematical Concepts",
                "slides": [
                    {
                        "title": "Important Formulas",
                        "scene": "formula",
                        "voiceover": "Python can handle complex mathematical formulas. Here we see Einstein's famous energy-mass equivalence equation and the Pythagorean theorem, which describes the relationship between sides of a right triangle.",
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
                        "title": "Calculus in Python",
                        "scene": "math",
                        "voiceover": "Python's SymPy library can perform symbolic mathematics including derivatives, integrals, and limits. These are fundamental operations in calculus that Python can handle with ease.",
                        "content": {
                            "equations": [
                                r"\frac{d}{dx}(x^n) = nx^{n-1}",
                                r"\int x^n \, dx = \frac{x^{n+1}}{n+1} + C",
                                r"\lim_{x \to \infty} \frac{1}{x} = 0"
                            ],
                            "explanation": "Python's SymPy library can perform symbolic mathematics including derivatives, integrals, and limits."
                        }
                    }
                ]
            },
            {
                "title": "Algorithm Analysis",
                "slides": [
                    {
                        "title": "Algorithm Complexity Comparison",
                        "scene": "comparison",
                        "voiceover": "Understanding algorithm complexity is crucial for writing efficient code. This table compares common sorting and searching algorithms by their time and space complexity in best, average, and worst cases.",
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
    
    print(f"✓ Example JSON created: {json_file}")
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
                print("=" * 70)
                # Print more detailed error info
                if result.stdout:
                    # Extract error lines from output
                    lines = result.stdout.split('\n')
                    for j, line in enumerate(lines):
                        if '!' in line or 'Error' in line or 'error' in line:
                            # Print context around error
                            start = max(0, j-2)
                            end = min(len(lines), j+5)
                            print('\n'.join(lines[start:end]))
                            print()
                            break
                
                if result.stderr:
                    print("STDERR:", result.stderr[:1000])
                
                print("=" * 70)
                
                # Check if PDF was still created despite errors
                pdf_file = tex_file.replace('.tex', '.pdf')
                if os.path.exists(pdf_file):
                    print(f"⚠️  PDF was created despite errors: {pdf_file}")
                    return True
                
                # Don't continue to second run if first failed badly
                if i == 0:
                    print("Attempting second compilation run...")
                    continue
                else:
                    return False
        
        pdf_file = tex_file.replace('.tex', '.pdf')
        if os.path.exists(pdf_file):
            print(f"✓ PDF created successfully: {pdf_file}")
            print(f"  Size: {os.path.getsize(pdf_file) / 1024:.1f} KB")
            
            # Clean up auxiliary files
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

# ========== VIDEO GENERATION ==========

def pdf_to_images(pdf_file, output_dir="slides_images", dpi=150):
    """Convert PDF slides to individual images"""
    print(f"\n📸 Converting PDF to images...")
    start = time.time()
    
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # Use pdftoppm (from poppler-utils)
        result = subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), pdf_file, f"{output_dir}/slide"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"✗ Error: {result.stderr}")
            return []
        
        # Get list of generated images
        images = sorted([f for f in os.listdir(output_dir) if f.endswith('.png')])
        
        elapsed = time.time() - start
        print(f"✓ Generated {len(images)} images in {elapsed:.2f}s")
        
        return [os.path.join(output_dir, img) for img in images]
        
    except FileNotFoundError:
        print("✗ pdftoppm not found. Install poppler-utils:")
        print("  macOS: brew install poppler")
        print("  Ubuntu: sudo apt-get install poppler-utils")
        print("  Windows: Download from poppler website")
        return []

def generate_voiceover(text, output_file, voice="alloy", speed=1.0):
    """Generate voiceover using OpenAI TTS"""
    try:
        from openai import OpenAI
        client = OpenAI()
        
        response = client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text,
            speed=speed
        )
        
        response.stream_to_file(output_file)
        return True
        
    except ImportError:
        print("✗ OpenAI package not installed. Run: pip install openai")
        return False
    except Exception as e:
        print(f"✗ TTS error: {e}")
        return False

def get_audio_duration(audio_file):
    """Get duration of audio file in seconds"""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", 
             "-of", "default=noprint_wrappers=1:nokey=1", audio_file],
            capture_output=True,
            text=True
        )
        return float(result.stdout.strip())
    except:
        return 5.0  # Default 5 seconds if can't determine

def create_video_from_slides(json_file="tutorial.json", pdf_file="tutorial.pdf", 
                             output_video="tutorial.mp4", voice="alloy", fps=30):
    """
    Create video with voiceovers from slides
    """
    print("\n" + "="*70)
    print("🎬 VIDEO GENERATION STARTING")
    print("="*70)
    
    total_start = time.time()
    
    # Load JSON to get voiceovers
    if not os.path.exists(json_file):
        print(f"✗ JSON file not found: {json_file}")
        return None
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    # Convert PDF to images
    step_start = time.time()
    images = pdf_to_images(pdf_file)
    if not images:
        return None
    print(f"  ⏱️  Step time: {time.time() - step_start:.2f}s")
    
    # Create temp directory for audio
    audio_dir = "temp_audio"
    os.makedirs(audio_dir, exist_ok=True)
    
    # Generate voiceovers for each slide
    print(f"\n🎙️  Generating voiceovers...")
    step_start = time.time()
    
    slide_info = []
    slide_idx = 2  # Start from slide 2 (skip title and outline)
    
    # Add title slide (no voiceover)
    slide_info.append({
        "image": images[0],
        "audio": None,
        "duration": 3.0
    })
    
    # Add outline slide (no voiceover)
    slide_info.append({
        "image": images[1],
        "audio": None,
        "duration": 2.0
    })
    
    # Process content slides
    for section in data["sections"]:
        for slide in section["slides"]:
            if slide_idx >= len(images):
                break
                
            voiceover = slide.get("voiceover", "")
            
            if voiceover:
                audio_file = os.path.join(audio_dir, f"audio_{slide_idx}.mp3")
                if generate_voiceover(voiceover, audio_file, voice=voice):
                    duration = get_audio_duration(audio_file)
                    slide_info.append({
                        "image": images[slide_idx],
                        "audio": audio_file,
                        "duration": duration
                    })
                    print(f"  ✓ Slide {slide_idx}: {duration:.1f}s")
                else:
                    slide_info.append({
                        "image": images[slide_idx],
                        "audio": None,
                        "duration": 5.0
                    })
            else:
                slide_info.append({
                    "image": images[slide_idx],
                    "audio": None,
                    "duration": 5.0
                })
            
            slide_idx += 1
    
    # Add remaining slides (summary, thank you)
    while slide_idx < len(images):
        slide_info.append({
            "image": images[slide_idx],
            "audio": None,
            "duration": 3.0
        })
        slide_idx += 1
    
    print(f"  ⏱️  Voiceover generation: {time.time() - step_start:.2f}s")
    
    # Create video using FFmpeg
    print(f"\n🎥 Creating video...")
    step_start = time.time()
    
    concat_file = "temp_concat.txt"
    with open(concat_file, 'w') as f:
        for i, info in enumerate(slide_info):
            f.write(f"file '{info['image']}'\n")
            f.write(f"duration {info['duration']}\n")
        # Add last image one more time for FFmpeg
        f.write(f"file '{slide_info[-1]['image']}'\n")
    
    # Create video from images
    temp_video = "temp_video.mp4"
    result = subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_file,
        "-vf", f"fps={fps},format=yuv420p",
        "-c:v", "libx264", "-crf", "23",
        temp_video
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"✗ Video creation failed: {result.stderr[:200]}")
        return None
    
    # Merge audio tracks
    audio_files = [info["audio"] for info in slide_info if info["audio"]]
    
    if audio_files:
        # Create silence audio for slides without voiceover
        full_audio = "temp_full_audio.mp3"
        
        # Build complex filter for audio timing
        filter_parts = []
        input_parts = ["-i", temp_video]
        
        for i, info in enumerate(slide_info):
            if info["audio"]:
                input_parts.extend(["-i", info["audio"]])
        
        # Concatenate all audio with proper delays
        audio_idx = 1
        delay = 0
        adelay_filters = []
        
        for info in slide_info:
            if info["audio"]:
                adelay_filters.append(f"[{audio_idx}]adelay={int(delay*1000)}|{int(delay*1000)}[a{audio_idx}]")
                audio_idx += 1
            delay += info["duration"] * 1000
        
        # Mix all delayed audio
        if adelay_filters:
            filter_complex = ";".join(adelay_filters)
            amix_inputs = "".join([f"[a{i}]" for i in range(1, audio_idx)])
            filter_complex += f";{amix_inputs}amix=inputs={audio_idx-1}:duration=longest[aout]"
            
            result = subprocess.run([
                "ffmpeg", "-y", *input_parts,
                "-filter_complex", filter_complex,
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                output_video
            ], capture_output=True, text=True)
        else:
            # No audio, just copy video
            os.rename(temp_video, output_video)
    else:
        # No voiceovers, just rename temp video
        os.rename(temp_video, output_video)
    
    print(f"  ⏱️  Video creation: {time.time() - step_start:.2f}s")
    
    # Cleanup
    if os.path.exists(concat_file):
        os.remove(concat_file)
    if os.path.exists(temp_video) and os.path.exists(output_video):
        os.remove(temp_video)
    
    # Calculate total time
    total_time = time.time() - total_start
    video_duration = sum(info["duration"] for info in slide_info)
    
    print("\n" + "="*70)
    print("✅ VIDEO GENERATION COMPLETE!")
    print("="*70)
    print(f"📊 Statistics:")
    print(f"   • Total slides: {len(slide_info)}")
    print(f"   • Voiceovers: {len([i for i in slide_info if i['audio']])}")
    print(f"   • Video duration: {video_duration:.1f}s")
    print(f"   • Generation time: {total_time:.2f}s")
    print(f"   • Output: {output_video}")
    
    if total_time < 30:
        print(f"   🎯 TARGET MET! (< 30s)")
    else:
        print(f"   ⚠️  Exceeded target by {total_time - 30:.2f}s")
    
    return output_video

# ========== MAIN ==========
if __name__ == "__main__":
    import sys
    
    # Parse arguments
    mode = "pdf"  # Default mode
    if len(sys.argv) > 1 and sys.argv[1] == "video":
        mode = "video"
    
    json_file = sys.argv[2] if len(sys.argv) > 2 else "tutorial.json"
    
    print("=" * 70)
    print(" JSON → Beamer Slides + Video Generator (7 Scene Types)")
    print("=" * 70)
    print("\nScene Types:")
    print("  1. intro       - Title/introduction slides")
    print("  2. code        - Code listings with syntax highlighting")
    print("  3. formula     - Mathematical formulas with labels")
    print("  4. math        - Aligned equations with explanations")
    print("  5. comparison  - Tables for comparisons")
    print("  6. bullet      - Bullet point lists")
    print("  7. explainer   - Two-column explanations with visuals")
    print("")
    
    # Start total timer
    total_start = time.time()
    
    if mode == "video":
        print("🎬 MODE: Full video generation with voiceovers")
        print("")
        
        # Generate PDF first
        output_tex = json_file.replace('.json', '.tex')
        pdf_file = json_file.replace('.json', '.pdf')
        output_video = json_file.replace('.json', '.mp4')
        
        tex_file = json_to_beamer(json_file, output_tex, compile_pdf=True)
        
        if os.path.exists(pdf_file):
            create_video_from_slides(json_file, pdf_file, output_video)
        
    else:
        print("📄 MODE: PDF generation only")
        print("         (Use 'python script.py video' for video generation)")
        print("")
        
        output_tex = json_file.replace('.json', '.tex')
        tex_file = json_to_beamer(json_file, output_tex, compile_pdf=True)
    
    total_time = time.time() - total_start
    
    print("\n" + "="*70)
    print(f"⏱️  TOTAL TIME: {total_time:.2f}s")
    print("="*70)