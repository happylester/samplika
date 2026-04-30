import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# The issue is likely that the table HTML is all on one line
# Let's check and fix by ensuring proper newlines
if 'html += \'</tr></thead><tbody' in content:
    # This means the code is compacted - need to add proper structure
    old = "html += '</tr></thead><tbody class=\"bg-dark-800 divide-y divide-dark-700\">';"
    new = "html += '</tr></thead>';\n                        html += '<tbody class=\"bg-dark-800 divide-y divide-dark-700\">';"
    content = content.replace(old, new)
    
    with open('/tmp/index_formatted.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_formatted.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added proper line breaks")
else:
    print("Code structure looks different")
    # Check what's actually there
    idx = content.find('items.forEach')
    if idx != -1:
        print("Found items.forEach at position", idx)
        print("Context:", content[idx:idx+200])
