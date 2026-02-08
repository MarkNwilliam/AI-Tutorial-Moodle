'''
Scene 24: Network Diagram
Fixed 4-node network arrangement with specific connections.
Optimized for process flow with auxiliary inputs (e.g., test results).
'''
from typing import Dict, List, Any

def generate_network_diagram(slide = None):
    '''Generate network diagram scene.'''
    data = slide.get('content', { })
    nodes = list(data.get('nodes', [
        'Node 1',
        'Node 2',
        'Node 3',
        'Node 4']))
    edges = list(data.get('edges', [
        'Edge 1',
        'Edge 2',
        'Edge 3',
        'Edge 4',
        'Edge 5']))
    
    # Ensure minimum nodes/edges for the fixed layout without using continue outside a loop
    while len(nodes) < 4:
        nodes.append(f"Node {len(nodes) + 1}")
    while len(edges) < 5:
        edges.append(f"Edge {len(edges) + 1}")

    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('  every node/.style = {font=\\large, text=white, minimum width=6em, minimum height=3em, rounded corners},')
    content.append('  every edge/.style = {draw, ->, thick},')
    content.append('  every edge quotes/.style = {auto, font=\\ttfamily\\tiny, text=black, fill=white, inner sep=1pt, sloped}')
    content.append(']')
    content.append(f'''  \\node (n1) [fill=orange] {{{nodes[0]}}};''')
    content.append(f'''  \\node (n2) [fill=red, right=4cm of n1] {{{nodes[1]}}};''')
    content.append(f'''  \\node (n3) [fill=blue, above=3cm of n1] {{{nodes[2]}}};''')
    content.append(f'''  \\node (n4) [fill=black!60, above=3cm of n2] {{{nodes[3]}}};''')
    content.append(f'''  \\draw (n1) edge["{edges[0]}"] (n2);''')
    content.append(f'''  \\draw (n1) edge["{edges[1]}"] (n3);''')
    content.append(f'''  \\draw (n3) edge["{edges[2]}"] (n4);''')
    content.append(f'''  \\draw (n4) edge["{edges[3]}"] (n2);''')
    content.append(f'''  \\draw (n3) edge["{edges[4]}"] (n2);''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
