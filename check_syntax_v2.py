import py_compile
import os
import sys

scenes_dir = 'scenes'
errors = []

print(f"Checking {scenes_dir} for syntax errors...")
for filename in os.listdir(scenes_dir):
    if filename.endswith('.py') and filename != '__init__.py':
        path = os.path.join(scenes_dir, filename)
        try:
            py_compile.compile(path, doraise=True)
            # Check content of network_diagram.py specifically if it comes up
            if filename == 'network_diagram.py':
                with open(path, 'r') as f:
                    content = f.read()
                    if 'continue' in content and 'while' not in content and 'for' not in content:
                        errors.append((filename, "Found 'continue' without loop manually"))
        except py_compile.PyCompileError as e:
            errors.append((filename, str(e)))

if errors:
    print(f"Found {len(errors)} files with issues:")
    for file, err in errors:
        print(f"--- {file} ---")
        print(err)
else:
    print("No syntax errors found in scenes.")
