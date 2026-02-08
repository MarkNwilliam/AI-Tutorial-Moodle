# Source Generated with Decompyle++
# File: priority_diagram.cpython-312.pyc (Python 3.12)

'''
Scene 31: Priority Diagram
Generates professional vertical priority/process diagrams using the smartdiagram LaTeX package.
'''
from typing import Dict, List, Any

def generate_priority_diagram(slide = None):
    '''Generate Priority Diagram scene.'''
    data = slide.get('content', { })
    steps = data.get('steps', [
        'Step 1',
        'Step 2',
        'Step 3'])
    steps_str = ', '.join(steps)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\smartdiagram[priority descriptive diagram]{' + steps_str + '}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

