# Source Generated with Decompyle++
# File: circular_smart.cpython-312.pyc (Python 3.12)

'''
Scene 33: Circular SmartDiagram
Generates professional circular cycle diagrams using the smartdiagram LaTeX package.
'''
from typing import Dict, List, Any

def generate_circular_smart(slide = None):
    '''Generate Circular SmartDiagram scene.'''
    data = slide.get('content', { })
    steps = data.get('steps', [
        'Step 1',
        'Step 2',
        'Step 3',
        'Step 4'])
    steps_str = ', '.join(steps)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.85\\textwidth, max height=0.8\\textheight, keepaspectratio}')
    content.append('\\smartdiagram[circular diagram:clockwise]{' + steps_str + '}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

