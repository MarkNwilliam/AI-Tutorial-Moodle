# Source Generated with Decompyle++
# File: math.cpython-312.pyc (Python 3.12)

'''
Scene 7: Math Scene Explainer
Aligned equations with step-by-step explanation
'''
from typing import Dict, List

def generate_math(slide = None):
    '''Generate math scene with aligned equations.'''
    data = slide.get('content', { })
    equations = data.get('equations', [])
    explanation = data.get('explanation', '')
    content = [
        '\\begin{align*}']
    for eq in equations:
        content.append(f'''    {eq} \\\\''')
    content.append('\\end{align*}')
    if explanation:
        content.extend([
            '\\vspace{0.3cm}',
            explanation])
    return content

