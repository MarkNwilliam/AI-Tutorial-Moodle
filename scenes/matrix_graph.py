# Source Generated with Decompyle++
# File: matrix_graph.cpython-312.pyc (Python 3.12)

'''
Scene 23: Matrix Graph
Grid-based graph using TikZ matrix of nodes.
Edges are defined by row/column coordinates (e.g., [1, 1] to [2, 2]).
'''
from typing import Dict, List, Any

def generate_matrix_graph(slide = None):
    '''Generate matrix graph scene.'''
    data = slide.get('content', { })
    matrix = data.get('matrix', [])
    edges = data.get('edges', [])
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}')
    content.append('  \\matrix (m) [matrix of nodes,')
    content.append('    row sep = 3em,')
    content.append('    column sep = 3em,')
    content.append('    nodes = {draw, rounded corners, fill=white, text depth=1ex, text height=2ex, inner sep=1ex, align=center}')
    content.append('  ]')
    content.append('  {')
    for row in matrix:
        content.append('    ' + ' & '.join(row) + ' \\\\')
    content.append('  };')
    if edges:
        content.append('  \\draw [-stealth, thick, blue!60!black]')
        edge_cmds = []
        for edge in edges:
            f = edge.get('from', [
                1,
                1])
            t = edge.get('to', [
                1,
                1])
            edge_cmds.append(f'''    (m-{f[0]}-{f[1]}) edge (m-{t[0]}-{t[1]})''')
        content.append('\n'.join(edge_cmds) + ';')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

