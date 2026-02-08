import json
import subprocess
import os
import platform

# The JSON structure representing the family tree
family_data = {
    "parents": {
        "father": "Jim",
        "mother": "Jane"
    },
    "children": [
        {
            "name": "Alfred",
            "gender": "man",
            "grandchildren": [
                {"name": "Joe", "gender": "man"},
                {"name": "Heather", "gender": "woman"},
                {"name": "Barbara", "gender": "woman"}
            ]
        },
        {
            "name": "Berta",
            "gender": "woman",
            "grandchildren": [
                {"name": "Howard", "gender": "man"}
            ]
        },
        {"name": "Charles", "gender": "man"},
        {
            "name": "Doris",
            "gender": "woman",
            "grandchildren": [
                {"name": "Nick", "gender": "man"},
                {"name": "Liz", "gender": "woman"}
            ]
        }
    ]
}

def generate_tikz_tree(data):
    """
    Translates the family JSON data into TikZ code.
    """
    father = data["parents"]["father"]
    mother = data["parents"]["mother"]
    
    # Header coordinate and parent nodes
    tikz = rf"""\coordinate
      child[grow=left] {{node[man,anchor=east]{{{father}}}}}
      child[grow=right] {{node[woman,anchor=west]{{{mother}}}}}
      child[grow=down,level distance=0ex] [edge from parent fork down]
"""
    
    # Children loop
    for child in data["children"]:
        name = child["name"]
        gender = child.get("gender", "man") # fallback to man
        grandchildren = child.get("grandchildren", [])
        
        child_str = f"    child{{node[{gender}] {{{name}}}"
        
        if grandchildren:
            # Grandchildren use specific distances (first, second, third)
            distances = ["first", "second", "third", "fourth", "fifth"] # template defines up to third
            for i, gc in enumerate(grandchildren):
                dist = distances[i] if i < len(distances) else "third"
                gc_name = gc["name"]
                gc_gender = gc.get("gender", "man")
                child_str += f"\n      child[grandchild,{dist}] {{node[{gc_gender}]{{{gc_name}}}}}"
        
        child_str += "}"
        tikz += child_str + "\n"
    
    return tikz + ";"

def generate_latex(data):
    """
    Generates the full LaTeX document string.
    """
    tikz_tree = generate_tikz_tree(data)
    
    latex_template = r"""\documentclass{article}
\usepackage{tikz}
\usepackage[active,tightpage]{preview}
\PreviewEnvironment{tikzpicture}
\setlength\PreviewBorder{5pt}%

\usetikzlibrary{trees}
\begin{document}
\begin{tikzpicture}[
  man/.style={rectangle,draw,fill=blue!20},
  woman/.style={rectangle,draw,fill=red!20,rounded corners=.8ex},
  grandchild/.style={grow=down,xshift=1em,anchor=west,
    edge from parent path={(\tikzparentnode.south) |- (\tikzchildnode.west)}},
  first/.style={level distance=6ex},
  second/.style={level distance=12ex},
  third/.style={level distance=18ex},
  fourth/.style={level distance=24ex},
  fifth/.style={level distance=30ex},
  level 1/.style={sibling distance=5em}]
    % Tree content
    @@TREE@@
\end{tikzpicture}
\end{document}
"""
    return latex_template.replace("@@TREE@@", tikz_tree)

def main():
    # 1. Generate LaTeX content
    latex_content = generate_latex(family_data)
    
    # 2. Write to .tex file
    tex_filename = "family_tree.tex"
    pdf_filename = "family_tree.pdf"
    
    with open(tex_filename, "w") as f:
        f.write(latex_content)
    
    print("-" * 20)
    print(f"Generated {tex_filename}:")
    # print(latex_content)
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
