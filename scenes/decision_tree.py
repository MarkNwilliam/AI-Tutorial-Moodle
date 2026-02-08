# Source Generated with Decompyle++
# File: decision_tree.cpython-312.pyc (Python 3.12)

'''
Scene 12: Decision Tree
Flowchart generator supporting blocks, diamonds, clouds, and complex positioning
'''
from typing import Dict, List, Any

def escape_latex(text = None):
    '''Escape special LaTeX characters'''
    if '$' in text or '\\' in text:
        return text
    replacements = {
        '&': None,
        '%': '\\%',
        '_': '\\_',
        '#': '\\#' }
    for char, escaped in replacements.items():
        text = text.replace(char, escaped)
    return text


def generate_style_definitions(styles = None):
    '''Generate TikZ style definitions'''
    style_code = []
    for style_name, style_def in styles.items():
        style_parts = []
        if style_def.get('shape') == 'diamond':
            style_parts.append('diamond')
        elif style_def.get('shape') == 'ellipse':
            style_parts.append('ellipse')
        elif style_def.get('shape') == 'rectangle':
            style_parts.append('rectangle')
        if style_def.get('draw'):
            style_parts.append('draw')
        if style_def.get('fill'):
            style_parts.append(f'''fill={style_def['fill']}''')
        if style_def.get('text_width'):
            style_parts.append(f'''text width={style_def['text_width']}''')
        if style_def.get('text_centered'):
            style_parts.append('text centered')
        if style_def.get('text_badly_centered'):
            style_parts.append('text badly centered')
        if style_def.get('minimum_height'):
            style_parts.append(f'''minimum height={style_def['minimum_height']}''')
        if style_def.get('node_distance'):
            style_parts.append(f'''node distance={style_def['node_distance']}''')
        if style_def.get('inner_sep'):
            style_parts.append(f'''inner sep={style_def['inner_sep']}''')
        if style_def.get('rounded_corners'):
            style_parts.append('rounded corners')
        if style_def.get('arrow'):
            style_parts.append(f'''{style_def['arrow']}''')
        style_code.append(f'''\\tikzstyle{{{style_name}}} = [{', '.join(style_parts)}]''')
    return '\n'.join(style_code)


def generate_node_position(node = None):
    '''Generate positioning string for a node using modern positioning library'''
    position = node.get('position', { })
    if position or position.get('type') == 'absolute':
        return ''
    if position.get('type') == 'relative':
        anchor = position.get('anchor', '')
        raw_direction = position.get('direction', 'below')
        direction = raw_direction.replace(' of', '').strip()
        node_distance = position.get('node_distance', '')
        pos_str = f'''{direction}=of {anchor}'''
        if node_distance:
            pos_str += f''', node distance={node_distance}'''
        return pos_str


def generate_edge_path(edge = None):
    '''Generate TikZ path command for an edge'''
    from_node = edge.get('from', '')
    to_node = edge.get('to', '')
    style = edge.get('style', 'line')
    path_type = edge.get('path_type', '--')
    dashed = edge.get('dashed', False)
    label = edge.get('label', { })
    from_anchor = ''
    to_anchor = ''
    if path_type == '-|':
        from_anchor = '.south'
        from_anchor = '.south'
        to_anchor = '.west'
    elif path_type == '|-':
        from_anchor = '.south'
        to_anchor = '.west'
    path_cmd = f'''    \\path [{style}'''
    if dashed:
        path_cmd += ',dashed'
    path_cmd += f'''] ({from_node}{from_anchor}) {path_type} '''
    if label:
        label_text = label.get('text', '')
        label_pos = label.get('position', '')
        if label_pos:
            path_cmd += f'''node [{label_pos}] {{{label_text}}} '''
        else:
            path_cmd += f'''node {{{label_text}}} '''
    path_cmd += f'''({to_node}{to_anchor});'''
    return path_cmd


def generate_decision_tree(slide = None):
    '''Generate decision tree / advanced flowchart scene.'''
    data = slide.get('content', { })
    config = data.get('config', { })
    styles = data.get('styles', { })
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    content = [
        '\\begin{center}']
    content.append('\\resizebox{0.95\\textwidth}{!}{%')
    content.append('}')
    content = [
        '\\begin{center}']
    content.append('% Define block styles')
    content.append(generate_style_definitions(styles))
    content.append('\\resizebox{0.95\\textwidth}{!}{%')
    node_distance = config.get('node_distance', '1.5cm')
    auto = 'auto' if config.get('auto', True) else ''
    content.append(f'''\\begin{{tikzpicture}}[node distance = {node_distance}, {auto}, >=latex\']''')
    content.append('    % Place nodes')
    for i, node in enumerate(nodes):
        node_id = node.get('id', f'''node{i}''')
        node_type = node.get('type', 'block')
        node_text = escape_latex(node.get('text', ''))
        position_str = generate_node_position(node)
        if position_str:
            content.append(f'''    \\node [{node_type}, {position_str}] ({node_id}) {{{node_text}}};''')
            continue
        content.append(f'''    \\node [{node_type}] ({node_id}) {{{node_text}}};''')
    content.append('    % Draw edges')
    for edge in edges:
        content.append(generate_edge_path(edge))
    content.append('\\end{tikzpicture}%')
    content.append('}')
    content.append('\\end{center}')
    return content

