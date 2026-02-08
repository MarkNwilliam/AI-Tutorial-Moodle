# Source Generated with Decompyle++
# File: chemistry_reaction.cpython-312.pyc (Python 3.12)

'''
Scene 9: Chemistry Reaction
Oxidation and reduction arrows on chemical equations using mhchem and TikZ
'''
from typing import Dict, List

def generate_chemistry_reaction(slide = None):
    '''Generate chemistry reaction scene with redox arrows.'''
    data = slide.get('content', { })
    reactions = data.get('reactions', [])
    content = []
    for reaction in reactions:
        eq = reaction.get('equation', '')
        arrows = reaction.get('arrows', [])
        if eq:
            content.append('\\[')
            content.append(f'''    {eq}''')
            content.append('\\]')
        if arrows:
            content.append('\\tikz[overlay,remember picture] {')
            for arrow in arrows:
                style = arrow.get('style', 'oxidation')
                from_node = arrow.get('from', '')
                to_node = arrow.get('to', '')
                label = arrow.get('label', '')
                pos = arrow.get('position', 'above')
                y_shift = '0.7em' if pos == 'above' else '-0.7em'
                node_anchor = 'above' if pos == 'above' else 'below'
                content.append(f'''    \\draw[{style},->] ({from_node}) -- ++(0,{y_shift}) -| ({to_node})''')
                content.append(f'''        node[{node_anchor}, near start] {{{label}}};''')
            content.append('}')
        content.append('\\\\[0.5cm] % vertical spacing')
    return content

