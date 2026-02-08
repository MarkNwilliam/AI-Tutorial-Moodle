# Source Generated with Decompyle++
# File: full_mindmap.cpython-312.pyc (Python 3.12)

'''
Scene 21: Full Mindmap
Supports multi-level mind maps with custom colors and angles for each branch.
Based on the TikZ mindmap library.
'''
from typing import Dict, List, Any

def generate_full_mindmap(slide = None):
    '''Generate full multi-level mindmap scene.'''
    data = slide.get('content', { })
    root = data.get('root', 'Root')
    children = data.get('children', [])
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('  mindmap,')
    content.append('  text = white,')
    content.append('  concept color = blue!50,')
    content.append('  nodes = {concept},')
    content.append('  root/.append style = {')
    content.append('    font = \\Huge\\sffamily\\bfseries')
    content.append('  },')
    content.append('  level 1 concept/.append style = {')
    content.append('    font = \\Large\\sffamily,')
    content.append('    sibling angle = 90')
    content.append('  },')
    content.append('  level 2 concept/.append style = {')
    content.append('    font = \\normalsize\\sffamily')
    content.append('  }')
    content.append(']')
    children_latex = ''
    for child in children:
        child_text = child.get('text', '')
        child_color = child.get('color', 'blue')
        child_angle = child.get('angle', 0)
        grandchildren = child.get('grandchildren', [])
        children_latex += f'''  child [concept color={child_color}] {{\n'''
        children_latex += f'''    node {{{child_text}}} [clockwise from={child_angle}]\n'''
        for grandchild in grandchildren:
            children_latex += f'''    child {{ node {{{grandchild}}} }}\n'''
        children_latex += '  }\n'
    content.append(f'''\\node [root] {{{root}}} [clockwise from=0]''')
    content.append(children_latex + ';')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

