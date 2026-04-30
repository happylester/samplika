import subprocess

# Fix the broken line
script = '''
with open('/app/static/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the broken onclick
broken = "onclick=window.location.href= /ai'"
fixed = "onclick=\\\"window.location.href='/ai'\\\""
content = content.replace(broken, fixed)

with open('/app/static/index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed!')
'''

with open('/tmp/fix_button.py', 'w', encoding='utf-8') as f:
    f.write(script)

subprocess.run(['docker', 'cp', '/tmp/fix_button.py', 'samplika_api:/tmp/fix_button.py'], check=True)
result = subprocess.run(['docker', 'exec', 'samplika_api', 'python3', '/tmp/fix_button.py'], 
                      capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
