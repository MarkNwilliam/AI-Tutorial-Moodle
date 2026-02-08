# Source Generated with Decompyle++
# File: scenario_tree.cpython-312.pyc (Python 3.12)

'''
Scene 29: Scenario Tree
Generates professional scenario tree diagrams using TikZ.
Features:
- Recursive tree structure (root -> branches -> scenarios)
- Multi-outcome nodes using TikZ rectangle split
- Sloped labels on edges
- Professional shading and styling
'''
from typing import Dict, List, Any

def generate_scenario_node(scenario = None):
    '''Generate a TikZ node with rectangle split for multiple outcomes.'''
    title = scenario.get('scenario_title', 'Scenario')
    outcomes = scenario.get('outcomes', [])
    if not outcomes:
        return f'''node [punkt] {{{title}}}'''
    parts_count = None(outcomes) + 1
    node_content = f'''\\textbf{{{title}}}'''
    part_names = [
        'second',
        'third',
        'fourth',
        'fifth',
        'sixth']
    for idx, outcome in enumerate(outcomes):
        part_name = part_names[idx] if idx < len(part_names) else f'''part{idx + 2}'''
        node_content += f'''\n            \\nodepart{{{part_name}}}\n            {outcome}'''
    return f'''node [punkt, rectangle split, rectangle split parts={parts_count}] {{\n            {node_content}\n        }}'''


def generate_child_nodes(scenarios = None, level = None):
    '''Recursively generate child nodes for all scenarios.'''
    children = []
    for i, scenario in enumerate(scenarios):
        branch_label = scenario.get('branch_label', f'''Path {i + 1}''')
        sub_scenarios = scenario.get('sub_scenarios', [])
        label_position = 'below' if i == 0 else 'above'
        children.append(child)
    return '\n    '.join(children)


def generate_scenario_tree(slide = None):
    '''Generate Scenario Tree scene.'''
    data = slide.get('content', { })
    root_node = data.get('root_node', 'Start')
    scenarios = data.get('scenarios', [])
    children_latex = generate_child_nodes(scenarios)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.98\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('    grow=right,')
    content.append('    level 1/.style={sibling distance=3.8cm, level distance=5.2cm},')
    content.append('    level 2/.style={sibling distance=3.8cm, level distance=6.7cm},')
    content.append('    edge from parent/.style={very thick, draw=blue!40!black!60,')
    content.append('        shorten >=5pt, shorten <=5pt},')
    content.append('    edge from parent path={(\\tikzparentnode.east) -- (\\tikzchildnode.west)},')
    content.append('    kant/.style={text width=2cm, text centered, sloped, font=\\scriptsize},')
    content.append('    every node/.style={text ragged, inner sep=2mm},')
    content.append('    punkt/.style={rectangle, rounded corners, shade, top color=white,')
    content.append('    bottom color=blue!50!black!20, draw=blue!40!black!60, very thick, font=\\footnotesize}')
    content.append('    ]')
    content.append(f'''\\node[punkt, text width=5.5em] {{{root_node}}}''')
    content.append(f'''    {children_latex};''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

