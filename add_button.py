import subprocess
import tempfile
import os

# Create Python script inside container
script = '''
with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find line with "Отчёты" and insert after the closing </button>
for i, line in enumerate(lines):
    if 'Отчёты' in line:
        # Find the closing </button> tag (should be next line or same line)
        if '</button>' in lines[i+1]:
            # Insert AI button after this line
            ai_button = [
                '                    <button onclick="window.location.href=\\'/ai\\'" class="btn btn-primary">\\n',
                '                        <i class="fas fa-robot mr-2"></i>AI Помощник\\n',
                '                    </button>\\n'
            ]
            lines = lines[:i+2] + ai_button + lines[i+2:]
            break

with open('/app/static/index.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print('AI button added!')
'''

# Write script to temp file
with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
    f.write(script)
    script_path = f.name

try:
    # Copy script to container
    subprocess.run(['docker', 'cp', script_path, 'samplika_api:/tmp/add_button.py'], check=True)
    
    # Run script in container
    result = subprocess.run(['docker', 'exec', 'samplika_api', 'python3', '/tmp/add_button.py'], 
                          capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr)
finally:
    os.unlink(script_path)
