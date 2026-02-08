import json
import subprocess
import os
import platform

# The JSON structure representing the bar chart data
chart_data = {
    "title": "Contributions per category at LaTeX-Community.org",
    "categories": ["LaTeX", "Tools", "Distributions", "Editors"],
    "series": [
        {
            "name": "Topics",
            "values": [57727, 5672, 2193, 11106]
        },
        {
            "name": "Posts",
            "values": [14320, 1615, 560, 3075]
        }
    ]
}

def generate_latex(data):
    """
    Generates the LaTeX code for a bar chart based on the provided JSON data.
    """
    title = data["title"]
    categories = data["categories"]
    categories_str = ", ".join(categories)
    
    plots = ""
    legend_names = []
    
    for s in data["series"]:
        series_name = s["name"]
        legend_names.append(series_name)
        values = s["values"]
        
        coords = " ".join([f"({val},{cat})" for val, cat in zip(values, categories)])
        plots += f"  \\addplot coordinates {{ {coords} }};\n"
        
    legend_str = ", ".join(legend_names)

    latex_template = r"""% Bar charts
% Author: Stefan Kottwitz
% https://www.packtpub.com/hardware-and-creative/latex-cookbook
\documentclass[border=10pt]{standalone} 
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\begin{document}
\begin{tikzpicture}
  \begin{axis}[title  = {@@TITLE@@},
    xbar,
    y axis line style = { opacity = 0 },
    axis x line       = none,
    tickwidth         = 0pt,
    enlarge y limits  = 0.2,
    enlarge x limits  = 0.02,
    symbolic y coords = {@@CATEGORIES@@},
    nodes near coords,
    ytick             = data,
  ]
@@PLOTS@@
  \legend{@@LEGEND@@}
  \end{axis}
\end{tikzpicture}
\end{document}
"""
    latex_code = latex_template.replace("@@TITLE@@", title)
    latex_code = latex_code.replace("@@CATEGORIES@@", categories_str)
    latex_code = latex_code.replace("@@PLOTS@@", plots)
    latex_code = latex_code.replace("@@LEGEND@@", legend_str)
    
    return latex_code

def main():
    # 1. Generate LaTeX content
    latex_content = generate_latex(chart_data)
    
    # 2. Write to .tex file
    tex_filename = "bar_chart.tex"
    pdf_filename = "bar_chart.pdf"
    
    with open(tex_filename, "w") as f:
        f.write(latex_content)
    
    print("-" * 20)
    print(f"Generated {tex_filename}:")
    print(latex_content)
    print("-" * 20)
    
    # 3. Compile to PDF
    try:
        print("Compiling LaTeX to PDF...")
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", tex_filename], 
            check=True, 
            capture_output=True,
            text=True
        )
        print(f"Successfully generated {pdf_filename}")
    except subprocess.CalledProcessError as e:
        print(f"Error during LaTeX compilation (exit code {e.returncode}):")
        print(e.stdout)
        print(e.stderr)
        return
    except FileNotFoundError:
        print("Error: pdflatex not found. Please ensure TeX Live or MiKTeX is installed.")
        return

    # 4. Open the PDF
    print(f"Opening {pdf_filename}...")
    if platform.system() == "Darwin":       # macOS
        subprocess.run(["open", pdf_filename])
    elif platform.system() == "Windows":    # Windows
        os.startfile(pdf_filename)
    else:                                   # Linux
        subprocess.run(["xdg-open", pdf_filename])

if __name__ == "__main__":
    main()
