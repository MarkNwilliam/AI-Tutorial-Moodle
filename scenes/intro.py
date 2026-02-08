# Source Generated with Decompyle++
# File: intro.cpython-312.pyc (Python 3.12)

'''
Scene 1: Introduction
Centered title, subtitle, and description
'''
from typing import Dict, List

def generate_intro(slide = None):
    '''Generate introduction scene with centered title and description.'''
    data = slide.get('content', { })
    return [
        '\\begin{center}',
        '\\vspace{1cm}',
        f'''\\Huge \\textcolor{{primary}}{{{data.get('title', '')}}}\\\\''',
        '\\vspace{0.5cm}',
        f'''\\Large {data.get('subtitle', '')}\\\\''',
        '\\vspace{0.5cm}',
        f'''\\normalsize {data.get('description', '')}''',
        '\\end{center}']

