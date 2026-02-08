import json
import subprocess
import os
import platform
import urllib.parse
import time
import requests

# Re-using logic from the image_scenes script provided by the user
# For brevity, I will implement a simplified version of the download loop 
# that can be expanded or replaced with an import if the file is available.

IMAGE_DIR = "downloaded_images"
os.makedirs(IMAGE_DIR, exist_ok=True)

def download_wikimedia_image(keyword):
    """Search and download an image from Wikimedia Commons"""
    print(f"  🔍 Searching for image: {keyword}")
    search_url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": keyword,
        "srnamespace": 6,
        "srlimit": 1
    }
    
    try:
        headers = {"User-Agent": "PosterGenerator/1.0"}
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if "query" in data and "search" in data["query"] and data["query"]["search"]:
            file_title = data["query"]["search"][0]["title"]
            
            # Get real URL
            url_params = {
                "action": "query",
                "format": "json",
                "titles": file_title,
                "prop": "imageinfo",
                "iiprop": "url"
            }
            img_response = requests.get(search_url, params=url_params, headers=headers, timeout=10)
            img_data = img_response.json()
            
            pages = img_data.get("query", {}).get("pages", {})
            for page_id, page_data in pages.items():
                if "imageinfo" in page_data and page_data["imageinfo"]:
                    image_url = page_data["imageinfo"][0]["url"]
                    
                    # Download
                    extension = os.path.splitext(image_url)[1].lower()
                    # Clean filename
                    safe_name = "".join([c if c.isalnum() else "_" for c in keyword]).strip("_")
                    filename = f"{safe_name}{extension}"
                    filepath = os.path.join(IMAGE_DIR, filename)
                    
                    print(f"    📥 Downloading {image_url}...")
                    content = requests.get(image_url, headers=headers, timeout=20).content
                    with open(filepath, "wb") as f:
                        f.write(content)
                    return filepath
    except Exception as e:
        print(f"    ❌ Error downloading {keyword}: {e}")
    
    return None

# The JSON structure representing the poster content
poster_data = {
    "title": "The Evolution of Neural Networks",
    "author": "Antigravity AI",
    "school": "DeepMind Advanced Coding Lab",
    "email": "antigravity@deepmind.com",
    "supervisor": "Google DeepMind Team",
    "colors": {
        "primary": "008080", # Teal
        "secondary": "00FFFF" # Cyan
    },
    "introduction": "This poster explores the history and future of neural networks, from the early Perceptron to modern Transformer architectures.",
    "boxes": [
        {
            "id": "subtopic1",
            "title": "The Perceptron",
            "column": 0,
            "below": "introduction",
            "span": 1,
            "content": "Proposed in 1958 by Frank Rosenblatt, the Perceptron was the first step toward artificial neural networks. It was a simple linear classifier.",
            "image_keyword": "Perceptron",
            "height_fix": "4.2cm"
        },
        {
            "id": "subtopic2",
            "title": "Backpropagation",
            "column": 0,
            "below": "subtopic1",
            "span": 1,
            "content": "In the 1980s, the rediscovery of backpropagation allowed training multi-layer networks, leading to a new era of AI research.",
            "image_keyword": "Neural Network Diagram",
            "height_fix": "5cm"
        },
        {
            "id": "subtopic3",
            "title": "Modern Architectures",
            "column": 1,
            "below": "introduction",
            "span": 2,
            "image_keyword": "Transformer Architecture",
            "sections": [
                {
                    "title": "Convolutional Neural Networks (CNNs)",
                    "text": "Revolutionized computer vision through shared weights and pooling layers.",
                    "image_keyword": "Convolutional Neural Network"
                },
                {
                    "title": "Transformers",
                    "text": "Introduced attention mechanisms, enabling models like GPT to process entire sequences at once.",
                    "image_keyword": "Robot Artificial Intelligence"
                }
            ],
            "height_fix": "6.6cm"
        },
        {
            "id": "topicoverview",
            "title": "Training Progress",
            "column": 0,
            "span": 3,
            "below": "subtopic2",
            "images": ["Loss Curve", "Accuracy Graph"]
        }
    ],
    "conclusion": "Neural networks continue to evolve, moving towards more efficient, robust, and interpretable models for real-world applications.",
    "qr_label": "Watch the Demo"
}

