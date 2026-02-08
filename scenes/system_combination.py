# Source Generated with Decompyle++
# File: system_combination.cpython-312.pyc (Python 3.12)

'''
Scene 37: System Combination Diagram
Generates a complex multi-layer diagram for ASR System Combination (Training and Validation layers).
Replicates the template-based approach with Training and Validation sections.
'''
from typing import Dict, List, Any

def generate_system_combination(slide = None):
    '''Generate System Combination Diagram scene.'''
    data = slide.get('content', { })
    training = data.get('training', { })
    validation = data.get('validation', { })
    train_main = training.get('main_block', 'System Combination')
    train_asr = training.get('asr_inputs', [
        '$ASR_1$',
        '$ASR_2$',
        '$ASR_N$'])
    train_output = training.get('output', '$\\theta_0,\\theta_1,...,\\theta_M$\\\\Estimated Parameters')
    train_label = training.get('label', 'System Combination - Training')
    val_main = validation.get('main_block', '\\textbf{System Combination \\\\Algorithm}\\\\Estimated Parameters\\\\from training')
    val_asr = validation.get('asr_inputs', [
        '$ASR_1$',
        '$ASR_2$',
        '$ASR_N$'])
    val_word_labels = validation.get('word_labels', [
        '@',
        'b',
        'z',
        'c',
        'a',
        'b',
        'c'])
    val_best_word = validation.get('best_word', 'Best Word Sequence\\\\$\\arg\\max$')
    val_connection = validation.get('connection_label', 'Used in validation')
    val_label = validation.get('label', 'System Combination - Validation')
    content = [
        '\\begin{center}']
    content.append('\\providecommand{\\mx}[1]{\\mathbf{\\bm{#1}}}')
    content.append('\\providecommand{\\vc}[1]{\\mathbf{\\bm{#1}}}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.88\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[node distance=2.3cm, auto, font=\\sffamily]')
    content.append('  \\tikzset{')
    content.append('    sensor/.style={draw, fill=blue!20, text width=5em, text centered, minimum height=2.5em, drop shadow},')
    content.append('    ann/.style={above, text width=5em, text centered},')
    content.append('    wa/.style={sensor, text width=10em, fill=red!20, minimum height=6em, rounded corners, drop shadow},')
    content.append('    sc/.style={sensor, text width=13em, fill=red!20, minimum height=10em, rounded corners, drop shadow}')
    content.append('  }')
    content.append(f'''    \\node (wa) [wa]  {{{train_main}}};''')
    content.append(f'''    \\path (wa.west)+(-3.2,1.5) node (asr1) [sensor] {{{train_asr[0]}}};''')
    content.append(f'''    \\path (wa.west)+(-3.2,0.5) node (asr2)[sensor] {{{train_asr[1]}}};''')
    content.append('    \\path (wa.west)+(-3.2,-1.0) node (dots)[ann] {$\\vdots$}; ')
    content.append(f'''    \\path (wa.west)+(-3.2,-2.0) node (asr3)[sensor] {{{train_asr[2]}}};''')
    content.append(f'''    \\path (wa.east)+(2.3,0) node (vote) [sensor] {{{train_output}}};''')
    content.append('    \\path [draw, ->] (asr1.east) -- (wa.160);')
    content.append('    \\path [draw, ->] (asr2.east) -- (wa.180);')
    content.append('    \\path [draw, ->] (asr3.east) -- (wa.200);')
    content.append('    \\path [draw, ->] (wa.east) -- (vote.west);')
    content.append(f'''    \\path (wa.south) +(0,-2.3) node (asrs) {{{train_label}}};''')
    content.append('    \\begin{pgfonlayer}{background}')
    content.append('        \\path (asr1.west |- asr1.north)+(-0.5,0.3) node (a) {};')
    content.append('        \\path (wa.south -| wa.east)+(+0.5,-0.3) node (b) {};')
    content.append('        \\path (vote.east |- asrs.east)+(+0.5,-0.5) node (c) {};')
    content.append('        \\path[fill=yellow!10, rounded corners, draw=black!40, dashed] (a) rectangle (c);')
    content.append('    \\end{pgfonlayer}')
    content.append(f'''    \\path (wa.south)+(0,-7.8) node (syscomb) [sc] {{{val_main}}};''')
    content.append(f'''    \\path (syscomb.west)+(-2.2,1.5) node (asrt1) [sensor] {{{val_asr[0]}}};''')
    content.append(f'''    \\path (syscomb.west)+(-2.2,0.5) node (asrt2)[sensor] {{{val_asr[1]}}};''')
    content.append('    \\path (syscomb.west)+(-2.2,-1.0) node (dotsv)[ann] {$\\vdots$}; ')
    content.append(f'''    \\path (syscomb.west)+(-2.2,-2.0) node (asrt3)[sensor] {{{val_asr[2]}}};''')
    content.append('    \\path [draw, ->] (asrt1.east) -- (syscomb.160);')
    content.append('    \\path [draw, ->] (asrt2.east) -- (syscomb.180);')
    content.append('    \\path [draw, ->] (asrt3.east) -- (syscomb.200);')
    content.append('    \\path (syscomb.east)+(1.0,0.0) node (bwtn) {};')
    for x in range(5):
        content.append(f'''    \\draw (bwtn.east)+({x},0) node (asr{x}-2) {{}};''')
        content.append(f'''    \\fill (bwtn.east)+({x},0) circle (0.08cm);''')
    content.append('    \\path [draw, ->] (syscomb.east) -- (bwtn.east);')
    content.append(f'''    \\path [draw, ->] (asr0-2) -- node [above, font=\\scriptsize] {{{val_word_labels[0]}}} (asr1-2);''')
    content.append(f'''    \\path [draw, -] (asr1-2) -- node [above, font=\\scriptsize] {{{val_word_labels[1]}}} (asr2-2);''')
    content.append(f'''    \\path [draw, -] (asr2-2) -- node [above, font=\\scriptsize] {{{val_word_labels[2]}}} (asr3-2);''')
    content.append('    \\path [draw, -] (asr3-2) -- (asr4-2);')
    content.append(f'''    \\path [draw, ->] (asr0-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[0]}}} (asr1-2);''')
    content.append(f'''    \\path [draw, ->] (asr1-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[1]}}} (asr2-2);''')
    content.append(f'''    \\path [draw, ->] (asr2-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[3]}}} (asr3-2);''')
    content.append('    \\begin{scope}[looseness=1.6]')
    content.append(f'''        \\path [draw, ->] (asr0-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[4]}}} (asr1-2);''')
    content.append(f'''        \\path [draw, ->] (asr1-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[5]}}} (asr2-2);''')
    content.append(f'''        \\path [draw, ->] (asr2-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[6]}}} (asr3-2);''')
    content.append('    \\end{scope}')
    content.append(f'''    \\path (asr3-2.east)+(1.8,0.0) node (bw)[sensor] {{{val_best_word}}};''')
    content.append('    \\path [draw, -] (asr3-2.east) -- (bw.west);')
    content.append('    \\begin{pgfonlayer}{background}')
    content.append('        \\path (asrt1.west)+(-0.5,1.0) node (g) {};')
    content.append('        \\path (bw.east |- syscomb.south)+(0.5,-1.5) node (h) {};')
    content.append('        \\path[fill=blue!5, rounded corners, draw=black!40, dashed] (g) rectangle (h);')
    content.append(f'''        \\path [draw, ->, thick] (vote.south) edge[bend left=90] node [right, font=\\scriptsize, xshift=5pt] {{{val_connection}}} (syscomb.30);''')
    content.append('    \\end{pgfonlayer}')
    content.append(f'''    \\path (asr1-2.south) +(0,-2.3) node (lv) {{{val_label}}};''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

