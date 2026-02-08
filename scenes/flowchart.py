'''
Scene 6: Simple Flowchart - FITS ON SLIDE
Basic flowchart with nodes and arrows using TikZ that actually fits
'''
from typing import Dict, List

def escape_latex(text = None):
    '''Escape special LaTeX characters.'''
    if text is None: return ""
    replacements = {
        '&': '\\&',
        '%': '\\%',
        '$': '\\$',
        '#': '\\#',
        '_': '\\_',
        '{': '\\{',
        '}': '\\}',
        '~': '\\textasciitilde{}',
        '^': '\\textasciicircum{}' }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def generate_flowchart(slide = None):
    '''
    Generate flowchart scene with TikZ - compact version that fits.
    '''
    data = slide.get('content', { })
    nodes = data.get('nodes', [])
    arrows = data.get('arrows', [])
    content = [
        '\\begin{center}',
        '\\begin{tikzpicture}[',
        '    scale=0.55,',
        '    transform shape,',
        '    node distance=1.8cm,',
        '    box/.style={rectangle, draw=blue!70, line width=1.5pt, fill=blue!15, text width=3.2cm, text centered, minimum height=1.2cm, rounded corners=3pt, font=\\small\\bfseries, inner sep=5pt},',
        '    decision/.style={diamond, draw=orange!70, line width=1.5pt, fill=orange!15, text width=2.2cm, text centered, inner sep=2pt, font=\\small\\bfseries, minimum width=2.8cm, minimum height=2.8cm}',
        ']']
    
    position_map = {
        0: '',
        1: 'below=1.5cm of n0',
        2: 'below=1.8cm of n1',
        3: 'right=3cm of n2',
        4: 'below=1.8cm of n2' 
    }
    
    for i, node in enumerate(nodes):
        node_type = node.get('type', 'box')
        label = escape_latex(node.get('label', ''))
        position = position_map.get(i, node.get('position', ''))
        if i == 0:
            content.append(f'\\node[{node_type}] (n{i}) {{{label}}};')
            continue
        content.append(f'\\node[{node_type}, {position}] (n{i}) {{{label}}};')
        
    if arrows:
        content.append('')
        for arrow in arrows:
            from_node = arrow.get('from', 0)
            to_node = arrow.get('to', 1)
            label = escape_latex(arrow.get('label', ''))
            
            # Special routing logic
            if from_node == 2 and to_node == 3:
                content.append(f'\\draw[->, thick] (n{from_node}.east) -- node[above] {{{label}}} (n{to_node}.west);')
            elif from_node == 3 and to_node == 4:
                content.append(f'\\draw[->, thick] (n{from_node}.south) |- (n{to_node}.east);')
            elif from_node == 2 and to_node == 4:
                content.append(f'\\draw[->, thick] (n{from_node}.south) -- node[left] {{{label}}} (n{to_node}.north);')
            else:
                if label:
                    content.append(f'\\draw[->, thick] (n{from_node}) -- node[right] {{{label}}} (n{to_node});')
                else:
                    content.append(f'\\draw[->, thick] (n{from_node}) -- (n{to_node});')
                    
    content.extend([
        '\\end{tikzpicture}',
        '\\end{center}'])
    return content
