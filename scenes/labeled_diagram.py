# Source Generated with Decompyle++
# File: labeled_diagram.cpython-312.pyc (Python 3.12)

'''
Scene 43: Labeled Diagram (Callouts)
Displays a central image with TikZ callouts (labels and arrows).
'''
from typing import Dict, List, Any

def generate_labeled_diagram(slide = None):
    '''Generate Labeled Diagram scene.'''
    data = slide.get('content', { })
    image_path = data.get('image', '')
    labels = data.get('labels', [])
    content = [
        '\\begin{center}']
    if image_path:
        safe_path = image_path.replace('\\', '/')
        content.append('\\begin{adjustbox}{max width=0.9\\textwidth, max height=0.75\\textheight, keepaspectratio, margin=0.5cm}')
        content.append('\\begin{tikzpicture}[remember picture]')
        content.append(f'''  \\node[anchor=south west, inner sep=0] (image) at (0,0) {{\\includegraphics[width=12cm, height=8cm, keepaspectratio]{{{safe_path}}}}};''')
        content.append('  \\begin{scope}[x={(image.south east)}, y={(image.north west)}]')
        for i, label in enumerate(labels):
            if isinstance(label, str):
                label = {
                    'text': label,
                    'x': round(0.15 + (i % 3) * 0.35, 2),
                    'y': round(0.75 - (i // 3) * 0.35, 2),
                    'anchor': 'center' }
            text = label.get('text', '')
            x = label.get('x', 0.5)
            y = label.get('y', 0.5)
            anchor = label.get('anchor', 'center')
            safe_text = text.replace('&', '\\&').replace('%', '\\%').replace('#', '\\#')
            content.append(f'''    \\draw[ultra thick, white, -stealth, drop shadow] ({x},{y}+0.08) -- ({x},{y});''')
            content.append(f'''    \\node[anchor={anchor}, fill=white, fill opacity=0.85, text opacity=1, rounded corners=3pt, inner sep=4pt, font=\\small\\sffamily\\bfseries] at ({x},{y}+0.09) {{{safe_text}}};''')
        content.append('  \\end{scope}')
        content.append('\\end{tikzpicture}')
        content.append('\\end{adjustbox}')
    else:
        image_keyword = data.get('image_keyword', 'Unspecified')
        content.append('\\textcolor{gray}{\\textit{[Labeled Diagram Placeholder: ' + image_keyword + ']}}')
    content.append('\\end{center}')
    return content

