# Source Generated with Decompyle++
# File: venn_diagram.cpython-312.pyc (Python 3.12)

'''
Scene 26: Venn Diagram
A 3-circle overlapping Venn diagram using TikZ.
Includes a central intersection text and labels for each primary circle.
'''
from typing import Dict, List, Any

def generate_venn_diagram(slide = None):
    '''Generate Venn diagram scene with optimized text fit and padding.'''
    data = slide.get('content', { })
    center_text = data.get('center', 'Intersection')
    circles = data.get('circles', [
        'Category A',
        'Category B',
        'Category C'])
    if len(circles) < 3:
        circles.append(f'''Category {len(circles) + 1}''')
        if len(circles) < 3:
            continue
    
    def get_style(text = None, is_center = None):
        length = len(text)
        if is_center:
            if length > 24:
                fs = '\\scriptsize'
            elif length > 18:
                fs = '\\footnotesize'
            elif length > 12:
                fs = '\\small'
            elif length > 6:
                fs = '\\normalsize'
            else:
                fs = '\\large'
            width = '2.8cm'
        elif length > 30:
            fs = '\\tiny'
        elif length > 20:
            fs = '\\scriptsize'
        elif length > 12:
            fs = '\\footnotesize'
        elif length > 6:
            fs = '\\small'
        else:
            fs = '\\normalsize'
        width = '2.4cm'
        return f'''font={fs}\\bfseries, text width={width}, align=center, text opacity=1'''

    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[very thick, fill opacity=0.3]')
    content.append('  \\filldraw[red!55] (90:1.2) circle (2);')
    content.append('  \\filldraw[green!55] (210:1.2) circle (2);')
    content.append('  \\filldraw[blue!55] (330:1.2) circle (2);')
    angles = [
        90,
        210,
        330]
    for i in range(3):
        style = get_style(circles[i])
        content.append(f'''  \\node [{style}] at ({angles[i]}:2.4) {{{circles[i]}}};''')
    center_style = get_style(center_text, is_center = True)
    content.append(f'''  \\node [{center_style}] at (0,0) {{{center_text}}};''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

