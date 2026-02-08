# Source Generated with Decompyle++
# File: horizontal_flow.cpython-312.pyc (Python 3.12)

'''
Scene 32: Horizontal Flow Diagram
Generates professional horizontal process flow diagrams using the smartdiagram LaTeX package.
'''
from typing import Dict, List, Any

def generate_horizontal_flow(slide = None):
    '''Generate Horizontal Flow Diagram scene.'''
    data = slide.get('content', { })
    steps = data.get('steps', [
        'Step 1',
        'Step 2',
        'Step 3'])
    steps_str = ', '.join(steps)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.98\\textwidth, max height=0.75\\textheight, keepaspectratio}')
    content.append('\\smartdiagram[flow diagram:horizontal]{' + steps_str + '}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