def escape_latex(text):
    """Simple escape for LaTeX special characters"""
    replacements = {
        "&": "\\&",
        "%": "\\%",
        "$": "\\$",
        "#": "\\#",
        "_": "\\_",
        "{": "\\{",
        "}": "\\}",
        "~": "\\textasciitilde{}",
        "^": "\\textasciicircum{}",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

def generate_latex(data):
    """Assemble the LaTeX code using the baposter template"""
    
    # Header logic
    title = escape_latex(data["title"])
    author = escape_latex(data["author"])
    school = escape_latex(data["school"])
    email = escape_latex(data["email"])
    supervisor = escape_latex(data["supervisor"])
    c1 = data["colors"]["secondary"]
    c2 = data["colors"]["primary"]

    # Box Generation
    boxes_tex = ""
    
    # Introduction Box
    intro_text = escape_latex(data["introduction"])
    boxes_tex += rf"""\headerbox{{Introduction}}{{name=introduction,column=0,row=0, span=3}}{{
{intro_text}
\vspace{{1cm}}
}}
"""

    # Other Boxes
    for box in data["boxes"]:
        b_id = box["id"]
        b_title = escape_latex(box["title"])
        b_col = box["column"]
        b_span = box["span"]
        b_below = box.get("below", "")
        b_row = box.get("row", "")
        
        pos = f"name={b_id},column={b_col},span={b_span}"
        if b_below: pos += f",below={b_below}"
        if b_row: pos += f",row={b_row}"
        
        content_parts = []
        
        # Simple content
        if "content" in box:
            content_parts.append(escape_latex(box["content"]))
            
        # Image keywords
        if "image_keyword" in box:
            img_path = download_wikimedia_image(box["image_keyword"])
            if img_path:
                content_parts.append(rf"\begin{{center}}\includegraphics[width=.8\linewidth]{{{img_path}}}\end{{center}}")
        
        # Subsections
        if "sections" in box:
            for sec in box["sections"]:
                content_parts.append(rf"\subsubsection*{{{escape_latex(sec['title'])}}}:")
                content_parts.append(escape_latex(sec["text"]))
                if "image_keyword" in sec:
                    s_img = download_wikimedia_image(sec["image_keyword"])
                    if s_img:
                        content_parts.append(rf"\begin{{wrapfigure}}[5]{{r}}{{0.25\textwidth}}\includegraphics[width=.9\linewidth]{{{s_img}}}\end{{wrapfigure}}")
        
        # Multiple images (bottom box)
        if "images" in box:
            img_row = []
            for kw in box["images"]:
                path = download_wikimedia_image(kw)
                if path:
                    img_row.append(rf"\includegraphics[width=0.45\linewidth]{{{path}}}")
            content_parts.append(f"\begin{{center}} {' '.join(img_row)} \end{{center}}")

        # Height fix (optional)
        h_fix = box.get("height_fix", "")
        if h_fix:
            content_parts.append(rf"\vspace{{{h_fix}}}")

        boxes_tex += rf"""\headerbox{{{b_title}}}{{{pos}}}{{
{' '.join(content_parts)}
}}
"""

    # TU Dublin Logo (Keyword: TUDublin)
    logo_path = download_wikimedia_image("TU Dublin")
    logo_tex = rf"\includegraphics[width=.25\linewidth]{{{logo_path}}}" if logo_path else r"\textbf{TU Dublin}"
    qr_lab = escape_latex(data["qr_label"])
    
    boxes_tex += rf"""\headerbox{{Conclusions and Future Work}}{{name=conclusion,column=0,below=topicoverview,span=2,above=bottom}}{{
{conc}
\vspace{{2cm}}
}}

\headerbox{{{qr_lab}}}{{name=qrbox,column=2,below=topicoverview,span=1,above=bottom}}{{
\begin{{center}}
{logo_tex} % Logo 1
\end{{center}}
\vspace{{2cm}}
}}"""

    latex_template = rf"""\documentclass[a0paper,portrait]{{baposter}}

\usepackage{{wrapfig}}
\usepackage{{lmodern}}
\usepackage{{lipsum,graphicx}}
\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}

\selectcolormodel{{cmyk}}

\newcommand{{\compresslist}}{{%
\setlength{{\itemsep}}{{0pt}}%
\setlength{{\parskip}}{{1pt}}%
\setlength{{\parsep}}{{0pt}}%
}}

\begin{{document}}

\definecolor{{Mycolor1}}{{HTML}}{{{c1}}}
\definecolor{{Mycolor2}}{{HTML}}{{{c2}}}

\begin{{poster}}
{{
grid=false,
headerborder=open,
colspacing=1em,
bgColorOne=white,
bgColorTwo=white,
borderColor=Mycolor1,
headerColorOne=Mycolor2,
headerColorTwo=Mycolor2,
headerFontColor=white,
boxColorOne=white,
textborder=rounded,
eyecatcher=false,
headerheight=0.11\textheight,
headershape=rounded,
headershade=plain,
headerfont=\Large\textsf,
linewidth=2pt
}}
{{}}
% TITLE
{{
\textsf{{{title}}}
}}
% AUTHOR
{{\sf\vspace{{0.2em}}\\
{author}\\
\small{{ {school} \\
{email} \\
Supervisor: {supervisor}
}}
}}
{{}} % Logo 1
% BOXES
{boxes_tex}

\end{poster}
\end{document}
"""
    return latex_template

def main():
    # 1. Generate LaTeX content
    print("🚀 Starting Poster Generation...")
    latex_content = generate_latex(poster_data)
    
    # 2. Write to .tex file
    tex_filename = "poster.tex"
    pdf_filename = "poster.pdf"
    
    with open(tex_filename, "w") as f:
        f.write(latex_content)
    
    print(f"✅ Generated {tex_filename}")
    
    # 3. Compile to PDF
    try:
        print("🛠️ Compiling LaTeX to PDF (this may take a while for A0)...")
        # Run pdflatex multiple times for cross-references if needed, 
        # but for baposter usually once is enough unless there's dynamic positioning.
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex_filename], check=True, capture_output=True)
        print(f"🎉 Successfully generated {pdf_filename}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during LaTeX compilation:")
        print(e.stderr.decode())
        return
    except FileNotFoundError:
        print("❌ Error: pdflatex not found.")
        return

    # 4. Open the PDF
    if platform.system() == "Darwin":
        subprocess.run(["open", pdf_filename])
    elif platform.system() == "Windows":
        os.startfile(pdf_filename)
    else:
        subprocess.run(["xdg-open", pdf_filename])

if __name__ == "__main__":
    main()
