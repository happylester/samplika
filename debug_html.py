import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Add debug log after table generation
old_set = "document.getElementById('report-content').innerHTML = html;"
new_set = "console.log('Generated HTML length:', html ? html.length : 0);\n                console.log('First 200 chars of HTML:', html ? html.substring(0, 200) : 'empty');\n                document.getElementById('report-content').innerHTML = html || '<p>Нет данных</p>';"

if old_set in content:
    content = content.replace(old_set, new_set)
    
    with open('/tmp/index_debug3.html', 'w', encoding='utf-8') as f:
        f.write(content)
    
    subprocess.run(['docker', 'cp', '/tmp/index_debug3.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Added HTML debug logging")
else:
    print("Pattern not found")
