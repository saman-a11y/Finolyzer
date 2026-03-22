import os

def fix_file(path):
    with open(path, 'r') as f:
        content = f.read()
    content = content.replace('\\\\', '\\')
    content = content.replace('\\"', '"')
    with open(path, 'w') as f:
        f.write(content)

fix_file("dashboard/app.py")
fix_file("dashboard/styles.py")
print("Syntax cleaned.")
