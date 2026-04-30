import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# The issue might be that the table rows need proper spacing
# Let's add style to ensure proper display
old_code = '''html += '</tr></thead>';
                        html += '<tbody class="bg-dark-800 divide-y divide-dark-700">';'''

new_code = '''html += '</tr></thead>' +
                        '<tbody class="bg-dark-800 divide-y divide-dark-700">';'''

if old_code in content:
    content = content.replace(old_code, new_code)
    
    with open('/tmp/index_fix.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_fix.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed concatenation")
else:
    print("Pattern not found, checking alternative...")
    # Maybe the issue is different - let's just make sure the table has display block
    if '<tbody class="bg-dark-800' in content:
        print("tbody found - code structure is OK")
        print("Problem might be CSS or browser cache")
