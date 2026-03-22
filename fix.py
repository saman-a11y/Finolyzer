import os
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.py'):
            path = os.path.join(root, file)
            with open(path, 'r') as f:
                content = f.read()
            if '\\' in content:
                print(f"Fixing backslashes in {path}")
                new_content = content.replace('\\', '\')
                with open(path, 'w') as f:
                    f.write(new_content)
