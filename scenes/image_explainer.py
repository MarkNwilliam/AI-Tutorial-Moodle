# Source Generated with Decompyle++
# File: image_explainer.cpython-312.pyc (Python 3.12)

'''
Scene 2: Image Explainer
Two-column layout with image and explanation text
'''
from typing import Dict, List

def generate_image_explainer(slide = None):
    '''Generate image explainer scene with image and text.'''
    data = slide.get('content', { })
    content = [
        '\\begin{columns}[T]']
    content.extend([
        '\\column{0.48\\textwidth}',
        '\\begin{center}',
        f'''\\includegraphics[width=\\linewidth]{{{data.get('image', '')}}}''',
        '\\end{center}'])
    content.extend([
        '\\column{0.48\\textwidth}',
        data.get('explanation', '')])
    if data.get('points'):
        content.append('\\vspace{0.3cm}')
        content.append('\\begin{itemize}')
        for point in data['points']:
            content.append(f'''    \\item {point}''')
        content.append('\\end{itemize}')
    content.append('\\end{columns}')
    return content

