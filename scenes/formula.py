# Source Generated with Decompyle++
# File: formula.cpython-312.pyc (Python 3.12)

'''
Scene 5: Formula Explainer
Mathematical formulas with labels and descriptions
'''
from typing import Dict, List

def generate_formula(slide = None):
    '''Generate formula explainer scene.'''
    data = slide.get('content', { })
    formulas = data.get('formulas', [])
    content = [
        '\\begin{center}',
        '\\vspace{0.5cm}']
    for formula in formulas:
        if isinstance(formula, dict):
            content.extend([
                '\\textbf{' + formula.get('label', '') + '}',
                '\\vspace{0.2cm}',
                '\\[' + formula.get('equation', '') + '\\]',
                '\\vspace{0.2cm}',
                '\\small ' + formula.get('description', ''),
                '\\vspace{0.5cm}'])
            continue
        content.extend([
            '\\[' + formula + '\\]',
            '\\vspace{0.3cm}'])
    content.append('\\end{center}')
    return content

