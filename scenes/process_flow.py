'''
Scene 28: Process Flow
A linear chain of process steps using TikZ chains library.
'''
from typing import Dict, List, Any

def calculate_font_size(length = None):
    '''Calculate appropriate font size based on text length for Beamer.'''
    if length > 20:
        return '\\tiny'
    if length > 15:
        return '\\scriptsize'
    if length > 10:
        return '\\footnotesize'
    return '\\small'

def truncate_text(text = '', max_length = 25):
    '''Truncate text if too long.'''
    if len(text) > max_length:
        return text[:max_length - 3] + '..'
    return text

def generate_process_flow(slide = None):
    '''Generate Process Flow (Graph) scene with proportional label scaling.'''
    data = slide.get('content', { })
    nodes = data.get('nodes', ['Step 1', 'Step 2', 'Step 3'])
    labels = data.get('labels', ['Link 1', 'Link 2'])
    
    content = [
        '\\begin{center}',
        '\\begin{tikzpicture}[',
        '    start chain=going right,',
        '    node distance=1.5cm,',
        '    every node/.style={on chain, join, draw, rounded corners, fill=blue!10, text centered, minimum height=1cm, text width=2.5cm, font=\\small}',
        ']'
    ]
    
    for i, node_text in enumerate(nodes):
        display_text = truncate_text(node_text)
        font = calculate_font_size(len(display_text))
        
        if i > 0 and i-1 < len(labels):
            edge_label = truncate_text(labels[i-1], 15)
            content.append(f'\\node [font={font}, label=above:{{\\tiny {edge_label}}}] (n{i}) {{{display_text}}};')
        else:
            content.append(f'\\node [font={font}] (n{i}) {{{display_text}}};')
            
    content.append('\\draw [->, thick] (n0) -- (n1);') # Redundant due to 'join' but safe
    
    content.append('\\end{tikzpicture}')
    content.append('\\end{center}')
    
    return content
