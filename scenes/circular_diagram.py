# Source Generated with Decompyle++
# File: circular_diagram.cpython-312.pyc (Python 3.12)

'''
Scene 10: Circular Diagram
Four-item circular diagram using tikz-cd
'''
from typing import Dict, List

def generate_circular_diagram(slide = None):
    '''Generate circular diagram scene with 4 labels.'''
    data = slide.get('content', { })
    labels = data.get('labels', [])
    content = []
    if labels or len(labels) != 4:
        content.append('\\begin{center}')
        content.append('\\textit{Circular diagram requires exactly 4 labels}')
        content.append('\\end{center}')
        return content
    None.extend([
        '\\begin{center}',
        '\\begin{tikzcd}',
        f'''{labels[0]} \\arrow[d]              & {labels[1]}  \\arrow[l, bend right] \\\\''',
        f'''{labels[2]} \\arrow[r, bend right] & {labels[3]} \\arrow[u]''',
        '\\end{tikzcd}',
        '\\end{center}'])
    return content

