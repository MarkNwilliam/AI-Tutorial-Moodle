# Source Generated with Decompyle++
# File: dual_image_cols.cpython-312.pyc (Python 3.12)

'''
Scene 42: Dual Image Columns
Two images side-by-side in their own columns.
'''
from typing import Dict, List, Any

def generate_dual_image_cols(slide = None):
    '''Generate Dual Image Columns scene.'''
    data = slide.get('content', { })
    image1 = data.get('image1', '')
    image2 = data.get('image2', '')
    content = [
        '\\vfill']
    content.append('\\begin{columns}[T]')
    content.append('  \\column{0.48\\textwidth}')
    content.append('  \\begin{center}')
    if image1:
        safe_path1 = image1.replace('\\', '/')
        content.append('    \\begin{adjustbox}{max width=\\linewidth, max height=0.75\\textheight, keepaspectratio}')
        content.append(f'''      \\includegraphics{{{safe_path1}}}''')
        content.append('    \\end{adjustbox}')
    else:
        kw1 = data.get('image_keyword1', 'Image 1')
        content.append('    \\textcolor{gray}{\\textit{[ ' + kw1 + ' ]}}')
    content.append('  \\end{center}')
    content.append('  \\column{0.48\\textwidth}')
    content.append('  \\begin{center}')
    if image2:
        safe_path2 = image2.replace('\\', '/')
        content.append('    \\begin{adjustbox}{max width=\\linewidth, max height=0.75\\textheight, keepaspectratio}')
        content.append(f'''      \\includegraphics{{{safe_path2}}}''')
        content.append('    \\end{adjustbox}')
    else:
        kw2 = data.get('image_keyword2', 'Image 2')
        content.append('    \\textcolor{gray}{\\textit{[ ' + kw2 + ' ]}}')
    content.append('  \\end{center}')
    content.append('\\end{columns}')
    content.append('\\vfill')
    return content

