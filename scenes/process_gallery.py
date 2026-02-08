'''
Scene 44: Process Gallery (4-Step Grid)
Displays 4 images and captions in a 2x2 grid.
'''
from typing import Dict, List, Any

def generate_process_gallery(slide = None):
    '''Generate Process Gallery scene.'''
    data = slide.get('content', { })
    
    content = [
        '\\begin{center}',
        '\\begin{tabular}{cc}'
    ]
    
    # Row 1
    row1 = []
    for i in range(1, 3):
        img = data.get(f'image{i}', data.get(f'image_keyword{i}', ''))
        cap = data.get(f'caption{i}', '')
        if img:
            cell = [
                '\\begin{minipage}{0.45\\textwidth}',
                '  \\centering',
                f'  \\includegraphics[width=0.8\\linewidth, height=3cm, keepaspectratio]{{{img}}} \\\\',
                f'  \\small {cap}',
                '\\end{minipage}'
            ]
            row1.append('\n'.join(cell))
        else:
            row1.append('\\begin{minipage}{0.45\\textwidth} \\centering [No Image] \\end{minipage}')
    
    content.append(' & '.join(row1) + ' \\\\ [1cm]')
    
    # Row 2
    row2 = []
    for i in range(3, 5):
        img = data.get(f'image{i}', data.get(f'image_keyword{i}', ''))
        cap = data.get(f'caption{i}', '')
        if img:
            cell = [
                '\\begin{minipage}{0.45\\textwidth}',
                '  \\centering',
                f'  \\includegraphics[width=0.8\\linewidth, height=3cm, keepaspectratio]{{{img}}} \\\\',
                f'  \\small {cap}',
                '\\end{minipage}'
            ]
            row2.append('\n'.join(cell))
        else:
            row2.append('\\begin{minipage}{0.45\\textwidth} \\centering [No Image] \\end{minipage}')
            
    content.append(' & '.join(row2) + ' \\\\')
    
    content.append('\\end{tabular}')
    content.append('\\end{center}')
    
    return content
