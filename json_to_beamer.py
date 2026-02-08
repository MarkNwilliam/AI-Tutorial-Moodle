import json
import os
import subprocess

def json_to_beamer(json_file="tutorial.json", output_tex="presentation.tex", compile_pdf=True):
    """SIMPLE WORKING VERSION"""
    print(f"📄 Converting {json_file} to Beamer...")
    
    if not os.path.exists(json_file):
        print(f"❌ JSON file not found: {json_file}")
        return None
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    # Get basic info
    title = data.get('title', 'Tutorial') if isinstance(data, dict) else 'Tutorial'
    author = data.get('author', 'Author') if isinstance(data, dict) else 'Author'
    
    # Start LaTeX
    latex = f"""\\documentclass[11pt]{{beamer}}
\\usetheme{{Madrid}}
\\title{{{title}}}
\\author{{{author}}}
\\date{{\\today}}
\\begin{{document}}
\\begin{{frame}}
\\titlepage
\\end{{frame}}
"""
    
    # Add content - SAFE VERSION
    if isinstance(data, dict) and 'sections' in data:
        sections = data['sections']
        if isinstance(sections, list):
            for i, section in enumerate(sections):
                if isinstance(section, dict):
                    section_title = section.get('title', f'Section {i+1}')
                    latex += f"\\section{{{section_title}}}\n"
                    
                    if 'slides' in section:
                        slides = section['slides']
                        if isinstance(slides, list):
                            for j, slide in enumerate(slides):
                                if isinstance(slide, dict):
                                    slide_title = slide.get('title', f'Slide {j+1}')
                                    latex += f"""\\begin{{frame}}
\\frametitle{{{slide_title}}}
Slide content here
\\end{{frame}}
"""
    
    # End document
    latex += "\\end{document}"
    
    # Save
    with open(output_tex, 'w') as f:
        f.write(latex)
    
    print(f"✅ LaTeX saved: {output_tex}")
    
    # Compile PDF
    if compile_pdf:
        for _ in range(2):
            subprocess.run(['pdflatex', '-interaction=nonstopmode', output_tex], 
                         capture_output=True)
        
        pdf_file = output_tex.replace('.tex', '.pdf')
        if os.path.exists(pdf_file):
            print(f"✅ PDF created: {pdf_file}")
            return pdf_file
    
    return output_tex

def compile_latex(tex_file):
    """Simple compile"""
    for _ in range(2):
        subprocess.run(['pdflatex', '-interaction=nonstopmode', tex_file],
                     capture_output=True)
    
    pdf_file = tex_file.replace('.tex', '.pdf')
    return pdf_file if os.path.exists(pdf_file) else None

if __name__ == "__main__":
    import sys
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    json_to_beamer(*args)
