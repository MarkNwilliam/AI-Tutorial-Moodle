# Source Generated with Decompyle++
# File: mindmap_2level.cpython-312.pyc (Python 3.12)

'''
Scene 8: 2-Level Mind Map
Multi-level mindmap using TikZ mindmap library with dynamic spacing
'''
from typing import Dict, List

def generate_2level_mindmap(slide = None):
    '''
    Generate 2-level mindmap scene with TikZ.
    
    Automatically calculates proper spacing angles based on the number
    of grandchildren to prevent overlapping nodes.
    
    Args:
        slide: Dictionary containing:
            - content: Dict with keys:
                - root: str - The central/root concept
                - child: str - The intermediate level concept
                - grandchildren: List[str] - The leaf nodes
    
    Returns:
        List of LaTeX strings forming the mindmap
    
    Example:
        {
            "content": {
                "root": "Lymphocytes",
                "child": "Main Types",
                "grandchildren": [
                    "B-cells (Antibody Producers)",
                    "Helper T-cells (Coordinators)",
                    "Killer T-cells (Cell Destroyers)",
                    "Memory Cells (Record Keepers)"
                ]
            }
        }
    '''
    data = slide.get('content', { })
    root = data.get('root', '')
    child = data.get('child', '')
    grandchildren = data.get('grandchildren', [])
    total_nodes = 2 + len(grandchildren)
    num_grandchildren = len(grandchildren)
    if num_grandchildren > 0:
        grandchild_sibling_angle = 270 / num_grandchildren
    else:
        grandchild_sibling_angle = 90
    if total_nodes > 8:
        scale = 0.55
        root_font = '\\large'
        l1_font = '\\normalsize'
        l2_font = '\\small'
        root_size = '2cm'
        l1_size = '1.5cm'
        l2_size = '1.2cm'
    elif total_nodes > 5:
        scale = 0.65
        root_font = '\\Large'
        l1_font = '\\normalsize'
        l2_font = '\\small'
        root_size = '2cm'
        l1_size = '1.5cm'
        l2_size = '1.2cm'
    else:
        scale = 0.75
        root_font = '\\Large'
        l1_font = '\\normalsize'
        l2_font = '\\small'
        root_size = '2cm'
        l1_size = '1.5cm'
        l2_size = '1.2cm'
    content = [
        '\\begin{center}',
        '\\begin{tikzpicture}[',
        f''' scale={scale},''',
        ' transform shape,',
        ' mindmap,',
        ' text = white,',
        ' concept color = blue!50,',
        ' nodes = {concept},',
        ' root/.append style = {',
        f'''  font = {root_font}\\sffamily\\bfseries,''',
        f'''  minimum size = {root_size}''',
        ' },',
        ' level 1 concept/.append style = {',
        f'''  font = {l1_font}\\sffamily,''',
        '  sibling angle = 90,',
        f'''  minimum size = {l1_size}''',
        ' },',
        ' level 2 concept/.append style = {',
        f'''  font = {l2_font}\\sffamily,''',
        f'''  sibling angle = {grandchild_sibling_angle},''',
        f'''  minimum size = {l2_size},''',
        '  text width = 2.8cm,',
        '  align = center',
        ' }',
        ']',
        '',
        f'''\\node [root] {{{root}}} [clockwise from=0]''',
        'child [concept color=blue] {',
        f''' node {{{child}}} [clockwise from=90]''']
    for grandchild in grandchildren:
        content.append(f'''  child {{ node {{{grandchild}}} }}''')
    content.extend([
        '};',
        '',
        '\\end{tikzpicture}',
        '\\end{center}'])
    return content

