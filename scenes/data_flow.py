# Source Generated with Decompyle++
# File: data_flow.cpython-312.pyc (Python 3.12)

'''
Scene 13: Data Flow Diagram (DFD)
Template-based matrix layout for data flow diagrams.
'''
from typing import Dict, List, Any

def generate_data_flow(slide = None):
    '''Generate Data Flow Diagram scene.'''
    data = slide.get('content', { })
    nodes = data.get('nodes', { })
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('  font=\\sffamily,')
    content.append('  every matrix/.style={ampersand replacement=\\&,column sep=3.5cm,row sep=2.5cm},')
    content.append('  source/.style={draw,thick,rounded corners,fill=yellow!20,inner sep=.4cm},')
    content.append('  process/.style={draw,thick,circle,fill=blue!20, minimum width=2cm},')
    content.append('  sink/.style={source,fill=green!20},')
    content.append('  datastore/.style={draw,very thick,shape=datastore,inner sep=.4cm, minimum width=2.5cm},')
    content.append('  dots/.style={gray,scale=2},')
    content.append("  to/.style={->,>=stealth',shorten >=1pt,semithick,font=\\sffamily\\small},")
    content.append('  every node/.style={align=center}]')
    content.append('  \\matrix{')
    content.append(f'''    \\node[source] (hisparcbox) {{{nodes.get('source', 'Source')}}};''')
    content.append(f'''      \\& \\node[process] (daq) {{{nodes.get('process1', 'Process 1')}}}; \\& \\\\''')
    content.append(f'''    \\& \\node[datastore] (buffer) {{{nodes.get('datastore1', 'Buffer')}}}; \\& \\\\''')
    content.append(f'''    \\node[datastore] (storage) {{{nodes.get('storage', 'Storage')}}};''')
    content.append(f'''      \\& \\node[process] (monitor) {{{nodes.get('process2', 'Process 2')}}};''')
    content.append(f'''      \\& \\node[sink] (datastore) {{{nodes.get('sink', 'Sink')}}}; \\\\''')
    content.append('  };')
    edges = data.get('edges', [])
    if not edges:
        content.append('  \\draw[to] (hisparcbox) -- node[midway,above] {raw events} node[midway,below] {level 0} (daq);')
        content.append('  \\draw[to] (daq) -- node[midway,right] {raw data\\\\level 1} (buffer);')
        content.append('  \\draw[to] (buffer) -- node[midway,right] {raw data\\\\level 1} (monitor);')
        content.append('  \\draw[to] (monitor) to[bend right=50] node[midway,above] {events} node[midway,below] {level 1} (storage);')
        content.append('  \\draw[to] (storage) to[bend right=50] node[midway,above] {events} node[midway,below] {level 1} (monitor);')
        content.append('  \\draw[to] (monitor) -- node[midway,above] {events} node[midway,below] {level 1} (datastore);')
    else:
        for edge in edges:
            u = edge.get('from', '')
            v = edge.get('to', '')
            labels = edge.get('labels', [])
            pos = edge.get('position', 'above')
            bend = edge.get('bend', '')
            opts = 'to'
            if bend:
                opts += f''',bend {bend}'''
            label_tex = ''
            for idx, lbl in enumerate(labels):
                style_opts = 'fill=white, text=black, inner sep=2pt'
                if idx == 0:
                    label_tex += f''' node[midway,{pos},{style_opts}] {{{lbl}}}'''
                    continue
                opp = 'below' if pos == 'above' else 'above'
                if pos == 'left':
                    opp = 'right'
                if pos == 'right':
                    opp = 'left'
                label_tex += f''' node[midway,{opp},{style_opts}] {{{lbl}}}'''
            content.append(f'''  \\draw[{opts}] ({u}) -- {label_tex} ({v});''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

