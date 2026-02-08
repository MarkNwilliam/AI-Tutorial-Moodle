# Source Generated with Decompyle++
# File: constellation.cpython-312.pyc (Python 3.12)

'''
Scene 30: Constellation Diagram
Generates professional hub-and-spoke diagrams using the smartdiagram LaTeX package.
'''
from typing import Dict, List, Any

def generate_constellation(slide = None):
    '''Generate Constellation Diagram scene.'''
    data = slide.get('content', { })
    center = data.get('center', 'Center')
    satellites = data.get('satellites', [
        'Step 1',
        'Step 2',
        'Step 3'])
    all_items = [
        center] + satellites
    items_str = ', '.join(all_items)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.85\\textwidth, max height=0.8\\textheight, keepaspectratio}')
    content.append('\\smartdiagram[constellation diagram]{' + items_str + '}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

