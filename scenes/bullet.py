# Source Generated with Decompyle++
# File: bullet.cpython-312.pyc (Python 3.12)

'''
Scene 3: Bullet Points
Simple itemized list with optional description
'''
from typing import Dict, List

def generate_bullets(slide = None):
    '''Generate bullet point scene.'''
    data = slide.get('content', { })
    items = data.get('items', [])
    content = []
    if data.get('description'):
        content.append(data['description'])
        content.append('\\vspace{0.3cm}')
    content.append('\\begin{itemize}')
    for item in items:
        content.append(f'''    \\item {item}''')
    content.append('\\end{itemize}')
    return content

