import subprocess

# Read current file
result = subprocess.run(['docker', 'exec', 'samplika_api', 'cat', '/app/static/index.html'], 
                       capture_output=True, text=True, encoding='utf-8')
content = result.stdout

# Fix the broken loading row
old_line = '<tr><td colspan="5" class="px-6 py-4 text-gray-400">Загрузка...</div></div>'
new_line = '<tr><td colspan="5" class="px-6 py-4 text-gray-400">Загрузка...</td></tr>'

if old_line in content:
    content = content.replace(old_line, new_line)
    with open('/tmp/index_fix_loading.html', 'w', encoding='utf-8') as f:
        f.write(content)
    subprocess.run(['docker', 'cp', '/tmp/index_fix_loading.html', 'samplika_api:/app/static/index.html'], check=True)
    print("Fixed broken loading row - changed </div></div> to </td></tr>")
else:
    print("Pattern not found, trying alternative...")
    # Try without the exact text
    if '</div></div>' in content:
        print("Found </div></div> - checking context")
        idx = content.find('</div></div>')
        print("Context:", content[idx-50:idx+50])
