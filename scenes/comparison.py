'''
Scene 4: Comparison Table
Table with headers and rows for comparing data
'''
from typing import Dict, List

def generate_comparison(slide = None):
    '''Generate comparison table scene.'''
    data = slide.get('content', { })
    headers = data.get('headers', [])
    rows = data.get('rows', [])
    alignment = data.get('alignment', 'l' * len(headers))
    
    content = [
        '\\centering',
        '\\small',
        f'\\begin{{tabular}}{{{alignment}}}',
        '\\toprule'
    ]
    
    # Add headers
    if headers:
        content.append(' & '.join([str(h) for h in headers]) + ' \\\\')
        content.append('\\midrule')
    
    # Add rows
    for row in rows:
        content.append(' & '.join([str(cell) for cell in row]) + ' \\\\')
    
    content.append('\\bottomrule')
    content.append('\\end{tabular}')
    
    return content
