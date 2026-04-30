import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix the pre tag to div
old = '<pre id="report-content" class="bg-dark-900 p-4 rounded-lg overflow-auto text-sm"></pre>'
new = '<div id="report-content" class="bg-dark-900 p-4 rounded-lg overflow-auto text-sm"></div>'

if old in content:
    content = content.replace(old, new)
    
    with open('/tmp/index_fixed.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_fixed.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed! Changed <pre> to <div> for report-content")
else:
    print("Pattern not found!")
    # Show what's actually on line 328
    lines = content.split('\n')
    if len(lines) > 327:
        print(f"Line 328: {lines[327]}")
