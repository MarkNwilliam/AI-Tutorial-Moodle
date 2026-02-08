# Source Generated with Decompyle++
# File: bar_chart_horizontal.cpython-312.pyc (Python 3.12)

'''
Scene 38: Horizontal Bar Chart
Generates professional horizontal bar charts using the pgfplots LaTeX package.
Supports multiple series and symbolic Y coordinates.
'''
from typing import Dict, List, Any

def generate_bar_chart_horizontal(slide = None):
    '''Generate Horizontal Bar Chart scene.'''
    data = slide.get('content', { })
    title = data.get('title', 'Bar Chart')
    categories = data.get('categories', [
        'Cat 1',
        'Cat 2',
        'Cat 3'])
    series = data.get('series', [
        {
            'name': 'Series 1',
            'values': [
                10,
                20,
                30] }])
    categories_str = ', '.join(categories)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.8\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}')
    content.append(f'''  \\begin{{axis}}[title  = {{{title}}},''')
    content.append('    xbar,')
    content.append('    y axis line style = { opacity = 0 },')
    content.append('    axis x line       = none,')
    content.append('    tickwidth         = 0pt,')
    content.append('    enlarge y limits  = 0.2,')
    content.append('    enlarge x limits  = 0.15,')
    content.append(f'''    symbolic y coords = {{{categories_str}}},''')
    content.append('    nodes near coords,')
    content.append('    ytick             = data,')
    content.append('    legend style      = {at={(0.5,-0.15)}, anchor=north, legend columns=-1},')
    content.append('    font              = \\sffamily\\small')
    content.append('  ]')
    legend_names = []
    for s in series:
        name = s.get('name', 'Series')
        legend_names.append(name)
        values = s.get('values', [])
        coords_list = []
        for val, cat in zip(values, categories):
            coords_list.append(f'''({val},{cat})''')
        coords_str = ' '.join(coords_list)
        content.append(f'''    \\addplot coordinates {{ {coords_str} }};''')
    if legend_names:
        legend_str = ', '.join(legend_names)
        content.append(f'''    \\legend{{{legend_str}}}''')
    content.append('  \\end{axis}')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

