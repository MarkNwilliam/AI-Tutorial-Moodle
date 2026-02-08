'''
Scene 34: Abstraction Levels Diagram
Generates a complex multi-layer abstraction diagram with gradients and legends.
'''
from typing import Dict, List, Any

def generate_abstraction_levels(slide = None):
    '''Generate Abstraction Levels Diagram scene.'''
    data = slide.get('content', { })
    grad_top = data.get('gradient_top', 'High Level Concepts')
    grad_bot = data.get('gradient_bottom', 'Low Level Details')
    box1 = data.get('box1', {'title': 'Top Layer', 'items': ['Item A', 'Item B']})
    box2 = data.get('box2', {'title': 'Middle Layer', 'items': ['Item C', 'Item D']})
    box3 = data.get('box3', {'title': 'Bottom Layer', 'items': ['Item E', 'Item F']})
    legend1 = data.get('legend1', ['Legend 1'])
    legend2 = data.get('legend2', ['Legend 2'])
    legend3 = data.get('legend3', ['Legend 3'])
    axis_left = data.get('axis_left', 'Left Axis')
    axis_right = data.get('axis_right', 'Right Axis')
    
    def build_items(items):
        if not items: return ""
        return "\n".join([f"\\item {item}" for item in items])

    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[font=\\sffamily]',
        '  \\tikzset{',
        '     box/.style    = { rounded corners = 5pt, align = left, font = \\footnotesize,',
        '                       text width = 3.45cm, blur shadow = {shadow blur steps = 15} },',
        '     legend/.style = { font = \\bfseries, align = right, text width = 3.4cm},',
        '  }'
    ]
    
    # Background gradient node
    content.append('  \\node [shade, blur shadow = {shadow blur steps = 15}, text width = 1.0\\textwidth,')
    content.append('    top color = black, bottom color = red!70!black, text = white, font = \\bfseries\\large] (A)')
    content.append(f'    {{{grad_top} \\\\ \\vspace{{0.5\\textwidth}} \\\\ {grad_bot}}};')
    
    # Bottom Box
    content.append('  \\node [box, below left = -4.5cm and -3.85cm of A, fill = green!40!white] (DE)')
    content.append(f'    {{\\underline{{\\bfseries {box3["title"]}}}')
    content.append('      \\begin{itemize} \\setlength{\\itemindent} {-.5cm}')
    content.append(build_items(box3['items']))
    content.append('      \\end{itemize}')
    content.append('    };')
    
    # Middle Box
    content.append('  \\node [box, above right = -3.5cm and .5cm of DE,')
    content.append('    minimum height=0.55\\textwidth, fill = yellow!60!white, text depth = 0.35\\textwidth] (AB)')
    content.append(f'    {{ \\underline{{\\bfseries {box2["title"]}}}')
    content.append('        \\begin{itemize} \\setlength{\\itemindent}{-.5cm}')
    content.append(build_items(box2['items']))
    content.append('        \\end{itemize}')
    content.append('    };')
    
    # Top Box
    content.append('  \\node [box, above right = -2.cm and .5cm of AB, fill = blue!20!white] (SD)')
    content.append(f'    {{ \\underline{{\\bfseries {box1["title"]}}}')
    content.append('      \\begin{itemize} \\setlength{\\itemindent}{-.5cm}')
    content.append(build_items(box1['items']))
    content.append('      \\end{itemize}')
    content.append('    };')
    
    # Legends
    legend1_str = " \\\\ ".join(legend1)
    legend2_str = " \\\\ ".join(legend2)
    legend3_str = " \\\\ ".join(legend3)
    content.append(f'  \\node [legend, above left = -1.25cm and 4.75cm of AB] (HA) {{ {legend1_str} }};')
    content.append(f'  \\node [legend, below = 1.5cm of HA] (MA) {{ {legend2_str} }};')
    content.append(f'  \\node [legend, below = 1.5cm of MA] (LA) {{ {legend3_str} }};')
    
    # Axes
    content.append(f'  \\node [below = 1.25cm of AB, font = \\large\\bfseries ] (d1) {{{axis_left} $\\triangleleft$}};')
    content.append(f'  \\node [right = .5cm of d1, font = \\large\\bfseries ] (d2) {{$\\triangleright$ {axis_right} }};')
    
    # Helper lines
    content.append('   \\path [ draw, color = gray, dashed, line width = 2pt ] (d1.south east) + (0.3cm,0) coordinate(x1) -- (x1|-A.north);')
    content.append('   \\path [draw, <->, >=latex, line width = 2pt ] (A.south west) + (-0.25cm,0) coordinate(x2) -- (x2|-A.north);')
    
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    
    return content
